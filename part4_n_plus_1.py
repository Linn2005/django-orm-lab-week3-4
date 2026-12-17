"""Task 4.3: Diagnosing and solving the N+1 query problem.

Usage:  python part4_n_plus_1.py
"""
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "training_system.settings")
django.setup()

import django.db  # noqa: E402
from core.models import Course, Employee  # noqa: E402

print("=" * 60)
print("TASK 4.3 - N+1 QUERY PROBLEM")
print("=" * 60)

# --- Unoptimized (N+1) -----------------------------------------------------
print("\n[1] Unoptimized query (N+1 problem)")
django.db.reset_queries()

employees = Employee.objects.all()
for emp in employees:
    print(f"Employee: {emp.first_name}, Department: {emp.department.name}")

print(f"Total Queries Executed (Unoptimized): {len(django.db.connection.queries)}")

# --- Solution 1: select_related (ForeignKey) -------------------------------
print("\n[2] Solution 1: select_related()  (single JOIN query)")
django.db.reset_queries()

optimized_employees = Employee.objects.select_related("department").all()
for emp in optimized_employees:
    print(f"Employee: {emp.first_name}, Department: {emp.department.name}")

print(f"Total Queries with select_related: {len(django.db.connection.queries)}")

# --- Solution 2: prefetch_related (ManyToMany) -----------------------------
print("\n[3] Solution 2: prefetch_related()  (2 batch queries)")
django.db.reset_queries()

courses = Course.objects.prefetch_related("attendees").all()
for course in courses:
    attendee_names = [emp.first_name for emp in course.attendees.all()]
    print(f"Course: {course.code}, Attendees: {', '.join(attendee_names)}")

print(f"Total Queries with prefetch_related: {len(django.db.connection.queries)}")
