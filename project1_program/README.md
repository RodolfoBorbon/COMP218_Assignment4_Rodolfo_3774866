# 📚 PROJECT 1: GUI-Based Course Management System

**Student**: Rodolfo Cota Borbon (ID: 3774866)  
**Course**: COMP218 – Introduction to Computer Programming with Python  
**Assignment**: Assignment 4, Project 1  
**Completion Date**: 2026-08-23

---

## 📋 Summary

**Project 1: GUI-Based Course Management System** is a fully implemented Python application that provides a graphical interface for managing courses, enrolling students, and recording assessment marks. The application features a clean Model-View-Controller (MVC) architecture with persistent data storage using pickle serialization.

---

## 🚀 How to Run the Application

### Prerequisites

- Python 3.7 or higher
- Tkinter (included with most Python installations)

### Quick Start

```bash
# Navigate to the project directory
cd project1_program

# Run the application
python3 main.py
```

**What happens on startup:**

1. Application creates the `data/` directory if it doesn't exist
2. Loads all existing courses from `data/*.pkl` files
3. Opens the GUI window with the course management interface

---

## 📁 Project Structure

```
project1_program/
├── main.py                                  # Application entry point
├── models/                                  # Domain model layer
│   ├── __init__.py
│   ├── student.py                           # Student class
│   ├── course.py                            # Course class
│   └── course_repository.py                 # Persistence layer
├── controllers/                             # Application coordination
│   ├── __init__.py
│   └── course_management_controller.py      # Workflow orchestration
├── views/                                   # GUI layer
│   ├── __init__.py
│   └── course_management_gui.py             # Tkinter interface
├── data/                                    # Persistent storage (auto-created)
└── README.md                                # This file
```

---

## ✨ Key Features Implemented

### Domain Model

- **Student Class**: Represents a student with name, ID, start date, tutor, and assessment records
- **Course Class**: Represents a course with number, title, assessment schedule, and enrolled students
- **Assessment Records**: Immutable tuples (id, weight, mark) for tracking student performance
- **Grade Calculation**: Single authoritative implementation of weighted average calculation

### Persistence Layer

- **Binary Pickle Format**: Courses saved as `.pkl` files in the `data/` directory
- **Normalized Filenames**: Course numbers converted to lowercase (e.g., `COMP218.pkl` → `comp218.pkl`)
- **Auto-Save**: Changes persisted after each modification and on application shutdown
- **Type Verification**: Deserialized objects validated to ensure data integrity
- **Error Reporting**: Corrupted files reported without silently losing data

### Graphical User Interface

- **Course Management**: Create new courses or select from existing ones
- **Student Enrollment**: Add students to courses with automatic assessment record initialization
- **Assessment Tracking**: Record and update student marks for course assessments
- **Grade Display**: Automatically calculated final grades based on weighted assessments
- **Safe Shutdown**: Saves all courses before closing the application

### Validation System

- **Weight Validation**: Assessment weights must total 100% (±0.01 tolerance)
- **Uniqueness Checks**: Unique course numbers and student IDs per course
- **Mark Range**: Assessment marks must be between 0.0 and 100.0
- **Non-Empty Fields**: All identifiers and names must be non-empty strings
- **Distributed Validation**: Checks performed at View, Controller, and Model layers

### Architecture Design

- **MVC Pattern**: Clear separation between Model (domain), View (GUI), and Controller (workflow)
- **Repository Pattern**: Persistence logic isolated from domain classes
- **Unidirectional Dependencies**: models ← controllers ← views ← main
- **No Circular Dependencies**: Import chain verified ✓

---

## 🎮 GUI Workflow

### 1. Application Startup

- Load all courses from `data/` directory
- Display initial GUI with empty course list

### 2. Course Management

- **Create Course**: Enter course details and click "Create Course"
- **Select Course**: Click on a course in the list to select it
- **View Course Info**: Selected course details displayed at the top

### 3. Student Enrollment

- **Add Student**: Select a course, enter student details, click "Add Student"
- **Auto-Initialize**: Assessment records created automatically with zero marks
- **Select Student**: Click on a student name to select them

### 4. Assessment Recording

- **Record Mark**: Select a student and assessment, enter mark value
- **Update Record**: Mark overwrites previous entry (respecting immutability)
- **Automatic Recalculation**: Final grade updates instantly using weighted average

### 5. Data Persistence

- **Auto-Save**: Each modification triggers save to disk
- **On Shutdown**: All courses saved before application closes
- **Recovery**: Restart application to load all saved data

---

## 🔧 Technical Features

### Python Packages Used

- **tkinter**: Built-in GUI framework for creating the user interface
- **pickle**: Standard library for binary serialization and persistence
- **pathlib**: Modern file path handling (auto-created data directory)
- **collections.namedtuple**: Used for assessment records (immutable tuples)

### Import Flow

```
main.py
  ├── imports CourseRepository (models.course_repository)
  ├── imports CourseManagementController (controllers.course_management_controller)
  └── imports CourseManagementGUI (views.course_management_gui)

controllers/course_management_controller.py
  ├── imports Course (models.course)
  ├── imports Student (models.student)
  └── imports CourseRepository (models.course_repository)

views/course_management_gui.py
  └── imports CourseManagementController (controllers.course_management_controller)

models/course.py
  └── imports Student (models.student)

models/course_repository.py
  └── imports Course (models.course)
```

**Verification**: ✓ No circular dependencies detected

---

## ⚙️ Technical Details

### Domain Model Layer (models/)

#### Student Class (`models/student.py`)

- **Attributes**: name, id, start_date, tutor, assessment_records
- **Methods**:
  - `initialize_assessment_records(assessment_schedule)`: Create zero-mark records
  - `record_assessment_mark(assessment_id, mark)`: Update assessment score
  - `calculate_final_grade()`: Compute weighted average of all marks
- **Validation**: Non-empty identifiers, mark range 0.0–100.0
- **No I/O**: Pure domain logic, no file operations or GUI dependencies

#### Course Class (`models/course.py`)

- **Attributes**: number, title, revision, date, professor, assessment_schedule, students
- **Class Constant**: `WEIGHT_TOLERANCE = 0.01` for floating-point comparisons
- **Methods**:
  - `add_student(student)`: Enroll student and initialize records
  - `validate_assessment_weights()`: Ensure weights total 100% ± tolerance
- **Validation**: Unique course numbers, unique student IDs, non-empty fields
- **Immutability**: Assessment schedule is immutable tuple collection

#### Repository Class (`models/course_repository.py`)

- **Responsibilities**: File I/O, serialization, type verification
- **Methods**:
  - `save_course(course)`: Write single course to `.pkl` file
  - `save_all_courses(courses)`: Write all courses; report errors
  - `load_all_courses()`: Load all `.pkl` files with error handling
- **Path Handling**: Automatic `data/` directory creation
- **Error Recovery**: Reports corrupted files without terminating

### Application Coordination Layer (controllers/)

#### CourseManagementController (`controllers/course_management_controller.py`)

- **State Management**:
  - `_courses`: Dictionary of all Course objects
  - `_selected_course`: Currently active course
  - `_selected_student`: Currently active student
- **Workflow Methods**:
  - `load_all_courses()`: Initialize from repository
  - `create_course(...)`: Validate and create new course
  - `add_student_to_course(...)`: Enroll student with initialization
  - `record_assessment_mark(...)`: Update mark and save
  - `select_course()`, `select_student()`: Update selection state
- **No GUI Widgets**: Pure business logic orchestration

### Presentation Layer (views/)

#### CourseManagementGUI (`views/course_management_gui.py`)

- **GUI Framework**: Tkinter
- **Widgets**:
  - Listboxes for course and student display
  - Entry fields for data input
  - Buttons for triggering actions
  - Labels for displaying information
- **Event Handling**: Button clicks trigger controller methods
- **No Domain Logic**: Display only; all logic delegated to controller

---
