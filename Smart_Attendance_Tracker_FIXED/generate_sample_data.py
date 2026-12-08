import csv
import os
from datetime import date, timedelta
import random

# Save data beside this script, not in whichever folder PowerShell is currently using.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

random.seed(101)
students = [(f"KR{100+i}", f"Student {i+1}") for i in range(20)]
courses = ["Python", "Mathematics", "Computer Fundamentals"]
start = date.today() - timedelta(days=19)

with open(os.path.join(DATA_DIR, "students.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["roll_number", "name", "student_type"])
    for roll, name in students:
        w.writerow([roll, name, "Undergraduate"])

with open(os.path.join(DATA_DIR, "courses.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["course_name"])
    for course in courses:
        w.writerow([course])

with open(os.path.join(DATA_DIR, "attendance.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["roll_number", "student_name", "course", "date", "status"])
    for course in courses:
        for day_offset in range(10):
            day = (start + timedelta(days=day_offset)).isoformat()
            for roll, name in students:
                status = "P" if random.random() < 0.82 else "A"
                w.writerow([roll, name, course, day, status])

print("Sample data generated successfully.")
print("20 students, 3 courses and 600 attendance records saved in the project's data folder.")
print("Warning: existing CSV data in this project folder has been replaced.")
