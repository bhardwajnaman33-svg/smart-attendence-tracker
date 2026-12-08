# Smart Attendance Tracker (CSE101)

## Requirements
- Python 3.9 or newer
- The main attendance menu uses only Python's built-in libraries.
- pandas, numpy, matplotlib and seaborn are optional and are used for advanced charts/analytics.

## Setup (Windows)
Open Command Prompt or VS Code terminal in this folder and run:

```bash
py main.py
```

If `py` does not work, use `python` instead.

## How to use
This download includes sample data: 20 students, 3 courses and 600 attendance records. The sample records let you test attendance reports, search and analytics immediately.

1. Choose **1** to add another student (roll numbers must be unique).
2. Choose **2** to add another course/subject.
3. Choose **3** to mark attendance. Enter `P` or `A` for each student.
4. Choose **4** to view a student attendance report.
5. Choose **5** to generate analytics. If Windows allows the optional libraries to load, four charts are generated. If Windows blocks them, the app creates basic attendance statistics and saves them to `reports/insights.txt` instead.
6. Choose **6** to search for a student.
7. Choose **7** to save and exit.

## Files created automatically
- `data/students.csv`: student details
- `data/courses.csv`: course list
- `data/attendance.csv`: attendance records
- `charts/`: four PNG charts
- `reports/insights.txt`: analysis summary

The program always reads and writes its `data`, `charts` and `reports` folders relative to `main.py`, even if the terminal starts in another directory.

## Notes
- Attendance is recorded once per course per date.
- Attendance percentage is calculated from recorded P/A sessions only.
- A student with no attendance records is not listed as a defaulter.
- The application uses a terminal menu, not a browser.

## Optional advanced analytics
If your Windows security policy allows the required libraries, install them with:

```bash
py -m pip install -r requirements.txt
```

If you see an “Application Control policy has blocked this file” error, do not disable Windows security. The main attendance features will still work; ask your device administrator to review the blocked library file if you need the advanced charts for your submission.
