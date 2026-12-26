
import os
import random

from decimal import Decimal
from pathlib import Path
from datetime import timezone

import psycopg
from dotenv import load_dotenv
from faker import Faker


# =====================================================
# FINPULSE - FINANCIAL DATA GENERATOR
# STEP 11.2
# =====================================================


# 1. PROJECT CONFIGURATION

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


# 2. GENERATOR SETTINGS

TOTAL_CUSTOMERS = 100
TOTAL_TRANSACTIONS = 1000

fake = Faker("en_IN")

# Make generated data reproducible
Faker.seed(42)
fake.seed_instance(42)
random.seed(42)


BANKS = [
    "HDFC Bank",
    "ICICI Bank",
    "SBI",
    "Axis Bank",
    "Kotak Bank",
    "Yes Bank"
]


# 3. GENERATE CUSTOMER DATA

def generate_customers():

    customers = []

    for number in range(1, TOTAL_CUSTOMERS + 1):

        customer = (
            f"GENC{number:04d}",
            fake.name(),
            fake.unique.email(),
            fake.numerify("9#########"),
            fake.city()
        )

        customers.append(customer)

    return customers


# 4. GENERATE BANK ACCOUNT DATA

def generate_accounts(customers):

    accounts = []

    account_number = 1

    for customer in customers:

        # Each customer gets one or two accounts
        number_of_accounts = random.choices(
            [1, 2],
            weights=[80, 20],
            k=1
        )[0]

        for _ in range(number_of_accounts):

            account = (
                f"GENA{account_number:04d}",
                customer[0],
                random.choice(BANKS),
                f"XXXXXX{random.randint(1000, 9999)}",
                random.choice(["SAVINGS", "CURRENT"]),
                "INR",
                "ACTIVE",
                fake.date_between(
                    start_date="-5y",
                    end_date="today"
                )
            )

            accounts.append(account)

            account_number += 1

    return accounts


# 5. GENERATE FINANCIAL TRANSACTIONS

def generate_transactions(accounts):

    transactions = []

    for number in range(1, TOTAL_TRANSACTIONS + 1):

        transaction = (
            f"GENTXN{number:06d}",
            random.choice(accounts)[0],
            f"GENREF{number:06d}",
            random.choice(["CREDIT", "DEBIT"]),
            Decimal(str(round(random.uniform(100, 50000), 2))),
            "INR",
            random.choices(
                ["SUCCESS", "FAILED", "PENDING"],
                weights=[85, 10, 5],
                k=1
            )[0],
            fake.date_time_between(
                start_date="-90d",
                end_date="now",
                tzinfo=timezone.utc
            ),
            fake.sentence(nb_words=4)
        )

        transactions.append(transaction)

    return transactions


# 6. INSERT DATA INTO POSTGRESQL

def insert_data():

    customers = generate_customers()

    accounts = generate_accounts(customers)

    transactions = generate_transactions(accounts)

    print("Generated data successfully!")
    print("Customers:", len(customers))
    print("Bank accounts:", len(accounts))
    print("Transactions:", len(transactions))

    with psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    ) as connection:

        with connection.cursor() as cursor:

            # Prevent accidental duplicate generation
            cursor.execute("""
                SELECT EXISTS (
                    SELECT 1
                    FROM customers
                    WHERE customer_id LIKE 'GENC%'
                );
            """)

            if cursor.fetchone()[0]:

                print(
                    "Generated customer records already exist."
                )

                print(
                    "Stopping to prevent duplicate data."
                )

                return

            # Insert customers

            cursor.executemany(
                """
                INSERT INTO customers (
                    customer_id,
                    customer_name,
                    email,
                    phone,
                    city
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                customers
            )

            # Insert bank accounts

            cursor.executemany(
                """
                INSERT INTO bank_accounts (
                    account_id,
                    customer_id,
                    bank_name,
                    account_number_masked,
                    account_type,
                    currency,
                    account_status,
                    opened_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                accounts
            )

            # Insert transactions

            cursor.executemany(
                """
                INSERT INTO transactions (
                    transaction_id,
                    account_id,
                    transaction_reference,
                    transaction_type,
                    amount,
                    currency,
                    transaction_status,
                    transaction_timestamp,
                    description
                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s
                )
                """,
                transactions
            )

    print("\n================================")
    print("FINPULSE DATA GENERATION SUCCESS")
    print("================================")
    print("Customers inserted:", len(customers))
    print("Accounts inserted:", len(accounts))
    print("Transactions inserted:", len(transactions))


# 7. MAIN PROGRAM

if __name__ == "__main__":

    try:

        insert_data()

    except Exception as error:

        print("DATA GENERATION FAILED")
        print("Error:", error)
