
cat > airport_baggage_dag.py <<'EOF'
from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from datetime import datetime
import csv


def load_baggage():
    with open("/opt/airflow/dags/airport_baggage.csv", newline="") as file:
        records = list(csv.DictReader(file))

    print("Baggage records loaded:", records)
    return records


def identify_review_bags(**context):
    records = context["ti"].xcom_pull(task_ids="load_baggage")

    review_bags = [
        bag["bag_id"]
        for bag in records
        if bag["screening_status"] == "Review"
        or int(bag["weight_kg"]) > 23
    ]

    print("Bags requiring manual review:", review_bags)
    return review_bags


def calculate_total_weight(**context):
    records = context["ti"].xcom_pull(task_ids="load_baggage")

    total_weight = sum(
        int(bag["weight_kg"])
        for bag in records
    )

    print("Total baggage weight:", total_weight)
    return total_weight


def generate_report(**context):
    records = context["ti"].xcom_pull(task_ids="load_baggage")

    review_bags = context["ti"].xcom_pull(
        task_ids="identify_review_bags"
    )

    total_weight = context["ti"].xcom_pull(
        task_ids="calculate_total_weight"
    )

    print("AIRPORT BAGGAGE SCREENING REPORT")
    print("--------------------------------")
    print("Total Number of Bags:", len(records))
    print("Bags Requiring Manual Review:", review_bags)
    print("Total Baggage Weight (kg):", total_weight)


with DAG(
    dag_id="airport_baggage_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False
) as dag:

    task1 = PythonOperator(
        task_id="load_baggage",
        python_callable=load_baggage
    )

    task2 = PythonOperator(
        task_id="identify_review_bags",
        python_callable=identify_review_bags
    )

    task3 = PythonOperator(
        task_id="calculate_total_weight",
        python_callable=calculate_total_weight
    )

    task4 = PythonOperator(
        task_id="generate_report",
        python_callable=generate_report
    )

    task1 >> [task2, task3]
    [task2, task3] >> task4

EOF
