import sqlite3
import csv

conn = sqlite3.connect("data/hospital.db")

conn.row_factory = sqlite3.Row

def run_query(conn, sql):
    cursor = conn.execute(sql)
    rows = cursor.fetchall()
    return rows


def save_csv(rows, path):
    with open(path, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(rows[0].keys())
        writer.writerows(rows)

reports = ["02_revenue", "02.1_revenue_by_facility","03_denials","03.1_denial_reasons","04_unbilled","04.1_unbilled_summary","05_ar_aging","05.1_ar_age_groups","06_length_of_stay", "07_readmissions", "08_provider_workload"]

for name in reports:
    with open(f"sql/{name}.sql") as file:
        sql = file.read()
    result = run_query(conn, sql)
    save_csv(result, f"output/{name}.csv")

conn.close()