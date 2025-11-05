# Banking Modern Data Stack

A modern data stack implementation for banking data processing, featuring Kafka for streaming, Debezium for CDC, Airflow for orchestration, DBT for transformations, and PostgreSQL for storage.

## Architecture

```
Banking System (Postgres)
    ↓
Debezium CDC → Kafka → Airflow → DBT → Data Warehouse
                         ↓
                      MinIO (S3)
```

## Components

- **Apache Kafka**: Real-time data streaming
- **Debezium**: Change Data Capture from PostgreSQL
- **Apache Airflow**: Workflow orchestration
- **DBT**: Data transformation and modeling
- **PostgreSQL**: Source database and data warehouse
- **MinIO**: S3-compatible object storage

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.9+
- Git

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd banking-modern-datastack
```

2. Start the services:
```bash
docker-compose up -d
```

3. Access the services:
- Airflow UI: http://localhost:8080
- MinIO Console: http://localhost:9001
- Kafka: localhost:29092
- PostgreSQL: localhost:5432

### Default Credentials

See `.env` file for all credentials.

## Project Structure

```
banking-modern-datastack/
├── docker/
│   ├── dags/              # Airflow DAG files
│   ├── logs/              # Airflow logs (gitignored)
│   └── plugins/           # Airflow plugins
├── banking_dbt/           # DBT project
│   ├── models/
│   │   ├── staging/       # Staging models
│   │   ├── marts/         # Fact and dimension tables
│   │   └── analytics/     # Analytics views
│   ├── dbt_project.yml
│   └── profiles.yml
├── scripts/
│   ├── git_push_automation.py  # Automated git operations
│   ├── git_push.sh             # Shell wrapper
│   └── README.md               # Scripts documentation
├── docker-compose.yml
├── .gitignore
├── .env
└── README.md
```

## Data Pipeline

### 1. Data Ingestion (Debezium → Kafka)

Debezium captures changes from PostgreSQL and publishes to Kafka topics:
- `banking.public.transactions`
- `banking.public.accounts`
- `banking.public.customers`

### 2. Data Processing (Airflow DAGs)

#### Banking ETL Pipeline (`banking_etl_pipeline`)
- Runs hourly
- Extracts data from Kafka
- Transforms and loads to warehouse
- Triggers DBT models

#### Data Quality Check (`data_quality_check`)
- Runs every 6 hours
- Validates data quality
- Checks for nulls, duplicates, freshness

### 3. Data Transformation (DBT)

#### Staging Layer
- `stg_transactions`: Cleaned transaction data
- `stg_accounts`: Cleaned account data

#### Marts Layer
- `fct_daily_transactions`: Daily transaction aggregates

#### Analytics Layer
- `account_summary`: Account-level analytics

## Git Automation

This project includes automated git operations for pushing data and code changes.

### Quick Push

```bash
# Push all changes with auto-generated message
python scripts/git_push_automation.py

# Push with custom message
python scripts/git_push_automation.py -m "Add new features"

# Or use the shell wrapper
./scripts/git_push.sh -m "Update models"
```

See [scripts/README.md](scripts/README.md) for detailed documentation.

## Development

### Running DBT Locally

```bash
cd banking_dbt
dbt run --profiles-dir .
dbt test --profiles-dir .
```

### Adding New DAGs

1. Create a new Python file in `docker/dags/`
2. Define your DAG using Airflow's DAG API
3. Restart Airflow to pick up changes:
```bash
docker-compose restart airflow-scheduler airflow-webserver
```

### Adding New DBT Models

1. Create SQL files in `banking_dbt/models/`
2. Update `schema.yml` with tests
3. Run DBT:
```bash
dbt run --models your_model_name
```

## Monitoring

- **Airflow UI**: Monitor DAG runs and task status
- **MinIO Console**: View stored data files
- **PostgreSQL**: Query warehouse tables directly

## Troubleshooting

### Services won't start

```bash
docker-compose down -v
docker-compose up -d
```

### Airflow DAGs not appearing

1. Check logs: `docker-compose logs airflow-scheduler`
2. Verify DAG syntax: `python docker/dags/your_dag.py`
3. Restart scheduler: `docker-compose restart airflow-scheduler`

### DBT connection issues

Verify PostgreSQL is running:
```bash
docker-compose ps postgres
```

Check connection from DBT container:
```bash
docker-compose exec airflow-webserver dbt debug --profiles-dir /opt/airflow/banking_dbt
```

## Contributing

1. Create a feature branch following the naming convention
2. Make your changes
3. Use the git automation script to commit and push
4. Create a pull request

## License

MIT License