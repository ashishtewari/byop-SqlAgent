"""Generate sample data for the multi-database SQL agent.

Populates sales.db, hr.db, and finance.db with fake data (customers, orders,
employees, leave records, expenses, refunds) using Faker and the URIs from .env.
Run from project root: python data/generate_data.py
"""

import os
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
from faker import Faker
from sqlalchemy import create_engine
import pandas as pd

load_dotenv()
fake = Faker()

# ================= DB CONNECTIONS =================

sales_engine = create_engine(os.getenv("SALES_DB_URI"))
hr_engine = create_engine(os.getenv("HR_DB_URI"))
finance_engine = create_engine(os.getenv("FINANCE_DB_URI"))

# ================= CONFIG =================

NUM_CUSTOMERS = 200
NUM_PRODUCTS = 50
NUM_EMPLOYEES = 100
NUM_ORDERS = 1000
NUM_EXPENSES = 500

# ================= SALES DATA =================


def generate_sales_data() -> None:
    """Generate and load sales database with customers, products, orders, and order items.

    Creates NUM_CUSTOMERS, NUM_PRODUCTS, NUM_ORDERS with random order items.
    Writes to the sales_engine (sales.db by default). Replaces existing tables.
    """
    print("Generating Sales Data...")

    regions = ["North America", "Europe", "Asia", "South America"]

    customers = pd.DataFrame({
        "customer_id": range(1, NUM_CUSTOMERS + 1),
        "name": [fake.name() for _ in range(NUM_CUSTOMERS)],
        "email": [fake.email() for _ in range(NUM_CUSTOMERS)],
        "region": [random.choice(regions) for _ in range(NUM_CUSTOMERS)]
    })

    products = pd.DataFrame({
        "product_id": range(1, NUM_PRODUCTS + 1),
        "product_name": [fake.word().capitalize() for _ in range(NUM_PRODUCTS)],
        "price": [round(random.uniform(10, 500), 2) for _ in range(NUM_PRODUCTS)]
    })

    orders = []
    order_items = []

    for order_id in range(1, NUM_ORDERS + 1):
        customer_id = random.randint(1, NUM_CUSTOMERS)
        order_date = fake.date_between(start_date="-1y", end_date="today")

        orders.append({
            "order_id": order_id,
            "customer_id": customer_id,
            "order_date": order_date
        })

        num_items = random.randint(1, 5)
        for _ in range(num_items):
            product_id = random.randint(1, NUM_PRODUCTS)
            quantity = random.randint(1, 5)
            order_items.append({
                "order_id": order_id,
                "product_id": product_id,
                "quantity": quantity
            })

    pd.DataFrame(orders).to_sql("orders", sales_engine, if_exists="replace", index=False)
    customers.to_sql("customers", sales_engine, if_exists="replace", index=False)
    products.to_sql("products", sales_engine, if_exists="replace", index=False)
    pd.DataFrame(order_items).to_sql("order_items", sales_engine, if_exists="replace", index=False)

    print("Sales Data Generated.")

# ================= HR DATA =================


def generate_hr_data() -> None:
    """Generate and load HR database with employees and leave records.

    Creates NUM_EMPLOYEES with departments, hire dates, salaries, and multiple
    leave records per employee. Writes to hr_engine (hr.db). Replaces existing tables.
    """
    print("Generating HR Data...")

    departments = ["Engineering", "Sales", "HR", "Finance", "Marketing"]

    employees = []
    leave_records = []

    for emp_id in range(1, NUM_EMPLOYEES + 1):
        hire_date = fake.date_between(start_date="-5y", end_date="-1y")
        dept = random.choice(departments)

        employees.append({
            "employee_id": emp_id,
            "name": fake.name(),
            "department": dept,
            "hire_date": hire_date,
            "salary": random.randint(50000, 150000)
        })

        # Leave records
        for _ in range(random.randint(5, 25)):
            leave_days = random.randint(1, 5)
            leave_records.append({
                "employee_id": emp_id,
                "leave_days": leave_days,
                "leave_date": fake.date_between(start_date="-1y", end_date="today")
            })

    pd.DataFrame(employees).to_sql("employees", hr_engine, if_exists="replace", index=False)
    pd.DataFrame(leave_records).to_sql("leave_records", hr_engine, if_exists="replace", index=False)

    print("HR Data Generated.")

# ================= FINANCE DATA =================


def generate_finance_data() -> None:
    """Generate and load finance database with expenses and refunds.

    Creates NUM_EXPENSES with categories, amounts, dates; a subset have
    associated refund records. Writes to finance_engine (finance.db). Replaces existing tables.
    """
    print("Generating Finance Data...")

    categories = ["Travel", "Marketing", "Software", "Office Supplies"]

    expenses = []
    refunds = []

    for i in range(1, NUM_EXPENSES + 1):
        amount = round(random.uniform(100, 5000), 2)
        expense_date = fake.date_between(start_date="-1y", end_date="today")

        expenses.append({
            "expense_id": i,
            "category": random.choice(categories),
            "amount": amount,
            "expense_date": expense_date
        })

        # Random refunds
        if random.random() < 0.3:
            refund_days = random.randint(5, 60)
            refunds.append({
                "refund_id": i,
                "original_expense_id": i,
                "refund_date": expense_date + timedelta(days=refund_days)
            })

    pd.DataFrame(expenses).to_sql("expenses", finance_engine, if_exists="replace", index=False)
    pd.DataFrame(refunds).to_sql("refunds", finance_engine, if_exists="replace", index=False)

    print("Finance Data Generated.")

# ================= RUN =================

if __name__ == "__main__":
    generate_sales_data()
    generate_hr_data()
    generate_finance_data()
    print("\nAll Databases Populated Successfully.")