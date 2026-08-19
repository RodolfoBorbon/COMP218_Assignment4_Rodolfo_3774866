"""
Module: main.py
Purpose: Application entry point and composition root for the Course Management System.
Author: Rodolfo Cota Borbon
Student ID: 3774866
Date: 2026-08-19
Revision History:
  - 2026-08-19: Initial implementation
"""

import tkinter as tk
from pathlib import Path
from models.course_repository import CourseRepository
from controllers.course_management_controller import CourseManagementController
from views.course_management_gui import CourseManagementGUI


def main() -> None:
    """Entry point: creates and wires all application components.
    
    Responsibilities:
    1. Create the repository with data directory
    2. Create the controller with the repository
    3. Load all courses from persistent storage
    4. Create the GUI root window
    5. Create the GUI with the controller
    6. Start the Tkinter event loop
    
    Does NOT contain application logic, model operations, or GUI-specific code.
    """
    # Determine data directory relative to this module
    data_directory = Path(__file__).parent / "data"
    
    # Create the repository (creates data directory if needed)
    repository = CourseRepository(data_directory)
    
    # Create the controller with the repository
    controller = CourseManagementController(repository)
    
    # Load all courses from disk
    controller.load_all_courses()
    
    # Create the Tkinter root window
    root = tk.Tk()
    
    # Create the GUI with the controller
    gui = CourseManagementGUI(root, controller)
    
    # Start the event loop
    gui.run()


if __name__ == "__main__":
    main()
