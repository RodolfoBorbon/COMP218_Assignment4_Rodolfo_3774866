"""
Module: student.py
Purpose: Models a student enrolled in a course with assessment records and final grade calculation.
Author: Rodolfo Cota Borbon
Student ID: 3774866
Date: 2026-08-19
Revision History:
  - 2026-08-19: Initial implementation
"""

from datetime import date


class Student:
    """Models a student enrolled in a course.
    
    Maintains the student's identifying information, tutor assignment, course start date,
    and a list of assessment records. Provides methods to initialize assessment records,
    record marks, and calculate the weighted final grade.
    
    Assessment records are stored as immutable tuples of (assessment_id, weight, mark).
    When a mark is recorded, the existing tuple is replaced with a new one containing
    the updated mark.
    """
    
    def __init__(self, name: str, student_id: str, 
                 course_start_date: date, tutor_name: str) -> None:
        """Initialize a new Student.
        
        Parameters:
            name (str): Student's full name. Must not be empty.
            student_id (str): Unique student identifier. Must not be empty.
            course_start_date (date): Date the student starts the course.
            tutor_name (str): Name of the assigned tutor. Must not be empty.
        
        Raises:
            ValueError: If name, student_id, or tutor_name is empty.
        """
        if not name or not name.strip():
            raise ValueError("Student name cannot be empty.")
        if not student_id or not student_id.strip():
            raise ValueError("Student ID cannot be empty.")
        if not tutor_name or not tutor_name.strip():
            raise ValueError("Tutor name cannot be empty.")
        
        self._name = name.strip()
        self._student_id = student_id.strip()
        self._course_start_date = course_start_date
        self._tutor_name = tutor_name.strip()
        self._assessment_records = []  # List of tuples: (assessment_id, weight, mark)
    
    @property
    def name(self) -> str:
        """Return the student's name."""
        return self._name
    
    @property
    def student_id(self) -> str:
        """Return the student's unique identifier."""
        return self._student_id
    
    @property
    def course_start_date(self) -> date:
        """Return the date the student started the course."""
        return self._course_start_date
    
    @property
    def tutor_name(self) -> str:
        """Return the name of the assigned tutor."""
        return self._tutor_name
    
    def initialize_assessment_records(self, 
                                     assessment_schedule: list[tuple[int, str, float]]) -> None:
        """Initialize assessment records from the course's assessment schedule.
        
        Creates one assessment record for each item in the schedule, with the
        assessment ID and weight copied from the schedule and the mark set to 0.0.
        
        Parameters:
            assessment_schedule (list[tuple]): List of tuples (assessment_id, name, weight).
                Each tuple is (int, str, float).
        
        Side Effects:
            Clears any existing assessment records and populates with new records
            initialized to mark 0.0.
        
        Raises:
            ValueError: If assessment_schedule is empty or contains invalid tuples.
        """
        if not assessment_schedule:
            raise ValueError("Assessment schedule cannot be empty.")
        
        self._assessment_records = []
        for assessment_item in assessment_schedule:
            try:
                assessment_id, assessment_name, weight = assessment_item
                # Create record as (assessment_id, weight, mark=0.0)
                # Note: assessment_name is not stored in the record; it belongs to the Course
                record = (int(assessment_id), float(weight), 0.0)
                self._assessment_records.append(record)
            except (ValueError, TypeError) as e:
                raise ValueError(f"Invalid assessment schedule item: {assessment_item}") from e
    
    def record_assessment_mark(self, assessment_id: int, mark: float) -> None:
        """Record or update a mark for a specific assessment.
        
        Locates the assessment record with the given ID and replaces it with a new
        record containing the updated mark. Because tuples are immutable in Python,
        the existing tuple is replaced rather than modified in place.
        
        Parameters:
            assessment_id (int): The ID of the assessment to update.
            mark (float): The mark to record, from 0.0 to 100.0 inclusive.
        
        Raises:
            ValueError: If the assessment is not found, or if the mark is outside 0.0-100.0.
        
        Side Effects:
            Modifies the assessment_records list by replacing one tuple.
        """
        if not (0.0 <= mark <= 100.0):
            raise ValueError(f"Mark must be between 0.0 and 100.0, got {mark}.")
        
        # Find the assessment record with this ID
        found = False
        for i, record in enumerate(self._assessment_records):
            if record[0] == assessment_id:
                # Replace tuple: (assessment_id, weight, mark)
                new_record = (record[0], record[1], float(mark))
                self._assessment_records[i] = new_record
                found = True
                break
        
        if not found:
            raise ValueError(f"Assessment {assessment_id} not found in student's records.")
    
    def get_assessment_records(self) -> list[tuple[int, float, float]]:
        """Return a copy of the student's assessment records.
        
        Returns:
            list[tuple]: List of tuples (assessment_id, weight, mark).
            Each tuple is (int, float, float).
        """
        return list(self._assessment_records)
    
    def calculate_final_grade(self) -> float:
        """Calculate the weighted final grade based on all assessment records.
        
        Uses the formula: final_grade = Σ(mark × weight / 100)
        
        Returns:
            float: The calculated final grade as a percentage (0.0 to 100.0).
        
        Notes:
            If no assessment records exist, returns 0.0.
            This is the single authoritative implementation of grade calculation.
        """
        if not self._assessment_records:
            return 0.0
        
        total = 0.0
        for assessment_id, weight, mark in self._assessment_records:
            total += (mark * weight / 100.0)
        
        return total
