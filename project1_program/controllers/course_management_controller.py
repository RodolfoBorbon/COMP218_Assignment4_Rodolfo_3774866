"""
Module: course_management_controller.py
Purpose: Coordinates application workflow, manages Model/View/Repository interactions.
Author: Rodolfo Cota Borbon
Student ID: 3774866
Date: 2026-08-19
Revision History:
  - 2026-08-19: Initial implementation
"""

from models.course import Course
from models.student import Student
from models.course_repository import CourseRepository


class CourseManagementController:
    """Coordinates the View, Model, and Repository layers.
    
    Manages application state, enforces workflow rules, coordinates creation/retrieval
    of courses and students, delegates domain operations to Model objects, and requests
    persistence operations from the Repository. Does not create Tkinter widgets.
    """
    
    def __init__(self, repository: CourseRepository) -> None:
        """Initialize the controller with a repository.
        
        Parameters:
            repository (CourseRepository): The persistence layer.
        
        Side Effects:
            Initializes empty course collection and selection state.
        """
        self._repository = repository
        self._courses = {}  # Dict: course_number (lower) -> Course object
        self._selected_course = None  # Currently selected Course
        self._selected_student = None  # Currently selected Student
    
    def load_all_courses(self) -> None:
        """Load all courses from the repository.
        
        Side Effects:
            Clears existing courses and populates from persistent storage.
            Resets selection state.
        """
        self._courses.clear()
        loaded_courses = self._repository.load_all_courses()
        for course in loaded_courses:
            normalized_key = course.course_number.lower()
            self._courses[normalized_key] = course
        
        self._selected_course = None
        self._selected_student = None
    
    def create_course(self, course_data: dict, 
                     assessment_schedule: list[tuple[int, str, float]]) -> Course:
        """Create and store a new course.
        
        Validates that the course number is not already in use, delegates validation
        and creation to the Course class, and requests the repository to save.
        
        Parameters:
            course_data (dict): Dictionary with keys:
                - course_number (str)
                - title (str)
                - revision_number (int)
                - initial_offering_date (date)
                - professor_name (str)
            assessment_schedule (list[tuple]): List of (assessment_id, name, weight) tuples.
        
        Returns:
            Course: The newly created Course object.
        
        Raises:
            ValueError: If course number is already in use or if data is invalid.
            IOError: If persistence fails.
        """
        course_number = course_data.get('course_number', '').strip().lower()
        
        # Check for duplicate course number
        if course_number in self._courses:
            raise ValueError(
                f"Course {course_data.get('course_number')} already exists in the system."
            )
        
        # Create the Course object (delegates validation to Course class)
        course = Course(
            course_number=course_data.get('course_number', ''),
            title=course_data.get('title', ''),
            revision_number=course_data.get('revision_number', 0),
            initial_offering_date=course_data.get('initial_offering_date'),
            professor_name=course_data.get('professor_name', ''),
            assessment_schedule=assessment_schedule
        )
        
        # Store the course
        self._courses[course_number] = course
        
        # Persist to disk
        self._repository.save_course(course)
        
        return course
    
    def get_courses(self) -> list[Course]:
        """Return a list of all courses.
        
        Returns:
            list[Course]: All courses currently in the system.
        """
        return list(self._courses.values())
    
    def get_course_by_number(self, course_number: str) -> Course | None:
        """Retrieve a course by its number.
        
        Parameters:
            course_number (str): The course number (e.g., "COMP218").
        
        Returns:
            Course | None: The course if found, None otherwise.
        """
        normalized_key = course_number.strip().lower()
        return self._courses.get(normalized_key)
    
    def select_course(self, course_number: str) -> Course:
        """Select a course as the current context.
        
        Parameters:
            course_number (str): The course number to select.
        
        Returns:
            Course: The selected course.
        
        Raises:
            ValueError: If the course is not found.
        
        Side Effects:
            Updates selected course and resets selected student.
        """
        course = self.get_course_by_number(course_number)
        if course is None:
            raise ValueError(f"Course {course_number} not found.")
        
        self._selected_course = course
        self._selected_student = None  # Reset student selection when course changes
        return course
    
    def add_student_to_course(self, course_number: str, student_data: dict) -> Student:
        """Create and enroll a new student in a course.
        
        Parameters:
            course_number (str): The course number.
            student_data (dict): Dictionary with keys:
                - name (str)
                - student_id (str)
                - course_start_date (date)
                - tutor_name (str)
        
        Returns:
            Student: The newly enrolled Student object.
        
        Raises:
            ValueError: If course not found, student ID is duplicate, or data is invalid.
            IOError: If persistence fails.
        
        Side Effects:
            Adds student to course and saves modified course to disk.
        """
        course = self.get_course_by_number(course_number)
        if course is None:
            raise ValueError(f"Course {course_number} not found.")
        
        # Create the Student object (delegates validation to Student class)
        student = Student(
            name=student_data.get('name', ''),
            student_id=student_data.get('student_id', ''),
            course_start_date=student_data.get('course_start_date'),
            tutor_name=student_data.get('tutor_name', '')
        )
        
        # Add student to course (Course will initialize assessment records and check for duplicates)
        course.add_student(student)
        
        # Persist the modified course
        self._repository.save_course(course)
        
        return student
    
    def get_students_for_course(self, course_number: str) -> list[Student]:
        """Get all students enrolled in a course.
        
        Parameters:
            course_number (str): The course number.
        
        Returns:
            list[Student]: List of enrolled students.
        
        Raises:
            ValueError: If course not found.
        """
        course = self.get_course_by_number(course_number)
        if course is None:
            raise ValueError(f"Course {course_number} not found.")
        
        return course.get_students()
    
    def select_student(self, student_id: str) -> Student:
        """Select a student from the currently selected course.
        
        Parameters:
            student_id (str): The student's ID.
        
        Returns:
            Student: The selected student.
        
        Raises:
            ValueError: If no course is selected or student is not found in the course.
        
        Side Effects:
            Updates selected student.
        """
        if self._selected_course is None:
            raise ValueError("No course is currently selected.")
        
        student = self._selected_course.get_student_by_id(student_id)
        if student is None:
            raise ValueError(f"Student {student_id} not found in {self._selected_course.course_number}.")
        
        self._selected_student = student
        return student
    
    def record_assessment_mark(self, assessment_id: int, mark: float) -> float:
        """Record an assessment mark for the selected student in the selected course.
        
        Delegates the mark recording to the Student object, calculates the updated
        final grade, and persists the modified course.
        
        Parameters:
            assessment_id (int): The assessment ID.
            mark (float): The mark to record (0.0 to 100.0).
        
        Returns:
            float: The updated final grade for the student.
        
        Raises:
            ValueError: If no course/student selected, assessment not found, or mark invalid.
            IOError: If persistence fails.
        
        Side Effects:
            Updates student's assessment record and saves modified course.
        """
        if self._selected_course is None:
            raise ValueError("No course is currently selected.")
        if self._selected_student is None:
            raise ValueError("No student is currently selected.")
        
        # Delegate mark recording to Student (validation happens here)
        self._selected_student.record_assessment_mark(assessment_id, mark)
        
        # Calculate updated final grade
        final_grade = self._selected_student.calculate_final_grade()
        
        # Persist the modified course
        self._repository.save_course(self._selected_course)
        
        return final_grade
    
    def get_student_assessment_summary(self) -> list[tuple[int, str, float, float]]:
        """Get assessment records and names for the selected student.
        
        Matches each student record with the corresponding course assessment item
        to provide complete assessment information for display.
        
        Returns:
            list[tuple]: List of (assessment_id, assessment_name, weight, mark) tuples.
                Each tuple is (int, str, float, float).
        
        Raises:
            ValueError: If no student is selected.
        """
        if self._selected_student is None:
            raise ValueError("No student is currently selected.")
        if self._selected_course is None:
            raise ValueError("No course is currently selected.")
        
        summary = []
        student_records = self._selected_student.get_assessment_records()
        
        for assessment_id, weight, mark in student_records:
            # Look up the assessment name from the course schedule
            assessment_item = self._selected_course.get_assessment_item_by_id(assessment_id)
            if assessment_item:
                _, assessment_name, _ = assessment_item
                summary.append((assessment_id, assessment_name, weight, mark))
        
        return summary
    
    def get_selected_course(self) -> Course | None:
        """Return the currently selected course.
        
        Returns:
            Course | None: The selected course, or None if no course is selected.
        """
        return self._selected_course
    
    def get_selected_student(self) -> Student | None:
        """Return the currently selected student.
        
        Returns:
            Student | None: The selected student, or None if no student is selected.
        """
        return self._selected_student
    
    def save_all_courses(self) -> None:
        """Save all courses to persistent storage.
        
        Raises:
            IOError: If one or more courses fail to save.
        
        Side Effects:
            Writes all courses to disk; does not suppress errors.
        """
        self._repository.save_all_courses(self._courses)
    
    def shutdown(self) -> None:
        """Perform application shutdown: save all courses and report any errors.
        
        Raises:
            IOError: If save fails (caller should handle and decide whether to exit).
        
        Side Effects:
            Persists all courses to disk.
        """
        self.save_all_courses()
