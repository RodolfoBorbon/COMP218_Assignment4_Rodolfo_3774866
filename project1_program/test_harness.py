"""
Module: test_harness.py
Purpose: Comprehensive test harness for model, repository, and controller layers.
Author: Rodolfo Cota Borbon
Student ID: 3774866
Date: 2026-08-19
Revision History:
  - 2026-08-19: Initial implementation
"""

import sys
from pathlib import Path
from datetime import date, datetime
import pickle

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from models.student import Student
from models.course import Course
from models.course_repository import CourseRepository
from controllers.course_management_controller import CourseManagementController


def print_test_header(test_name: str) -> None:
    """Print a formatted test header."""
    print(f"\n{'='*60}")
    print(f"TEST: {test_name}")
    print(f"{'='*60}")


def print_result(passed: bool, message: str) -> None:
    """Print a test result."""
    status = "✓ PASS" if passed else "✗ FAIL"
    print(f"{status}: {message}")


class TestResults:
    """Tracks test results."""
    def __init__(self):
        self.passed = 0
        self.failed = 0
    
    def record(self, passed: bool):
        if passed:
            self.passed += 1
        else:
            self.failed += 1
    
    def summary(self):
        total = self.passed + self.failed
        print(f"\n{'='*60}")
        print(f"TEST SUMMARY: {self.passed}/{total} passed")
        print(f"{'='*60}\n")
        return self.failed == 0


# ============================================================
# STUDENT CLASS TESTS
# ============================================================
def test_student_creation():
    """Test valid student creation."""
    print_test_header("Student Creation - Valid")
    results = TestResults()
    
    try:
        student = Student("Alice Smith", "S001", date(2024, 9, 1), "Dr. Johnson")
        passed = (student.name == "Alice Smith" and 
                 student.student_id == "S001" and
                 student.tutor_name == "Dr. Johnson")
        print_result(passed, "Student created with valid data")
        results.record(passed)
    except Exception as e:
        print_result(False, f"Unexpected error: {e}")
        results.record(False)
    
    return results


def test_student_invalid_creation():
    """Test invalid student creation."""
    print_test_header("Student Creation - Invalid")
    results = TestResults()
    
    test_cases = [
        ("", "S001", date(2024, 9, 1), "Dr. Johnson", "Empty name"),
        ("Alice", "", date(2024, 9, 1), "Dr. Johnson", "Empty student ID"),
        ("Alice", "S001", date(2024, 9, 1), "", "Empty tutor name"),
    ]
    
    for name, student_id, start_date, tutor, case_name in test_cases:
        try:
            Student(name, student_id, start_date, tutor)
            print_result(False, f"{case_name}: Should have raised ValueError")
            results.record(False)
        except ValueError:
            print_result(True, f"{case_name}: ValueError raised as expected")
            results.record(True)
    
    return results


def test_student_assessment_records():
    """Test assessment record initialization and marking."""
    print_test_header("Student Assessment Records")
    results = TestResults()
    
    student = Student("Bob", "S002", date(2024, 9, 1), "Dr. Jones")
    assessment_schedule = [(1, "Assignment 1", 20.0), (2, "Final Exam", 80.0)]
    
    # Initialize records
    student.initialize_assessment_records(assessment_schedule)
    records = student.get_assessment_records()
    passed = len(records) == 2 and records[0][2] == 0.0 and records[1][2] == 0.0
    print_result(passed, "Assessment records initialized to 0.0")
    results.record(passed)
    
    # Record a mark
    try:
        student.record_assessment_mark(1, 85.0)
        records = student.get_assessment_records()
        passed = records[0][2] == 85.0
        print_result(passed, "Mark recorded successfully")
        results.record(passed)
    except Exception as e:
        print_result(False, f"Failed to record mark: {e}")
        results.record(False)
    
    return results


def test_student_grade_calculation():
    """Test final grade calculation."""
    print_test_header("Student Grade Calculation")
    results = TestResults()
    
    student = Student("Carol", "S003", date(2024, 9, 1), "Dr. Lee")
    assessment_schedule = [(1, "Assignment 1", 20.0), (2, "Exam", 80.0)]
    student.initialize_assessment_records(assessment_schedule)
    
    # Record marks: 80 on 20% assignment, 90 on 80% exam
    # Expected: (80 * 20 / 100) + (90 * 80 / 100) = 16 + 72 = 88
    student.record_assessment_mark(1, 80.0)
    student.record_assessment_mark(2, 90.0)
    
    final_grade = student.calculate_final_grade()
    passed = abs(final_grade - 88.0) < 0.01
    print_result(passed, f"Final grade calculated correctly: {final_grade:.2f}% (expected 88.00%)")
    results.record(passed)
    
    return results


def test_student_invalid_mark():
    """Test invalid mark rejection."""
    print_test_header("Student - Invalid Mark")
    results = TestResults()
    
    student = Student("David", "S004", date(2024, 9, 1), "Dr. Brown")
    assessment_schedule = [(1, "Assignment", 100.0)]
    student.initialize_assessment_records(assessment_schedule)
    
    test_cases = [(-1.0, "Negative mark"), (101.0, "Mark over 100"), (200.0, "Large mark")]
    
    for mark, case_name in test_cases:
        try:
            student.record_assessment_mark(1, mark)
            print_result(False, f"{case_name}: Should have raised ValueError")
            results.record(False)
        except ValueError:
            print_result(True, f"{case_name}: ValueError raised as expected")
            results.record(True)
    
    return results


# ============================================================
# COURSE CLASS TESTS
# ============================================================
def test_course_creation():
    """Test valid course creation."""
    print_test_header("Course Creation - Valid")
    results = TestResults()
    
    assessment_schedule = [(1, "Assignment", 30.0), (2, "Exam", 70.0)]
    try:
        course = Course("COMP218", "Intro to Programming", 1, date(2024, 1, 15),
                       "Dr. Smith", assessment_schedule)
        passed = (course.course_number == "COMP218" and 
                 course.title == "Intro to Programming" and
                 len(course.assessment_schedule) == 2)
        print_result(passed, "Course created with valid data")
        results.record(passed)
    except Exception as e:
        print_result(False, f"Unexpected error: {e}")
        results.record(False)
    
    return results


def test_course_invalid_weights():
    """Test course rejection for invalid assessment weights."""
    print_test_header("Course - Invalid Weights")
    results = TestResults()
    
    test_cases = [
        ([(1, "A1", 50.0), (2, "A2", 40.0)], "Weight sum 90% (less than 100%)"),
        ([(1, "A1", 60.0), (2, "A2", 50.0)], "Weight sum 110% (more than 100%)"),
        ([(1, "A1", -10.0), (2, "A2", 110.0)], "Negative weight"),
    ]
    
    for schedule, case_name in test_cases:
        try:
            Course("COMP100", "Test", 1, date(2024, 1, 1), "Prof", schedule)
            print_result(False, f"{case_name}: Should have raised ValueError")
            results.record(False)
        except ValueError:
            print_result(True, f"{case_name}: ValueError raised as expected")
            results.record(True)
    
    return results


def test_course_student_enrollment():
    """Test student enrollment in a course."""
    print_test_header("Course - Student Enrollment")
    results = TestResults()
    
    assessment_schedule = [(1, "Assignment", 100.0)]
    course = Course("COMP200", "Advanced Programming", 1, date(2024, 1, 15),
                   "Dr. Brown", assessment_schedule)
    
    student = Student("Eve", "S005", date(2024, 9, 1), "Dr. White")
    
    try:
        course.add_student(student)
        students = course.get_students()
        passed = len(students) == 1 and students[0].student_id == "S005"
        print_result(passed, "Student enrolled successfully")
        results.record(passed)
        
        # Check that student has assessment records
        student_records = student.get_assessment_records()
        passed = len(student_records) == 1
        print_result(passed, "Assessment records initialized")
        results.record(passed)
    except Exception as e:
        print_result(False, f"Failed to enroll student: {e}")
        results.record(False)
    
    return results


def test_course_duplicate_student():
    """Test that duplicate student IDs are rejected."""
    print_test_header("Course - Duplicate Student ID")
    results = TestResults()
    
    assessment_schedule = [(1, "Assignment", 100.0)]
    course = Course("COMP300", "Data Structures", 1, date(2024, 1, 15),
                   "Dr. Green", assessment_schedule)
    
    student1 = Student("Frank", "S006", date(2024, 9, 1), "Dr. Red")
    student2 = Student("George", "S006", date(2024, 9, 1), "Dr. Blue")
    
    try:
        course.add_student(student1)
        course.add_student(student2)
        print_result(False, "Should have rejected duplicate student ID")
        results.record(False)
    except ValueError:
        print_result(True, "Duplicate student ID rejected as expected")
        results.record(True)
    
    return results


# ============================================================
# REPOSITORY TESTS
# ============================================================
def test_repository_save_and_load():
    """Test course persistence."""
    print_test_header("Repository - Save and Load")
    results = TestResults()
    
    # Create temporary data directory
    import tempfile
    temp_dir = Path(tempfile.gettempdir()) / "test_courses"
    temp_dir.mkdir(exist_ok=True)
    
    try:
        repository = CourseRepository(temp_dir)
        
        # Create and save a course
        assessment_schedule = [(1, "Quiz", 40.0), (2, "Project", 60.0)]
        course = Course("COMP400", "Web Dev", 1, date(2024, 1, 15),
                       "Dr. Orange", assessment_schedule)
        
        # Add a student and record a mark
        student = Student("Henry", "S007", date(2024, 9, 1), "Dr. Purple")
        course.add_student(student)
        student.record_assessment_mark(1, 95.0)
        
        repository.save_course(course)
        print_result(True, "Course saved successfully")
        results.record(True)
        
        # Load courses
        loaded_courses = repository.load_all_courses()
        passed = len(loaded_courses) == 1 and loaded_courses[0].course_number == "COMP400"
        print_result(passed, "Course loaded successfully")
        results.record(passed)
        
        # Verify data integrity
        loaded_course = loaded_courses[0]
        loaded_student = loaded_course.get_student_by_id("S007")
        passed = loaded_student is not None and loaded_student.name == "Henry"
        print_result(passed, "Student data preserved after save/load")
        results.record(passed)
        
        # Verify assessment marks were preserved
        records = loaded_student.get_assessment_records()
        passed = len(records) == 2 and records[0][2] == 95.0
        print_result(passed, "Assessment marks preserved after save/load")
        results.record(passed)
        
    except Exception as e:
        print_result(False, f"Persistence test failed: {e}")
        results.record(False)
    finally:
        # Cleanup
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    return results


# ============================================================
# CONTROLLER TESTS
# ============================================================
def test_controller_workflow():
    """Test complete controller workflow."""
    print_test_header("Controller - Complete Workflow")
    results = TestResults()
    
    import tempfile
    temp_dir = Path(tempfile.gettempdir()) / "test_controller"
    temp_dir.mkdir(exist_ok=True)
    
    try:
        repository = CourseRepository(temp_dir)
        controller = CourseManagementController(repository)
        
        # Load courses (should be empty initially)
        controller.load_all_courses()
        print_result(True, "Controller loaded empty course list")
        results.record(True)
        
        # Create a course
        course_data = {
            'course_number': 'COMP500',
            'title': 'Database Design',
            'revision_number': 1,
            'initial_offering_date': date(2024, 1, 15),
            'professor_name': 'Dr. Yellow'
        }
        assessment_schedule = [(1, "Assignment", 50.0), (2, "Exam", 50.0)]
        
        course = controller.create_course(course_data, assessment_schedule)
        print_result(course is not None, "Course created via controller")
        results.record(course is not None)
        
        # Select the course
        selected = controller.select_course('COMP500')
        passed = selected is not None and selected.course_number == 'COMP500'
        print_result(passed, "Course selected via controller")
        results.record(passed)
        
        # Add a student
        student_data = {
            'name': 'Iris',
            'student_id': 'S008',
            'course_start_date': date(2024, 9, 1),
            'tutor_name': 'Dr. Cyan'
        }
        student = controller.add_student_to_course('COMP500', student_data)
        passed = student is not None and student.student_id == 'S008'
        print_result(passed, "Student added via controller")
        results.record(passed)
        
        # Select the student
        selected_student = controller.select_student('S008')
        passed = selected_student is not None and selected_student.student_id == 'S008'
        print_result(passed, "Student selected via controller")
        results.record(passed)
        
        # Record an assessment mark
        final_grade = controller.record_assessment_mark(1, 88.0)
        passed = isinstance(final_grade, float)
        print_result(passed, f"Assessment mark recorded, final grade: {final_grade:.2f}%")
        results.record(passed)
        
        # Get assessment summary
        summary = controller.get_student_assessment_summary()
        passed = len(summary) == 2 and summary[0][3] == 88.0
        print_result(passed, "Assessment summary retrieved")
        results.record(passed)
        
    except Exception as e:
        print_result(False, f"Controller workflow test failed: {e}")
        results.record(False)
    finally:
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    return results


# ============================================================
# EDGE CASES
# ============================================================
def test_edge_cases():
    """Test edge cases and boundary conditions."""
    print_test_header("Edge Cases - Boundary Conditions")
    results = TestResults()
    
    # Test zero marks
    student = Student("Jack", "S009", date(2024, 9, 1), "Dr. Magenta")
    assessment_schedule = [(1, "A1", 50.0), (2, "A2", 50.0)]
    student.initialize_assessment_records(assessment_schedule)
    
    final_grade = student.calculate_final_grade()
    passed = final_grade == 0.0
    print_result(passed, "Zero marks result in 0.0 final grade")
    results.record(passed)
    
    # Test perfect marks
    student.record_assessment_mark(1, 100.0)
    student.record_assessment_mark(2, 100.0)
    final_grade = student.calculate_final_grade()
    passed = final_grade == 100.0
    print_result(passed, "Perfect marks result in 100.0 final grade")
    results.record(passed)
    
    # Test weight tolerance
    course_data_valid = [(1, "A1", 33.333), (2, "A2", 33.333), (3, "A3", 33.334)]
    try:
        course = Course("COMP600", "Test", 1, date(2024, 1, 1), "Prof", course_data_valid)
        passed = True
        print_result(passed, "Weight tolerance allows 99.999% ≈ 100%")
        results.record(passed)
    except ValueError:
        print_result(False, "Weight tolerance should allow floating-point rounding")
        results.record(False)
    
    return results


# ============================================================
# MAIN TEST RUNNER
# ============================================================
def run_all_tests():
    """Run all tests and provide summary."""
    print("\n" + "="*60)
    print("COURSE MANAGEMENT SYSTEM - TEST HARNESS")
    print("="*60)
    
    all_results = TestResults()
    
    test_suites = [
        ("Student Creation", test_student_creation()),
        ("Student Invalid Creation", test_student_invalid_creation()),
        ("Student Assessment Records", test_student_assessment_records()),
        ("Student Grade Calculation", test_student_grade_calculation()),
        ("Student Invalid Mark", test_student_invalid_mark()),
        ("Course Creation", test_course_creation()),
        ("Course Invalid Weights", test_course_invalid_weights()),
        ("Course Student Enrollment", test_course_student_enrollment()),
        ("Course Duplicate Student", test_course_duplicate_student()),
        ("Repository Save/Load", test_repository_save_and_load()),
        ("Controller Workflow", test_controller_workflow()),
        ("Edge Cases", test_edge_cases()),
    ]
    
    for suite_name, suite_results in test_suites:
        all_results.passed += suite_results.passed
        all_results.failed += suite_results.failed
    
    # Final summary
    print("\n" + "="*60)
    print(f"FINAL RESULTS: {all_results.passed} passed, {all_results.failed} failed")
    print("="*60 + "\n")
    
    return all_results.failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
