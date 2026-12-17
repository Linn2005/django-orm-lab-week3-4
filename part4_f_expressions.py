"""Task 4.2: Database-side calculations with F expressions.

Usage:  python part4_f_expressions.py

NOTE: this script gives a 10% raise to every IT employee each time it runs,
so run it only once. (`python seed_data.py` creates missing records only; it
does not reset salaries.)
"""
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "training_system.settings")
django.setup()

from django.db.models import F  # noqa: E402
from core.models import Employee  # noqa: E402

print("=" * 60)
print("TASK 4.2 - F EXPRESSIONS")
print("=" * 60)

print("\nBefore the update:")
for emp in Employee.objects.filter(department__code="IT"):
    print(f"{emp.first_name} Current Salary: {emp.salary}")

# Grant a 10% salary increase directly inside the DB engine (atomic)
updated = Employee.objects.filter(department__code="IT").update(
    salary=F("salary") * 1.10
)
print(f"\nRows updated in a single SQL UPDATE: {updated}")

print("\nAfter the update:")
for emp in Employee.objects.filter(department__code="IT"):
    print(f"{emp.first_name} New Salary: {emp.salary}")
