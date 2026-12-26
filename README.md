# FinPulse – Intelligent Financial Data Operations Platform

**A hands-on Data Engineering project focused on financial data generation, database management, data quality validation, audit tracking and automated data operations.**

![Python](https://img.shields.io/badge/Python-3.12-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-blue)
![Status](https://img.shields.io/badge/Project-In_Progress-orange)
![Domain](https://img.shields.io/badge/Domain-Financial_Data-green)

## Overview

FinPulse is a personal Data Engineering portfolio project designed to simulate how a financial technology platform manages financial transaction data.

The project focuses on generating synthetic financial data, storing it in PostgreSQL, validating data quality through Python, maintaining execution history and identifying problematic records.

The objective is to understand practical Data Engineering concepts and gradually develop a scalable financial data operations platform.

## Project Objectives

- Generate realistic synthetic financial data.
- Design and manage relational databases using PostgreSQL.
- Connect Python applications with PostgreSQL using Psycopg.
- Implement automated data quality validation.
- Maintain data quality execution history.
- Identify and quarantine invalid records.
- Build automated data ingestion pipelines.
- Explore modern Data Engineering technologies.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Data processing and automation |
| PostgreSQL 17 | Relational database |
| Psycopg | Python–PostgreSQL connectivity |
| SQL | Database design and data validation |
| Faker | Synthetic financial data generation |
| Python-dotenv | Environment configuration |
| DBeaver | Database management and SQL execution |
| Git & GitHub | Version control and project management |

## Current Project Architecture

```text
                  FINPULSE
                     |
                     v
          Synthetic Financial Data
                     |
                     v
              Python Scripts
                     |
                     v
              PostgreSQL DB
                     |
          +----------+----------+
          |          |          |
          v          v          v
      Customers   Accounts  Transactions
                                |
                                v
                       Data Quality Engine
                                |
                  +-------------+-------------+
                  |             |             |
                  v             v             v
             Quality Runs  Quality Results  Quarantine
```

## Database Design

The project currently contains eight main database tables.

### Financial Data Tables

1. **customers** – Stores customer information.
2. **bank_accounts** – Stores bank account information.
3. **transactions** – Stores financial transaction records.
4. **payment_records** – Stores payment information.
5. **ingestion_logs** – Maintains data ingestion execution history.

### Data Quality Management Tables

6. **data_quality_runs** – Stores overall data quality execution summaries.
7. **data_quality_results** – Stores individual results for each quality rule.
8. **data_quality_quarantine** – Stores problematic records for investigation and resolution.

## Automated Data Quality Engine

One of the major components of FinPulse is its Python-based Data Quality Engine.

It connects to PostgreSQL and executes five validation rules against transaction data.

| Rule ID | Validation | Purpose |
|---|---|---|
| DQ001 | Missing Transaction Information | Identifies missing required information |
| DQ002 | Duplicate Transaction References | Identifies duplicate transaction references |
| DQ003 | Invalid Transaction Amounts | Identifies zero or negative amounts |
| DQ004 | Transactions Without Valid Accounts | Identifies transactions with invalid account references |
| DQ005 | Invalid Transaction Statuses | Identifies missing or invalid transaction statuses |

### Data Quality Workflow

1. Python connects to PostgreSQL using Psycopg.
2. The engine executes five SQL validation checks.
3. Each rule identifies the number of invalid records.
4. Individual rule results are stored in `data_quality_results`.
5. Overall execution information is stored in `data_quality_runs`.
6. Problematic records are stored in `data_quality_quarantine`.

### Quarantine Management

The quarantine system captures problematic records along with:

- Source table
- Source record ID
- Quality rule ID
- Rule name
- Original record data in JSONB format
- Issue description
- Resolution status

The quarantine system supports investigation and tracking. It does not automatically correct the original records.

## Project Progress

### Completed

- [x] Python virtual environment setup.
- [x] Required Python library installation.
- [x] PostgreSQL 17 database setup.
- [x] Python–PostgreSQL connection using Psycopg.
- [x] Financial database schema creation.
- [x] Synthetic financial data generation using Faker.
- [x] Manual SQL-based data validation.
- [x] Automated Data Quality Engine.
- [x] Data quality audit management.
- [x] Quarantine table implementation.
- [x] Python quarantine integration.
- [x] End-to-end quarantine testing.

### Planned Development

- [ ] Automated CSV data ingestion pipeline.
- [ ] Batch-level ingestion tracking.
- [ ] Duplicate prevention and error handling.
- [ ] Automated pipeline execution.
- [ ] Data transformation and processing.
- [ ] AWS S3 integration.
- [ ] PySpark integration.
- [ ] Advanced monitoring and reporting.

*The planned features will be added as the project develops.*

## Local Setup

### Prerequisites

- Python 3.12 or compatible version.
- PostgreSQL 17.
- DBeaver or another PostgreSQL client.
- Git.

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/finpulse-data-engineering-platform.git
```

### 2. Navigate to the project

```bash
cd finpulse-data-engineering-platform
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment (Windows)

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root.

Example:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=finpulse_db
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
```

Use your own local PostgreSQL credentials. Never commit your `.env` file.

### 7. Database setup

Execute the SQL scripts inside the `database/` directory in the appropriate order to create the database tables.

Use the scripts and instructions provided in the repository.

### 8. Run the Data Quality Engine

```bash
python src/data_quality_engine.py
```

## Learning Outcomes

Through this project, I am developing practical knowledge of:

- Python-based database operations.
- PostgreSQL database design.
- SQL-based data validation.
- Data quality engineering.
- Data auditing and monitoring.
- Exception handling and quarantine management.
- Data pipeline architecture.

## Future Vision

The long-term goal is to evolve FinPulse into a more advanced Data Engineering platform by incorporating cloud infrastructure, distributed data processing, orchestration and monitoring technologies.

## Project Information

**Project:** FinPulse – Intelligent Financial Data Operations Platform

**Category:** Personal Data Engineering Portfolio Project

**Development Status:** In Progress

**Purpose:** Learning, practical implementation and Data Engineering skill development.

**Data:** Synthetic financial data generated for educational purposes.

---

*Built as a continuous learning project to explore real-world Data Engineering concepts and technologies.*
