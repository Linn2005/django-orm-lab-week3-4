"""Populate the database with the sample records from Lab 3-4 (Step 3.5).

Usage:
    python seed_data.py

The script is safe to run more than once: records that already exist are
left unchanged.
"""
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "training_system.settings")
django.setup()

from core.models import Course, Department, Employee, TrainingRecord  # noqa: E402


def main():
    # Departments
    hr, _ = Department.objects.get_or_create(code="HR", defaults={"name": "Human Resources"})
    it, _ = Department.objects.get_or_create(code="IT", defaults={"name": "Information Technology"})
    fin, _ = Department.objects.get_or_create(code="FIN", defaults={"name": "Finance"})

    # Employees
    def employee(code, first, last, email, salary, dept):
        obj, _ = Employee.objects.get_or_create(
            employee_code=code,
            defaults={"first_name": first, "last_name": last, "email": email,
                      "salary": salary, "department": dept},
        )
        return obj

    e1 = employee("EMP001", "John", "Doe", "john@example.com", 65000.00, it)
    e2 = employee("EMP002", "Jane", "Smith", "jane@example.com", 75000.00, it)
    e3 = employee("EMP003", "Alice", "Johnson", "alice@example.com", 55000.00, hr)
    employee("EMP004", "Bob", "Brown", "bob@example.com", 60000.00, fin)

    # Courses
    c1, _ = Course.objects.get_or_create(
        code="SEC101", defaults={"title": "Cybersecurity Essentials", "capacity": 25})
    c2, _ = Course.objects.get_or_create(
        code="DEV201", defaults={"title": "Advanced Django ORM", "capacity": 30})

    # Training records
    def record(emp, course, status, score=None):
        TrainingRecord.objects.get_or_create(
            employee=emp, course=course,
            defaults={"completion_status": status, "score": score})

    record(e1, c1, "COMPLETED", 88.50)
    record(e1, c2, "IN_PROGRESS")
    record(e2, c2, "COMPLETED", 95.00)
    record(e3, c1, "REGISTERED")

    print("Seed data loaded:")
    print("  Departments:     ", Department.objects.count())
    print("  Employees:       ", Employee.objects.count())
    print("  Courses:         ", Course.objects.count())
    print("  Training records:", TrainingRecord.objects.count())


if __name__ == "__main__":
    main()
