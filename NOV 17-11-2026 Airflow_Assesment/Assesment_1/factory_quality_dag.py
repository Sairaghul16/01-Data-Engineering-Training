cat > factory_quality_dag.py <<'EOF'
from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from datetime import datetime
import csv


def load_batches():
    with open("/opt/airflow/dags/factory_batches.csv", newline="") as file:
        batches = list(csv.DictReader(file))

    print("Batches loaded:", batches)
    return batches


def check_quality(**context):
    batches = context["ti"].xcom_pull(task_ids="load_batches")

    review_batches = []

    for b in batches:
        units = int(b["units_produced"])
        defective = int(b["defective_units"])

        percentage = (defective / units) * 100

        if percentage > 5:
            review_batches.append(b["batch_id"])

    print("Batches requiring quality review:", review_batches)
    return review_batches


def calculate_value(**context):
    batches = context["ti"].xcom_pull(task_ids="load_batches")

    total_value = sum(
        int(b["units_produced"]) * int(b["value_per_unit"])
        for b in batches
    )

    print("Total production value:", total_value)
    return total_value


def generate_report(**context):
    batches = context["ti"].xcom_pull(task_ids="load_batches")

    review_batches = context["ti"].xcom_pull(
        task_ids="check_quality"
    )

    total_value = context["ti"].xcom_pull(
        task_ids="calculate_value"
    )

    print("FACTORY QUALITY REPORT")
    print("--------------------------")
    print("Total Batches:", len(batches))
    print("Batches Requiring Review:", review_batches)
    print("Total Production Value: Rs.", total_value)


with DAG(
    dag_id="factory_quality_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False
) as dag:

    task1 = PythonOperator(
        task_id="load_batches",
        python_callable=load_batches
    )

    task2 = PythonOperator(
        task_id="check_quality",
        python_callable=check_quality
    )

    task3 = PythonOperator(
        task_id="calculate_value",
        python_callable=calculate_value
    )

    task4 = PythonOperator(
        task_id="generate_report",
        python_callable=generate_report
    )

    task1 >> [task2, task3]
    [task2, task3] >> task4

EOF
