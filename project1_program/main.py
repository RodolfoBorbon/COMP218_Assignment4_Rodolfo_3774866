"""
Module: main.py
Purpose: Application entry point and composition root for the Course Management System.
Author: Rodolfo Cota Borbon
Student ID: 3774866
Date: 2026-08-19
"""

import tkinter as tk
from pathlib import Path
from models.course_repository import CourseRepository
from controllers.course_management_controller import CourseManagementController
from views.course_management_gui import CourseManagementGUI


def main() -> None:
    """Entry point: creates and wires all application components."""
    data_directory = Path(__file__).parent / "data"
    
    repository = CourseRepository(data_directory)
    controller = CourseManagementController(repository)
    controller.load_all_courses()
    
    root = tk.Tk()
    gui = CourseManagementGUI(root, controller)
    gui.run()


if __name__ == "__main__":
    main()
