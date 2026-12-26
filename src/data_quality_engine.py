
import os
import uuid

from pathlib import Path

import psycopg
from psycopg.types.json import Jsonb
from dotenv import load_dotenv


# =====================================================
# FINPULSE - DATA QUALITY ENGINE
# STEP 15: QUARANTINE MANAGEMENT
# Includes Step 14: Audit History
# =====================================================


# 1. DATABASE CONFIGURATION

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT"),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}


# 2. DATA QUALITY RULES
# Each rule has:
# - validation query: counts invalid records
# - records query: retrieves actual invalid records


QUALITY_CHECKS = [

    {
        "rule": "DQ001",
        "name": "Missing Transaction Information",

        "query": """
            SELECT COUNT(*)
            FROM transactions
            WHERE transaction_id IS NULL
               OR account_id IS NULL
               OR transaction_reference IS NULL
               OR amount IS NULL
               OR transaction_timestamp IS NULL
               OR transaction_status IS NULL
        """,

        "records_query": """
            SELECT
                COALESCE(t.transaction_id::text, t.ctid::text),
                to_jsonb(t),
                'Transaction contains missing required information.'
            FROM transactions t
            WHERE t.transaction_id IS NULL
               OR t.account_id IS NULL
               OR t.transaction_reference IS NULL
               OR t.amount IS NULL
               OR t.transaction_timestamp IS NULL
               OR t.transaction_status IS NULL
        """
    },

    {
        "rule": "DQ002",
        "name": "Duplicate Transaction References",

        "query": """
            SELECT COUNT(*)
            FROM transactions t
            WHERE t.transaction_reference IS NOT NULL
              AND EXISTS (
                  SELECT 1
                  FROM transactions duplicate
                  WHERE duplicate.transaction_reference =
                        t.transaction_reference
                  GROUP BY duplicate.transaction_reference
                  HAVING COUNT(*) > 1
              )
        """,

        "records_query": """
            SELECT
                COALESCE(t.transaction_id::text, t.ctid::text),
                to_jsonb(t),
                'Transaction reference is duplicated.'
            FROM transactions t
            WHERE t.transaction_reference IS NOT NULL
              AND EXISTS (
                  SELECT 1
                  FROM transactions duplicate
                  WHERE duplicate.transaction_reference =
                        t.transaction_reference
                  GROUP BY duplicate.transaction_reference
                  HAVING COUNT(*) > 1
              )
        """
    },

    {
        "rule": "DQ003",
        "name": "Invalid Transaction Amounts",

        "query": """
            SELECT COUNT(*)
            FROM transactions
            WHERE amount <= 0
        """,

        "records_query": """
            SELECT
                COALESCE(t.transaction_id::text, t.ctid::text),
                to_jsonb(t),
                'Transaction amount must be greater than zero.'
            FROM transactions t
            WHERE t.amount <= 0
        """
    },

    {
        "rule": "DQ004",
        "name": "Transactions Without Valid Accounts",

        "query": """
            SELECT COUNT(*)
            FROM transactions t
            LEFT JOIN bank_accounts b
                ON t.account_id = b.account_id
            WHERE b.account_id IS NULL
        """,

        "records_query": """
            SELECT
                COALESCE(t.transaction_id::text, t.ctid::text),
                to_jsonb(t),
                'Transaction is associated with an invalid or missing bank account.'
            FROM transactions t
            LEFT JOIN bank_accounts b
                ON t.account_id = b.account_id
            WHERE b.account_id IS NULL
        """
    },

    {
        "rule": "DQ005",
        "name": "Invalid Transaction Statuses",

        "query": """
            SELECT COUNT(*)
            FROM transactions
            WHERE transaction_status NOT IN (
                'SUCCESS',
                'FAILED',
                'PENDING'
            )
            OR transaction_status IS NULL
        """,

        "records_query": """
            SELECT
                COALESCE(t.transaction_id::text, t.ctid::text),
                to_jsonb(t),
                'Transaction contains an invalid transaction status.'
            FROM transactions t
            WHERE transaction_status NOT IN (
                'SUCCESS',
                'FAILED',
                'PENDING'
            )
            OR transaction_status IS NULL
        """
    }

]


# 3. RUN VALIDATION AND STORE AUDIT HISTORY

def run_quality_checks():

    run_id = uuid.uuid4()

    results = []

    total_quarantined = 0

    print("\n========================================")
    print("       FINPULSE DATA QUALITY ENGINE")
    print("========================================")

    with psycopg.connect(**DB_CONFIG) as connection:

        with connection.cursor() as cursor:

            # Execute each validation rule

            for check in QUALITY_CHECKS:

                cursor.execute(check["query"])

                invalid_records = cursor.fetchone()[0]

                status = (
                    "PASS" if invalid_records == 0
                    else "FAIL"
                )

                result = {
                    "rule_id": check["rule"],
                    "rule_name": check["name"],
                    "invalid_records": invalid_records,
                    "status": status
                }

                results.append(result)

                print(f"\n{check['rule']} | {check['name']}")
                print(f"Invalid Records: {invalid_records}")
                print(f"Status: {status}")

                # Retrieve actual invalid records

                cursor.execute(check["records_query"])

                invalid_data = cursor.fetchall()

                # Store invalid records in quarantine

                quarantine_records = [

                    (
                        "transactions",
                        record[0],
                        check["rule"],
                        check["name"],
                        Jsonb(record[1]),
                        record[2]
                    )

                    for record in invalid_data

                ]

                if quarantine_records:

                    cursor.executemany(
                        """
                        INSERT INTO data_quality_quarantine (
                            source_table,
                            source_record_id,
                            rule_id,
                            rule_name,
                            record_data,
                            issue_description
                        )
                        VALUES (%s, %s, %s, %s, %s, %s)

                        ON CONFLICT (
                            source_table,
                            source_record_id,
                            rule_id
                        )

                        DO UPDATE SET
                            record_data = EXCLUDED.record_data,
                            issue_description = EXCLUDED.issue_description,
                            detected_at = CURRENT_TIMESTAMP,
                            resolution_status = 'OPEN',
                            resolved_at = NULL
                        """,
                        quarantine_records
                    )

                    total_quarantined += len(quarantine_records)

                    print(
                        f"Records sent to quarantine: "
                        f"{len(quarantine_records)}"
                    )

            # Calculate execution summary

            total_checks = len(results)

            passed_checks = sum(
                result["status"] == "PASS"
                for result in results
            )

            failed_checks = total_checks - passed_checks

            total_issues = sum(
                result["invalid_records"]
                for result in results
            )

            overall_status = (
                "PASS" if failed_checks == 0
                else "FAIL"
            )

            # Insert execution summary

            cursor.execute(
                """
                INSERT INTO data_quality_runs (
                    run_id,
                    total_checks,
                    passed_checks,
                    failed_checks,
                    total_issues,
                    overall_status
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    run_id,
                    total_checks,
                    passed_checks,
                    failed_checks,
                    total_issues,
                    overall_status
                )
            )

            # Insert individual rule results

            audit_records = [
                (
                    run_id,
                    result["rule_id"],
                    result["rule_name"],
                    result["invalid_records"],
                    result["status"]
                )
                for result in results
            ]

            cursor.executemany(
                """
                INSERT INTO data_quality_results (
                    run_id,
                    rule_id,
                    rule_name,
                    invalid_records,
                    status
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                audit_records
            )

    return run_id, results, total_quarantined


# 4. DISPLAY FINAL REPORT

def display_report(run_id, results, total_quarantined):

    total_checks = len(results)

    passed_checks = sum(
        result["status"] == "PASS"
        for result in results
    )

    failed_checks = total_checks - passed_checks

    total_issues = sum(
        result["invalid_records"]
        for result in results
    )

    print("\n========================================")
    print("          FINAL QUALITY REPORT")
    print("========================================")

    print("Run ID:", run_id)
    print("Total Quality Checks:", total_checks)
    print("Passed Checks:", passed_checks)
    print("Failed Checks:", failed_checks)
    print("Total Detected Issues:", total_issues)
    print("Records Sent to Quarantine:", total_quarantined)

    if failed_checks == 0:

        print("\nOVERALL RESULT: ALL CHECKS PASSED")

    else:

        print("\nOVERALL RESULT: ISSUES DETECTED")

    print("AUDIT HISTORY SAVED SUCCESSFULLY")
    print("QUARANTINE PROCESS COMPLETED")
    print("========================================")


# 5. MAIN PROGRAM

if __name__ == "__main__":

    try:

        run_id, results, total_quarantined = run_quality_checks()

        display_report(
            run_id,
            results,
            total_quarantined
        )

    except Exception as error:

        print("\nDATA QUALITY ENGINE FAILED")
        print("Error:", error)
