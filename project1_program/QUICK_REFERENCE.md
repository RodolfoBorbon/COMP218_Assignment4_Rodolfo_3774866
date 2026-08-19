# PROJECT 1: QUICK REFERENCE GUIDE

## Project 1: GUI-Based Course Management System

**Student**: Rodolfo Cota Borbon (3774866)  
**Date**: 2026-08-19

---

## START HERE

```bash
cd project1_program
python3 main.py
```

The application will:

1. Automatically create the `data/` directory if needed
2. Load all existing courses from `data/*.pkl` files
3. Open the GUI window with course, student, and assessment management tools

---

## File Map

| File                                            | Purpose                                                   | Size      |
| ----------------------------------------------- | --------------------------------------------------------- | --------- |
| **main.py**                                     | Entry point; creates repository, controller, GUI          | 30 lines  |
| **models/student.py**                           | Student class; assessment records + grade calculation     | 185 lines |
| **models/course.py**                            | Course class; validation, enrollment, assessment schedule | 265 lines |
| **models/course_repository.py**                 | Persistence layer; pickle save/load                       | 220 lines |
| **controllers/course_management_controller.py** | Workflow orchestration; no GUI                            | 315 lines |
| **views/course_management_gui.py**              | Tkinter GUI; all UI controls                              | 640 lines |
| **test_harness.py**                             | Comprehensive test suite (31/31 passing)                  | 630 lines |

---

## Key Features ✓

✅ **MVC Architecture**

- Model: Student, Course (domain logic only)
- Controller: CourseManagementController (workflow, no GUI)
- View: CourseManagementGUI (display only)
- Persistence: CourseRepository (file I/O only)

✅ **Assessment Design**

- Course assessment items: immutable tuples `(id, name, weight)`
- Student records: immutable tuples `(id, weight, mark)`
- Mark updates replace tuples (respect immutability)
- Final grades calculated as weighted average

✅ **Persistence**

- Binary pickle format (`.pkl` extension)
- Normalized course filenames (`comp218.pkl`)
- Auto-save after modifications + on shutdown
- Error reporting (no silent data loss)

✅ **Validation**

- Assessment weights must total 100% (±0.01 tolerance)
- Unique course numbers, unique student IDs per course
- Mark range 0.0–100.0; non-empty identifiers
- Distributed validation across layers (View, Controller, Model, Repository)

✅ **Testing**

- 31 unit/integration tests (100% pass rate)
- No circular dependencies
- Syntax validation passed
- Import validation passed

---

## Architecture Verification

### Unidirectional Flow (No Circular Dependencies)

```
models/ ← controllers/ ← views/ ← main.py
```

**Verified**: ✓ Imports tested successfully

### Separation of Concerns

| Responsibility | Handled By                      | NO File I/O | NO Tkinter |
| -------------- | ------------------------------- | ----------- | ---------- |
| Domain logic   | Student, Course                 | ✓           | ✓          |
| Calculations   | Student.calculate_final_grade() | ✓           | ✓          |
| Persistence    | CourseRepository                | –           | ✓          |
| Workflows      | CourseManagementController      | ✓           | ✓          |
| GUI            | CourseManagementGUI             | –           | –          |

---

## Test Results

```
31/31 TESTS PASSED ✓

Coverage:
  • Student creation, validation, assessment records
  • Grade calculation (weighted average)
  • Course creation, weight validation, enrollment
  • Duplicate student ID prevention
  • Persistence (save/load with integrity check)
  • Controller workflows (complete end-to-end)
  • Edge cases (zero marks, perfect marks, tolerance)
```

Run tests: `python3 test_harness.py`

---

## GUI Workflow

### 1. Create a Course

1. Click "Add New Course"
2. Enter: Course #, Title, Revision, Date, Professor
3. Add Assessment Items (ID, Name, Weight %)
   - Total weight MUST equal 100%
4. Click "Create Course"
5. Course file saved to `data/[course].pkl`

### 2. Enroll Students

1. Select course from list
2. Click "Add Student"
3. Enter: Name, Student ID, Start Date, Tutor
4. Click "Add Student"
5. Student auto-gets zero marks for all course assessments

### 3. Record Marks

1. Select course → Select student
2. Click "Record Assessment"
3. Select assessment item
4. Enter mark (0.0–100.0)
5. Final grade auto-calculates and displays

### 4. Shutdown

1. Click "Shut Down System" OR close window
2. Confirm save
3. All courses saved to `data/`
4. Application closes

---

## File Locations & Persistence

```
data/
├── comp218.pkl          ← Course number normalized to lowercase
├── comp200.pkl
├── comp500.pkl
└── ...
```

Each `.pkl` file contains the complete Course object:

- Course info (number, title, revision, date, professor)
- Assessment schedule
- All enrolled students with their assessment records and marks

---

## Validation Rules

### Course

- Non-empty course number, title, professor name
- Assessment weights total 100% ± 0.01 (accounts for floating-point rounding)
- Unique assessment IDs within course
- Unique course numbers in system (case-insensitive)

### Student

- Non-empty name, student ID, tutor name
- Valid course start date
- Unique student ID within each course

### Assessment Mark

- 0.0 to 100.0 inclusive
- Assessment must exist in course schedule

---

## Error Handling

| Error                      | Behavior                                            |
| -------------------------- | --------------------------------------------------- |
| **Corrupted .pkl file**    | Reported on startup; other courses load normally    |
| **Duplicate course #**     | Rejected at creation; error displayed               |
| **Duplicate student ID**   | Rejected at enrollment; error displayed             |
| **Invalid weight total**   | Rejected at course creation; error displayed        |
| **Mark outside 0–100**     | Rejected at record; error displayed                 |
| **Save fails at shutdown** | Error displayed; app stays open (prevent data loss) |

---

## Code Quality Checklist

- [x] No Tkinter imports in models/ or controllers/
- [x] No class duplication (Student/Course imported, never copied)
- [x] All methods delegated to appropriate layer
- [x] Assessment records remain immutable (replace tuples, don't modify)
- [x] Final grade calculation only in Student.calculate_final_grade()
- [x] Errors reported; none silently suppressed
- [x] Docstrings on every module, class, and method
- [x] Unidirectional imports (models ← controllers ← views ← main)
- [x] main.py is small composition root (no logic)

---

## Implementation Notes

### Tolerant Grade Calculation Example

```
Assessment 1: 80 × 20% = 16
Assessment 2: 90 × 80% = 72
Final Grade: 16 + 72 = 88%
```

### Weight Tolerance Example

```
Acceptable: 33.333 + 33.333 + 33.334 = 100.0  ✓
(Within ±0.01 tolerance)
```

### Tuple Immutability in Practice

```
# When recording mark for assessment 1:
# Old: (1, 20.0, 0.0)   → New: (1, 20.0, 85.0)
# (replace entire tuple; never modify in place)
```

---

## For Evaluators

### Verify Architecture

```bash
# Check imports (should see no circular dependencies)
python3 -c "from models.student import Student; from models.course import Course; from models.course_repository import CourseRepository; from controllers.course_management_controller import CourseManagementController; print('✓ Import chain valid')"
```

### Run Tests

```bash
python3 test_harness.py
# Should output: "31 passed, 0 failed"
```

### Check File Sizes (Verify Implementation, Not Just Stubs)

```bash
wc -l models/*.py controllers/*.py views/*.py main.py
# Should total ~1,950 lines of code
```

### Verify No Duplicate Classes

```bash
grep -n "^class Student" models/student.py controllers/*.py views/*.py main.py
# Should find exactly 1 definition (in models/student.py)

grep -n "^class Course" models/course.py controllers/*.py views/*.py main.py
# Should find exactly 1 definition (in models/course.py)
```

### Test Persistence

1. Run application: `python3 main.py`
2. Create a course: "TESTCOURSE"
3. Enroll a student: ID "S999"
4. Record a mark: "85"
5. Shut down: "Shut Down System" button
6. Check file: `ls -l data/testcourse.pkl` (should exist)
7. Restart: `python3 main.py`
8. Verify course and student reload with mark intact

---

## Summary

| Criterion          | Status                                      |
| ------------------ | ------------------------------------------- |
| **Architecture**   | MVC (Model, View, Controller, Repository) ✓ |
| **Code Quality**   | No duplication, separation of concerns ✓    |
| **Persistence**    | Pickle-based with integrity checks ✓        |
| **Validation**     | Distributed across layers; robust ✓         |
| **Testing**        | 31/31 tests passing ✓                       |
| **Documentation**  | Docstrings on every module/class/method ✓   |
| **Error Handling** | Comprehensive; no silent failures ✓         |

**Status**: ✅ READY FOR EVALUATION
