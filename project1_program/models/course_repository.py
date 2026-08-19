"""
Module: course_repository.py
Purpose: Manages persistence of Course objects using pickle serialization to binary files.
Author: Rodolfo Cota Borbon
Student ID: 3774866
Date: 2026-08-19
Revision History:
  - 2026-08-19: Initial implementation
"""

import pickle
from pathlib import Path
from models.course import Course


class CourseRepository:
    """Manages persistence of Course objects to and from binary files.
    
    Handles pickle serialization, safe file path generation, directory creation,
    error reporting for corrupted files, and verification of deserialized objects.
    """
    
    def __init__(self, data_directory: Path) -> None:
        """Initialize the repository with a data directory.
        
        Parameters:
            data_directory (Path): Path to the directory where course files are stored.
                Will be created if it does not exist.
        """
        self._data_directory = Path(data_directory)
        self._file_extension = '.pkl'
        
        # Create data directory if it does not exist
        self._data_directory.mkdir(parents=True, exist_ok=True)
    
    @property
    def data_directory(self) -> Path:
        """Return the data directory path."""
        return self._data_directory
    
    @property
    def file_extension(self) -> str:
        """Return the file extension for course files."""
        return self._file_extension
    
    def generate_course_file_path(self, course_number: str) -> Path:
        """Generate a safe file path for a course.
        
        Uses the normalized (lowercased) course number to create a filename.
        For example, "COMP218" becomes "comp218.pkl".
        
        Parameters:
            course_number (str): The course number (e.g., "COMP218").
        
        Returns:
            Path: The full path to the course file.
        
        Raises:
            ValueError: If course_number is empty or contains unsafe characters.
        """
        if not course_number or not course_number.strip():
            raise ValueError("Course number cannot be empty.")
        
        normalized_number = course_number.strip().lower()
        
        # Validate that the normalized name contains only safe characters
        if not all(c.isalnum() or c in '-_' for c in normalized_number):
            raise ValueError(
                f"Course number contains unsafe characters: {course_number}"
            )
        
        filename = f"{normalized_number}{self._file_extension}"
        return self._data_directory / filename
    
    def save_course(self, course: Course) -> None:
        """Save a single Course object to its binary file.
        
        Parameters:
            course (Course): The course to save.
        
        Raises:
            ValueError: If course is not a Course instance or if file path generation fails.
            IOError: If the file cannot be written.
            pickle.PickleError: If serialization fails.
        """
        if not isinstance(course, Course):
            raise ValueError("Object to save must be a Course instance.")
        
        file_path = self.generate_course_file_path(course.course_number)
        
        try:
            with open(file_path, 'wb') as f:
                pickle.dump(course, f)
        except (IOError, OSError) as e:
            raise IOError(f"Failed to save course {course.course_number} to {file_path}: {e}") from e
        except pickle.PickleError as e:
            raise pickle.PickleError(
                f"Failed to serialize course {course.course_number}: {e}"
            ) from e
    
    def save_all_courses(self, courses: list[Course] | dict[str, Course]) -> None:
        """Save all courses to their respective binary files.
        
        Parameters:
            courses (list | dict): Collection of Course objects to save.
                Can be a list of courses or a dict with course numbers as keys.
        
        Side Effects:
            Creates or overwrites .pkl files in the data directory.
            Reports errors but does not suppress them; caller must handle.
        """
        if isinstance(courses, dict):
            courses = list(courses.values())
        
        errors = []
        for course in courses:
            try:
                self.save_course(course)
            except Exception as e:
                errors.append(f"Failed to save {course.course_number}: {e}")
        
        if errors:
            error_message = "\n".join(errors)
            raise IOError(f"One or more courses failed to save:\n{error_message}")
    
    def load_all_courses(self) -> list[Course]:
        """Load all valid Course objects from .pkl files in the data directory.
        
        Scans the data directory for files ending in .pkl, attempts to unpickle each one,
        verifies the deserialized object is a Course, and reports corrupted files
        without terminating the entire load operation.
        
        Returns:
            list[Course]: List of successfully loaded Course objects.
        
        Side Effects:
            Prints warnings to stdout for corrupted or invalid files.
        """
        courses = []
        corrupted_files = []
        
        # Find all .pkl files in the data directory
        pkl_files = list(self._data_directory.glob(f"*{self._file_extension}"))
        
        for file_path in pkl_files:
            try:
                with open(file_path, 'rb') as f:
                    obj = pickle.load(f)
                
                # Verify the deserialized object is actually a Course
                if not isinstance(obj, Course):
                    corrupted_files.append(
                        f"{file_path.name}: Object is not a Course instance."
                    )
                    continue
                
                courses.append(obj)
                
            except FileNotFoundError:
                corrupted_files.append(f"{file_path.name}: File not found.")
            except pickle.UnpicklingError as e:
                corrupted_files.append(f"{file_path.name}: Pickle error: {e}")
            except (EOFError, ValueError) as e:
                corrupted_files.append(f"{file_path.name}: Corrupted file: {e}")
            except Exception as e:
                corrupted_files.append(f"{file_path.name}: Unexpected error: {e}")
        
        # Report corrupted files without terminating the application
        if corrupted_files:
            print("\n[Warning] The following course files could not be loaded:")
            for message in corrupted_files:
                print(f"  - {message}")
            print()
        
        return courses
