"""Task 4.1: Complex conditional lookups with Q objects.

Usage:  python part4_q_objects.py
"""
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "training_system.settings")
django.setup()

from django.db.models import Q  # noqa: E402
from core.models import Employee  # noqa: E402

print("=" * 60)
print("TASK 4.1 - Q OBJECTS")
print("=" * 60)

# Query 1: employees in the IT department OR earning more than 70,000
query_or = Employee.objects.filter(
    Q(department__code="IT") | Q(salary__gt=70000)
)
print("\nQuery 1 (IT department OR salary > 70,000)")
print("SQL :", query_or.query)
print("OR Query Results:", list(query_or))

# Query 2: employees named "John" AND NOT in the HR department
query_not = Employee.objects.filter(
    Q(first_name__icontains="John") & ~Q(department__code="HR")
)
print("\nQuery 2 (first name contains 'John' AND NOT in HR)")
print("SQL :", query_not.query)
print("AND NOT Query Results:", list(query_not))
