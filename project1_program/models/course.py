"""
Module: course.py
Purpose: Models a course with assessment schedule, enrolled students, and enrollment management.
Author: Rodolfo Cota Borbon
Student ID: 3774866
Date: 2026-08-19
Revision History:
  - 2026-08-19: Initial implementation
"""

from datetime import date
from models.student import Student


class Course:
    """Models a course with enrollment, assessment schedule, and grade management.
    
    Maintains course information, assessment items, and enrolled students.
    Enforces that assessment weights total 100% (within floating-point tolerance)
    and that student IDs are unique within the course.
    """
    
    WEIGHT_TOLERANCE = 0.01  # Tolerance for floating-point comparison of weights
    
    def __init__(self, course_number: str, title: str, 
                 revision_number: int, initial_offering_date: date,
                 professor_name: str, 
                 assessment_schedule: list[tuple[int, str, float]]) -> None:
        """Initialize a new Course.
        
        Parameters:
            course_number (str): Unique course number (e.g., "COMP218"). Must not be empty.
            title (str): Course title. Must not be empty.
            revision_number (int): Revision number of the course.
            initial_offering_date (date): Date the course was first offered.
            professor_name (str): Name of the course professor. Must not be empty.
            assessment_schedule (list[tuple]): List of (assessment_id, name, weight) tuples.
                Each assessment_id is int, name is str, weight is float (0-100).
        
        Raises:
            ValueError: If required fields are empty, assessment schedule is invalid,
                weights do not sum to 100% (within tolerance), or assessment IDs are not unique.
        """
        if not course_number or not course_number.strip():
            raise ValueError("Course number cannot be empty.")
        if not title or not title.strip():
            raise ValueError("Course title cannot be empty.")
        if not professor_name or not professor_name.strip():
            raise ValueError("Professor name cannot be empty.")
        if not assessment_schedule:
            raise ValueError("Assessment schedule cannot be empty.")
        
        self._course_number = course_number.strip()
        self._title = title.strip()
        self._revision_number = int(revision_number)
        self._initial_offering_date = initial_offering_date
        self._professor_name = professor_name.strip()
        self._assessment_schedule = []
        self._students = []
        
        # Validate and store assessment schedule
        self._set_assessment_schedule(assessment_schedule)
    
    def _set_assessment_schedule(self, assessment_schedule: list[tuple]) -> None:
        """Validate and set the assessment schedule.
        
        Ensures all assessment items are valid, have unique IDs, and weights sum to 100%.
        
        Parameters:
            assessment_schedule (list[tuple]): List of (assessment_id, name, weight) tuples.
        
        Raises:
            ValueError: If validation fails.
        """
        validated_schedule = []
        assessment_ids = set()
        total_weight = 0.0
        
        for item in assessment_schedule:
            try:
                assessment_id, assessment_name, weight = item
                assessment_id = int(assessment_id)
                weight = float(weight)
                
                # Validate assessment name
                if not assessment_name or not assessment_name.strip():
                    raise ValueError("Assessment name cannot be empty.")
                
                # Validate weight
                if weight < 0.0 or weight > 100.0:
                    raise ValueError(f"Weight must be between 0 and 100, got {weight}.")
                
                # Check for duplicate assessment ID
                if assessment_id in assessment_ids:
                    raise ValueError(f"Duplicate assessment ID: {assessment_id}.")
                
                assessment_ids.add(assessment_id)
                total_weight += weight
                validated_schedule.append((assessment_id, assessment_name.strip(), weight))
                
            except (ValueError, TypeError) as e:
                raise ValueError(f"Invalid assessment item: {item}") from e
        
        # Validate total weight
        if not self._validate_weight_total(total_weight):
            raise ValueError(
                f"Total assessment weight is {total_weight}, must equal 100% (±{self.WEIGHT_TOLERANCE})."
            )
        
        self._assessment_schedule = validated_schedule
    
    def _validate_weight_total(self, total_weight: float) -> bool:
        """Check if total weight equals 100% within tolerance.
        
        Parameters:
            total_weight (float): Sum of all assessment weights.
        
        Returns:
            bool: True if abs(total_weight - 100.0) <= WEIGHT_TOLERANCE.
        """
        return abs(total_weight - 100.0) <= self.WEIGHT_TOLERANCE
    
    @property
    def course_number(self) -> str:
        """Return the course number."""
        return self._course_number
    
    @property
    def title(self) -> str:
        """Return the course title."""
        return self._title
    
    @property
    def revision_number(self) -> int:
        """Return the course revision number."""
        return self._revision_number
    
    @property
    def initial_offering_date(self) -> date:
        """Return the initial offering date."""
        return self._initial_offering_date
    
    @property
    def professor_name(self) -> str:
        """Return the professor's name."""
        return self._professor_name
    
    @property
    def assessment_schedule(self) -> list[tuple[int, str, float]]:
        """Return a copy of the assessment schedule.
        
        Returns:
            list[tuple]: List of (assessment_id, name, weight) tuples.
        """
        return list(self._assessment_schedule)
    
    def add_student(self, student: Student) -> None:
        """Add a student to the course.
        
        Initializes the student's assessment records based on the course's
        assessment schedule.
        
        Parameters:
            student (Student): The student to enroll.
        
        Raises:
            ValueError: If a student with this ID is already enrolled in the course.
        
        Side Effects:
            Adds student to the course and initializes their assessment records.
        """
        # Check for duplicate student ID
        for existing_student in self._students:
            if existing_student.student_id == student.student_id:
                raise ValueError(
                    f"Student ID {student.student_id} is already enrolled in this course."
                )
        
        # Initialize student's assessment records from course schedule
        student.initialize_assessment_records(self._assessment_schedule)
        self._students.append(student)
    
    def get_student_by_id(self, student_id: str) -> Student | None:
        """Retrieve a student by ID.
        
        Parameters:
            student_id (str): The student's ID.
        
        Returns:
            Student | None: The student if found, None otherwise.
        """
        for student in self._students:
            if student.student_id == student_id:
                return student
        return None
    
    def validate_assessment_weights(self) -> bool:
        """Validate that assessment weights total 100%.
        
        Returns:
            bool: True if weights are valid, False otherwise.
        """
        total_weight = sum(weight for _, _, weight in self._assessment_schedule)
        return self._validate_weight_total(total_weight)
    
    def get_students(self) -> list[Student]:
        """Return a copy of the enrolled student list.
        
        Returns:
            list[Student]: List of enrolled students.
        """
        return list(self._students)
    
    def get_assessment_item_by_id(self, assessment_id: int) -> tuple[int, str, float] | None:
        """Retrieve an assessment item by ID.
        
        Parameters:
            assessment_id (int): The assessment ID to look up.
        
        Returns:
            tuple | None: The assessment tuple (id, name, weight) if found, None otherwise.
        """
        for item in self._assessment_schedule:
            if item[0] == assessment_id:
                return item
        return None
