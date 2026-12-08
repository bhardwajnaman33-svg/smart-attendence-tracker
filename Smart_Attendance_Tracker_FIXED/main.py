import csv
import os
from datetime import date, datetime
from collections import Counter

# Always store project files beside this script, regardless of terminal location.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHARTS_DIR = os.path.join(BASE_DIR, "charts")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

# Optional analytics libraries are imported only when option 8 is selected.
# The attendance menu and CSV storage work with Python's standard library alone.


# -------------------- CONSTANTS AND CUSTOM EXCEPTIONS --------------------

STATUS_OPTIONS = ("P", "A")  # tuple: allowed attendance values
ATTENDANCE_THRESHOLD = 75


class InvalidRollNumberError(Exception):
    """Raised when a roll number is missing or does not exist."""


class DuplicateRecordError(Exception):
    """Raised when attendance for a course and date already exists."""


# -------------------- OOP: INHERITANCE AND POLYMORPHISM --------------------

class Student:
    def __init__(self, roll_number, name):
        self.__roll_number = str(roll_number).strip()  # encapsulation
        self.__name = str(name).strip()

    @property
    def roll_number(self):
        return self.__roll_number

    @property
    def name(self):
        return self.__name

    def student_type(self):
        return "Student"


class UGStudent(Student):
    def student_type(self):
        # Method override demonstrates polymorphism.
        return "Undergraduate"


class Course:
    def __init__(self, course_name):
        self.__course_name = str(course_name).strip()

    @property
    def course_name(self):
        return self.__course_name


# -------------------- RECURSION / CODING PATTERNS --------------------

def recursive_sum(numbers):
    """Return the sum of a list using recursion."""
    if not numbers:
        return 0
    return numbers[0] + recursive_sum(numbers[1:])


def calculate_percentage(statuses):
    valid_statuses = [status for status in statuses if status in STATUS_OPTIONS]
    total = len(valid_statuses)
    present = valid_statuses.count("P")
    return (present / total * 100) if total else 0.0


# -------------------- MAIN APPLICATION --------------------

class AttendanceTracker:
    def __init__(self):
        self.students = {}       # dictionary: roll number -> Student
        self.courses = {}        # dictionary: course name -> Course
        self.attendance = {}     # dictionary: course -> roll -> list of P/A
        self.dates = {}          # dictionary: course -> list of dates
        self.load_data()

    # ---------- STUDENT AND COURSE MANAGEMENT ----------

    def add_student(self):
        roll = input("Enter roll number: ").strip()
        name = input("Enter student name: ").strip()

        if not roll or not roll.replace("-", "").isalnum():
            print("Invalid roll number. Use letters, numbers or hyphens.")
            return
        if roll in self.students:
            print("A student with this roll number already exists.")
            return
        if not name:
            print("Student name cannot be empty.")
            return

        self.students[roll] = UGStudent(roll, name)
        for course in self.courses:
            self.attendance[course][roll] = [""] * len(self.dates[course])

        self.save_data()
        print(f"Student {name} ({roll}) added successfully.")

    def add_course(self):
        name = input("Enter course/subject name: ").strip()
        if not name:
            print("Course name cannot be empty.")
            return
        if name in self.courses:
            print("This course already exists.")
            return

        self.courses[name] = Course(name)
        self.attendance[name] = {roll: [] for roll in self.students}
        self.dates[name] = []
        self.save_data()
        print(f"Course '{name}' added successfully.")

    # ---------- ATTENDANCE ----------

    def mark_attendance(self):
        if not self.students:
            print("Please add students first.")
            return
        if not self.courses:
            print("Please add a course first.")
            return

        course = input("Enter course name: ").strip()
        if course not in self.courses:
            print("Course not found. Check the spelling in Show Courses.")
            return

        day = input("Enter date (YYYY-MM-DD), or press Enter for today: ").strip()
        if not day:
            day = date.today().isoformat()

        try:
            datetime.strptime(day, "%Y-%m-%d")
        except ValueError:
            print("Invalid date. Please use YYYY-MM-DD.")
            return

        if day in self.dates[course]:
            print("Attendance for this course and date has already been recorded.")
            return

        print(f"\nMarking attendance for {course} on {day}")
        print("Enter P for Present or A for Absent.")
        todays_statuses = {}

        for roll, student in self.students.items():
            while True:
                status = input(f"{student.name} ({roll}) [P/A]: ").strip().upper()
                if status in STATUS_OPTIONS:
                    todays_statuses[roll] = status
                    break
                print("Invalid input. Enter P or A only.")

        self.dates[course].append(day)
        for roll in self.students:
            self.attendance[course].setdefault(roll, [])
            self.attendance[course][roll].append(todays_statuses[roll])

        self.save_data()
        print("Attendance saved successfully.")

    def check_roll_number(self, roll):
        if not roll or roll not in self.students:
            raise InvalidRollNumberError("Invalid roll number. Student not found.")

    def student_report(self):
        roll = input("Enter student roll number: ").strip()
        try:
            self.check_roll_number(roll)
        except InvalidRollNumberError as error:
            print(error)
            return

        student = self.students[roll]
        print(f"\nAttendance report: {student.name} ({roll})")
        total_present = 0
        total_classes = 0

        for course in self.courses:
            records = self.attendance[course].get(roll, [])
            present = records.count("P")
            total = sum(1 for status in records if status in STATUS_OPTIONS)
            percentage = calculate_percentage(records)
            total_present += present
            total_classes += total
            print(f"{course}: {present}/{total} classes = {percentage:.2f}%")

        overall = total_present / total_classes * 100 if total_classes else 0
        print(f"Overall attendance: {overall:.2f}%")

    def defaulter_list(self):
        print(f"\nStudents below {ATTENDANCE_THRESHOLD}% attendance:")
        defaulters = []
        students_with_records = 0

        for roll, student in self.students.items():
            statuses = [
                status
                for course in self.courses
                for status in self.attendance[course].get(roll, [])
                if status in STATUS_OPTIONS
            ]
            if statuses:
                students_with_records += 1
                percentage = calculate_percentage(statuses)
                if percentage < ATTENDANCE_THRESHOLD:
                    defaulters.append((roll, student.name, percentage))

        # lambda is used as the sort key.
        defaulters.sort(key=lambda item: item[2])
        if students_with_records == 0:
            print("No attendance records found yet. First choose option 3 to mark attendance.")
            return
        if not defaulters:
            print("No defaulters found. All recorded students have at least 75% attendance.")
            return

        for roll, name, percentage in defaulters:
            print(f"{roll} - {name}: {percentage:.2f}%")

    # ---------- DISPLAY / SEARCH ----------

    def show_students(self):
        if not self.students:
            print("No students found. Choose option 1 to add a student, or use the included sample data.")
            return

        print("\nRoll Number | Student Name | Type")
        for roll, student in sorted(self.students.items()):
            print(f"{roll} | {student.name} | {student.student_type()}")

    def show_courses(self):
        if not self.courses:
            print("No courses found. Choose option 2 to add a course, or use the included sample data.")
            return

        print("\nCourses:")
        for name in sorted(self.courses):
            print(f"- {name}")

    def search_student(self):
        roll = input("Enter roll number to search: ").strip()
        try:
            self.check_roll_number(roll)
        except InvalidRollNumberError as error:
            print(error)
            return
        student = self.students[roll]
        print(f"Found: {student.name} | Roll: {student.roll_number} | Type: {student.student_type()}")

    # ---------- CSV STORAGE ----------

    def save_data(self):
        os.makedirs(DATA_DIR, exist_ok=True)

        with open(os.path.join(DATA_DIR, "students.csv"), "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["roll_number", "name", "student_type"])
            for roll, student in self.students.items():
                writer.writerow([roll, student.name, student.student_type()])

        with open(os.path.join(DATA_DIR, "courses.csv"), "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["course_name"])
            for course in self.courses:
                writer.writerow([course])

        with open(os.path.join(DATA_DIR, "attendance.csv"), "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["roll_number", "student_name", "course", "date", "status"])
            for course, student_records in self.attendance.items():
                for roll, statuses in student_records.items():
                    for index, status in enumerate(statuses):
                        if status in STATUS_OPTIONS and index < len(self.dates[course]):
                            writer.writerow([
                                roll,
                                self.students[roll].name,
                                course,
                                self.dates[course][index],
                                status
                            ])

    def load_data(self):
        os.makedirs(DATA_DIR, exist_ok=True)

        students_file = os.path.join(DATA_DIR, "students.csv")
        if os.path.exists(students_file):
            with open(students_file, "r", newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    roll = row.get("roll_number", "").strip()
                    name = row.get("name", "").strip()
                    if roll and name:
                        self.students[roll] = UGStudent(roll, name)

        courses_file = os.path.join(DATA_DIR, "courses.csv")
        if os.path.exists(courses_file):
            with open(courses_file, "r", newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    name = row.get("course_name", "").strip()
                    if name:
                        self.courses[name] = Course(name)
                        self.attendance[name] = {roll: [] for roll in self.students}
                        self.dates[name] = []

        attendance_file = os.path.join(DATA_DIR, "attendance.csv")
        if os.path.exists(attendance_file):
            with open(attendance_file, "r", newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    roll = row.get("roll_number", "").strip()
                    course = row.get("course", "").strip()
                    day = row.get("date", "").strip()
                    status = row.get("status", "").strip().upper()

                    if roll not in self.students or course not in self.courses:
                        continue
                    if status not in STATUS_OPTIONS or not day:
                        continue

                    if day not in self.dates[course]:
                        self.dates[course].append(day)
                    self.attendance[course].setdefault(roll, [])
                    date_index = self.dates[course].index(day)
                    while len(self.attendance[course][roll]) < len(self.dates[course]):
                        self.attendance[course][roll].append("")
                    self.attendance[course][roll][date_index] = status

        # Keep each student's record aligned with the course date list.
        for course in self.courses:
            for roll in self.students:
                self.attendance[course].setdefault(roll, [])
                while len(self.attendance[course][roll]) < len(self.dates[course]):
                    self.attendance[course][roll].append("")

    # ---------- UNIT 4: PANDAS, NUMPY, MATPLOTLIB, SEABORN ----------

    def build_dataframe(self):
        # Import pandas only when analytics are requested, not when the app starts.
        import pandas as pd

        rows = []
        for course, student_records in self.attendance.items():
            for roll, statuses in student_records.items():
                student = self.students.get(roll)
                if not student:
                    continue
                for index, status in enumerate(statuses):
                    if status in STATUS_OPTIONS and index < len(self.dates[course]):
                        rows.append({
                            "roll_number": roll,
                            "student_name": student.name,
                            "course": course,
                            "date": self.dates[course][index],
                            "status": status
                        })

        columns = ["roll_number", "student_name", "course", "date", "status"]
        df = pd.DataFrame(rows, columns=columns)

        if df.empty:
            return df

        # Data cleaning: remove incomplete rows and duplicate records.
        df = df.dropna(subset=columns)
        df = df.drop_duplicates(subset=["roll_number", "course", "date"])
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date"])
        df = df[df["status"].isin(STATUS_OPTIONS)]
        return df

    def show_analytics(self):
        # These libraries are optional for the core attendance application.
        # Some Windows computers block their compiled DLL files through App Control.
        try:
            import numpy as np
            import matplotlib.pyplot as plt
            import seaborn as sns
            import pandas as pd
        except (ImportError, OSError) as error:
            print("\nAdvanced analytics libraries could not be loaded.")
            print("The attendance application will continue using its built-in Python analytics.")
            print(f"Library detail: {error}")
            self.show_basic_analytics()
            return

        df = self.build_dataframe()
        if df.empty:
            print("No attendance data available. Add students, courses and mark attendance first.")
            return

        os.makedirs(CHARTS_DIR, exist_ok=True)
        os.makedirs(REPORTS_DIR, exist_ok=True)

        # Filtering and grouping with Pandas.
        subject_summary = (
            df.assign(present=(df["status"] == "P").astype(int))
              .groupby("course")["present"].mean()
              .mul(100)
              .reset_index(name="attendance_percentage")
        )

        daily_summary = (
            df.assign(present=(df["status"] == "P").astype(int))
              .groupby("date")["present"].mean()
              .mul(100)
              .reset_index(name="attendance_percentage")
              .sort_values("date")
        )

        student_summary = (
            df.assign(present=(df["status"] == "P").astype(int))
              .groupby(["roll_number", "student_name"])["present"]
              .agg(["sum", "count", "mean"])
              .reset_index()
        )
        student_summary["attendance_percentage"] = student_summary["mean"] * 100

        # NumPy statistics.
        percentages = student_summary["attendance_percentage"].to_numpy(dtype=float)
        average = float(np.mean(percentages)) if len(percentages) else 0.0
        std_dev = float(np.std(percentages)) if len(percentages) else 0.0
        median = float(np.median(percentages)) if len(percentages) else 0.0

        # Coding pattern: frequency count.
        status_counts = Counter(df["status"])
        total_records = len(df)
        present_count = status_counts.get("P", 0)
        absent_count = status_counts.get("A", 0)

        # Chart 1: subject-wise bar chart.
        plt.figure(figsize=(8, 5))
        sns.barplot(data=subject_summary, x="course", y="attendance_percentage")
        plt.title("Subject-wise Average Attendance")
        plt.xlabel("Course")
        plt.ylabel("Attendance (%)")
        plt.ylim(0, 100)
        plt.xticks(rotation=20, ha="right")
        plt.tight_layout()
        plt.savefig(os.path.join(CHARTS_DIR, "subject_attendance.png"))
        plt.close()

        # Chart 2: daily attendance trend.
        plt.figure(figsize=(8, 5))
        plt.plot(daily_summary["date"], daily_summary["attendance_percentage"], marker="o")
        plt.title("Day-wise Attendance Trend")
        plt.xlabel("Date")
        plt.ylabel("Attendance (%)")
        plt.ylim(0, 100)
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        plt.savefig(os.path.join(CHARTS_DIR, "daily_attendance_trend.png"))
        plt.close()

        # Chart 3: distribution of student attendance.
        plt.figure(figsize=(8, 5))
        sns.histplot(data=student_summary, x="attendance_percentage", bins=10, kde=True)
        plt.title("Distribution of Student Attendance")
        plt.xlabel("Attendance (%)")
        plt.ylabel("Number of Students")
        plt.xlim(0, 100)
        plt.tight_layout()
        plt.savefig(os.path.join(CHARTS_DIR, "attendance_distribution.png"))
        plt.close()

        # Chart 4: subject/student heatmap (extra).
        heatmap_data = df.assign(present=(df["status"] == "P").astype(int))
        heatmap_data = heatmap_data.pivot_table(
            index="student_name", columns="course", values="present", aggfunc="mean"
        ) * 100
        plt.figure(figsize=(9, max(4, len(heatmap_data) * 0.35)))
        sns.heatmap(heatmap_data, annot=True, fmt=".0f", cmap="YlGnBu", vmin=0, vmax=100)
        plt.title("Student Attendance by Course (%)")
        plt.tight_layout()
        plt.savefig(os.path.join(CHARTS_DIR, "student_course_heatmap.png"))
        plt.close()

        # Write short insights summary to a text file.
        defaulters = student_summary[student_summary["attendance_percentage"] < ATTENDANCE_THRESHOLD]
        best_subject = subject_summary.sort_values(
            "attendance_percentage", ascending=False
        ).head(1)

        with open(os.path.join(REPORTS_DIR, "insights.txt"), "w", encoding="utf-8") as file:
            file.write("SMART ATTENDANCE TRACKER - INSIGHTS\n")
            file.write("=" * 40 + "\n")
            file.write(f"Total attendance records: {total_records}\n")
            file.write(f"Present records: {present_count}\n")
            file.write(f"Absent records: {absent_count}\n")
            file.write(f"Average student attendance: {average:.2f}%\n")
            file.write(f"Median student attendance: {median:.2f}%\n")
            file.write(f"Standard deviation: {std_dev:.2f}\n")
            file.write(f"Students below {ATTENDANCE_THRESHOLD}%: {len(defaulters)}\n")
            if not best_subject.empty:
                file.write(
                    f"Highest attendance subject: {best_subject.iloc[0]['course']} "
                    f"({best_subject.iloc[0]['attendance_percentage']:.2f}%)\n"
                )

        print("\n========== ATTENDANCE ANALYTICS ==========")
        print(f"Total records: {total_records}")
        print(f"Present: {present_count} | Absent: {absent_count}")
        print(f"Average student attendance: {average:.2f}%")
        print(f"Median student attendance: {median:.2f}%")
        print(f"Standard deviation: {std_dev:.2f}")
        print(f"Defaulters below 75%: {len(defaulters)}")
        print("\nGenerated charts:")
        print("- charts/subject_attendance.png")
        print("- charts/daily_attendance_trend.png")
        print("- charts/attendance_distribution.png")
        print("- charts/student_course_heatmap.png")
        print("- reports/insights.txt")


    def show_basic_analytics(self):
        """Generate attendance statistics without pandas, NumPy or plotting libraries."""
        os.makedirs(REPORTS_DIR, exist_ok=True)

        total_records = 0
        present_count = 0
        absent_count = 0
        student_totals = {}
        course_totals = {}

        for course, records_by_student in self.attendance.items():
            course_present = 0
            course_total = 0
            for roll, statuses in records_by_student.items():
                for status in statuses:
                    if status not in STATUS_OPTIONS:
                        continue
                    total_records += 1
                    course_total += 1
                    student_totals.setdefault(roll, [0, 0])
                    student_totals[roll][1] += 1
                    if status == "P":
                        present_count += 1
                        course_present += 1
                        student_totals[roll][0] += 1
                    else:
                        absent_count += 1
            course_totals[course] = (course_present, course_total)

        percentages = []
        defaulters = []
        for roll, (present, total) in student_totals.items():
            percentage = (present / total * 100) if total else 0.0
            percentages.append(percentage)
            if percentage < ATTENDANCE_THRESHOLD:
                defaulters.append((roll, self.students[roll].name, percentage))

        average = sum(percentages) / len(percentages) if percentages else 0.0
        sorted_percentages = sorted(percentages)
        if sorted_percentages:
            middle = len(sorted_percentages) // 2
            if len(sorted_percentages) % 2:
                median = sorted_percentages[middle]
            else:
                median = (sorted_percentages[middle - 1] + sorted_percentages[middle]) / 2
        else:
            median = 0.0

        best_course = None
        for course, (present, total) in course_totals.items():
            if total:
                percentage = present / total * 100
                if best_course is None or percentage > best_course[1]:
                    best_course = (course, percentage)

        lines = [
            "SMART ATTENDANCE TRACKER - BASIC INSIGHTS",
            "=" * 44,
            f"Total attendance records: {total_records}",
            f"Present records: {present_count}",
            f"Absent records: {absent_count}",
            f"Average student attendance: {average:.2f}%",
            f"Median student attendance: {median:.2f}%",
            f"Students below {ATTENDANCE_THRESHOLD}%: {len(defaulters)}",
        ]
        if best_course:
            lines.append(f"Highest attendance subject: {best_course[0]} ({best_course[1]:.2f}%)")
        lines.append("")
        lines.append("Note: Charts and Pandas/NumPy analysis were skipped because optional libraries could not load.")

        with open(os.path.join(REPORTS_DIR, "insights.txt"), "w", encoding="utf-8") as file:
            file.write("\n".join(lines))

        print("\n========== BASIC ATTENDANCE ANALYTICS ==========")
        print(f"Total records: {total_records}")
        print(f"Present: {present_count} | Absent: {absent_count}")
        print(f"Average student attendance: {average:.2f}%")
        print(f"Median student attendance: {median:.2f}%")
        print(f"Defaulters below {ATTENDANCE_THRESHOLD}%: {len(defaulters)}")
        if best_course:
            print(f"Highest attendance subject: {best_course[0]} ({best_course[1]:.2f}%)")
        print("\nBasic insights saved to reports/insights.txt")
        print("Charts require the optional analytics libraries to be allowed by Windows.")


# -------------------- MENU / INPUT VALIDATION --------------------

def main():
    tracker = AttendanceTracker()

    while True:
        print("\n========== SMART ATTENDANCE TRACKER ==========")
        print("1. Add Student")
        print("2. Add Course")
        print("3. Mark Attendance")
        print("4. View Student Attendance")
        print("5. Generate Analytics and Charts")
        print("6. Search Student")
        print("7. Save and Exit")

        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            tracker.add_student()
        elif choice == "2":
            tracker.add_course()
        elif choice == "3":
            tracker.mark_attendance()
        elif choice == "4":
            tracker.student_report()
        elif choice == "5":
            tracker.show_analytics()
        elif choice == "6":
            tracker.search_student()
        elif choice == "7":
            tracker.save_data()
            print("Data saved. Thank you!")
            break
        elif choice.lower() == "q":
            print("Exiting without further changes.")
            break
        else:
            print("Invalid choice. Please select from 1 to 7.")

if __name__ == "__main__":
    main()
