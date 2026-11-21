"""Part 4 ORM exercises for the DTI412 training management project.

Run from the folder containing manage.py with:
    Get-Content .\part4_practice.py | python manage.py shell

The F() salary update is demonstrated inside a transaction that is rolled
back, so re-running this file will not repeatedly increase stored salaries.
"""

import django.db
from django.db import transaction
from django.db.models import F, Q

from core.models import Course, Employee


# Task 4.1: Q object logic (OR, AND, NOT)
query_or = Employee.objects.filter(
    Q(department__code="IT") | Q(salary__gt=70000)
)
print("OR query:", list(query_or))
print("OR SQL:", query_or.query)

query_and_not = Employee.objects.filter(
    Q(first_name__icontains="John") & ~Q(department__code="HR")
)
print("AND NOT query:", list(query_and_not))
print("AND NOT SQL:", query_and_not.query)


# Task 4.2: database-side salary update using F().
# Roll back this demonstration so it is safe to run more than once.
class _RollbackDemo(Exception):
    pass


try:
    with transaction.atomic():
        Employee.objects.filter(department__code="IT").update(
            salary=F("salary") * 1.10
        )
        print(
            "IT salaries after the 10% database-side update (demonstration):",
            list(
                Employee.objects.filter(department__code="IT").values_list(
                    "first_name", "salary"
                )
            ),
        )
        raise _RollbackDemo
except _RollbackDemo:
    print("Salary demonstration rolled back; database salaries are unchanged.")


# Task 4.3: compare ordinary ForeignKey access with select_related().
django.db.reset_queries()
employees = list(Employee.objects.all())
for employee in employees:
    print(f"Unoptimized: {employee.first_name}, {employee.department.name}")
print("Unoptimized employee query count:", len(django.db.connection.queries))

django.db.reset_queries()
employees = list(Employee.objects.select_related("department").all())
for employee in employees:
    print(f"select_related: {employee.first_name}, {employee.department.name}")
print("select_related query count:", len(django.db.connection.queries))


# Task 4.3: batch-load ManyToMany attendees with prefetch_related().
django.db.reset_queries()
courses = list(Course.objects.prefetch_related("attendees").all())
for course in courses:
    names = [employee.first_name for employee in course.attendees.all()]
    print(f"{course.code} attendees: {', '.join(names)}")
print("prefetch_related query count:", len(django.db.connection.queries))


# Task 4.4: comparison for the written report.
print("""
Task 4.4 comparison:
- select_related(): ForeignKey/OneToOne; SQL JOIN; usually 1 query.
- prefetch_related(): ManyToMany/reverse ForeignKey; batched queries;
  usually 2 queries for one related collection.
- Database index: speeds suitable filters/orderings; query count varies.
""")
