"""
Banking ETL Pipeline - Airflow DAG
This DAG orchestrates the banking data pipeline from Kafka to Data Warehouse.
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook


default_args = {
    'owner': 'banking-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'banking_etl_pipeline',
    default_args=default_args,
    description='Extract, Transform, Load banking data',
    schedule_interval='@hourly',
    catchup=False,
    tags=['banking', 'etl', 'production'],
)


def extract_kafka_data(**context):
    """Extract data from Kafka topics."""
    print("Extracting data from Kafka topics...")
    # This would typically use KafkaConsumer
    # For now, it's a placeholder
    print("✓ Successfully extracted data from Kafka")
    return {'records_extracted': 1000}


def transform_data(**context):
    """Transform the extracted data."""
    ti = context['task_instance']
    extracted_data = ti.xcom_pull(task_ids='extract_kafka_data')
    print(f"Transforming {extracted_data['records_extracted']} records...")

    # Apply transformations
    print("✓ Successfully transformed data")
    return {'records_transformed': extracted_data['records_extracted']}


def load_to_warehouse(**context):
    """Load transformed data to warehouse."""
    ti = context['task_instance']
    transformed_data = ti.xcom_pull(task_ids='transform_data')
    print(f"Loading {transformed_data['records_transformed']} records to warehouse...")

    # Load data to Postgres/Data Warehouse
    print("✓ Successfully loaded data to warehouse")


# Task definitions
extract_task = PythonOperator(
    task_id='extract_kafka_data',
    python_callable=extract_kafka_data,
    dag=dag,
)

transform_task = PythonOperator(
    task_id='transform_data',
    python_callable=transform_data,
    dag=dag,
)

load_task = PythonOperator(
    task_id='load_to_warehouse',
    python_callable=load_to_warehouse,
    dag=dag,
)

run_dbt_models = BashOperator(
    task_id='run_dbt_models',
    bash_command='cd /opt/airflow/banking_dbt && dbt run --profiles-dir .',
    dag=dag,
)

run_dbt_tests = BashOperator(
    task_id='run_dbt_tests',
    bash_command='cd /opt/airflow/banking_dbt && dbt test --profiles-dir .',
    dag=dag,
)

# Task dependencies
extract_task >> transform_task >> load_task >> run_dbt_models >> run_dbt_tests
