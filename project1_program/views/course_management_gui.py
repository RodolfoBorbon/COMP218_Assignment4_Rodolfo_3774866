"""
Module: course_management_gui.py
Purpose: Graphical user interface for the course management system using tkinter.
Author: Rodolfo Cota Borbon
Student ID: 3774866
Date: 2026-08-19
Revision History:
  - 2026-08-19: Initial implementation
"""

import tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import datetime
from controllers.course_management_controller import CourseManagementController


class CourseManagementGUI:
    """Graphical interface for the Course Management System.
    
    Manages Tkinter widgets, captures user input, displays results and errors,
    and delegates application logic to the controller. Refreshes displays after
    successful operations and handles safe application shutdown.
    """
    
    def __init__(self, root: tk.Tk, controller: CourseManagementController) -> None:
        """Initialize the GUI with a root window and controller.
        
        Parameters:
            root (tk.Tk): The root Tkinter window.
            controller (CourseManagementController): The application controller.
        
        Side Effects:
            Creates all GUI widgets and registers event handlers.
        """
        self._root = root
        self._controller = controller
        
        self._root.title("Course Management System")
        self._root.geometry("800x600")
        self._root.protocol("WM_DELETE_WINDOW", self.handle_shutdown)
        
        # Build the GUI layout
        self._create_widgets()
        self._refresh_course_list()
    
    def _create_widgets(self) -> None:
        """Create and layout all GUI widgets."""
        # Main container
        main_frame = tk.Frame(self._root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ===== COURSE SECTION =====
        course_frame = tk.LabelFrame(main_frame, text="Courses", padx=5, pady=5)
        course_frame.pack(fill=tk.BOTH, expand=False, pady=5)
        
        button_frame = tk.Frame(course_frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(button_frame, text="Get Course List", 
                 command=self._on_get_course_list).pack(side=tk.LEFT, padx=2)
        tk.Button(button_frame, text="Add New Course", 
                 command=self._on_add_course).pack(side=tk.LEFT, padx=2)
        
        tk.Label(course_frame, text="Available Courses:").pack(anchor=tk.W)
        self._course_listbox = tk.Listbox(course_frame, height=4)
        self._course_listbox.pack(fill=tk.BOTH, expand=True)
        self._course_listbox.bind('<<ListboxSelect>>', self._on_course_selected)
        
        # Course details
        tk.Label(course_frame, text="Course Details:").pack(anchor=tk.W, pady=(5, 0))
        self._course_info_label = tk.Label(course_frame, text="No course selected",
                                          justify=tk.LEFT, wraplength=400)
        self._course_info_label.pack(anchor=tk.W)
        
        # ===== STUDENT SECTION =====
        student_frame = tk.LabelFrame(main_frame, text="Students", padx=5, pady=5)
        student_frame.pack(fill=tk.BOTH, expand=False, pady=5)
        
        button_frame = tk.Frame(student_frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(button_frame, text="Add Student", 
                 command=self._on_add_student).pack(side=tk.LEFT, padx=2)
        
        tk.Label(student_frame, text="Students in Course:").pack(anchor=tk.W)
        self._student_listbox = tk.Listbox(student_frame, height=4)
        self._student_listbox.pack(fill=tk.BOTH, expand=True)
        self._student_listbox.bind('<<ListboxSelect>>', self._on_student_selected)
        
        # ===== ASSESSMENT SECTION =====
        assessment_frame = tk.LabelFrame(main_frame, text="Assessment", padx=5, pady=5)
        assessment_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        button_frame = tk.Frame(assessment_frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(button_frame, text="Record Assessment", 
                 command=self._on_record_assessment).pack(side=tk.LEFT, padx=2)
        
        tk.Label(assessment_frame, text="Student Assessments:").pack(anchor=tk.W)
        self._assessment_listbox = tk.Listbox(assessment_frame, height=5)
        self._assessment_listbox.pack(fill=tk.BOTH, expand=True)
        
        # Final grade display
        self._final_grade_label = tk.Label(assessment_frame, text="Final Grade: N/A",
                                          font=("Arial", 12, "bold"))
        self._final_grade_label.pack(anchor=tk.W, pady=(5, 0))
        
        # ===== SHUTDOWN SECTION =====
        shutdown_frame = tk.Frame(main_frame)
        shutdown_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(shutdown_frame, text="Shut Down System", 
                 command=self.handle_shutdown, bg="red", fg="white").pack(side=tk.RIGHT)
    
    def _on_get_course_list(self) -> None:
        """Handle 'Get Course List' button click."""
        try:
            courses = self._controller.get_courses()
            if not courses:
                messagebox.showinfo("Courses", "No courses available.")
                return
            
            course_list = "\n".join(
                f"{c.course_number}: {c.title}" for c in courses
            )
            messagebox.showinfo("Available Courses", course_list)
            self._refresh_course_list()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to get course list: {e}")
    
    def _refresh_course_list(self) -> None:
        """Update the course listbox display."""
        self._course_listbox.delete(0, tk.END)
        courses = self._controller.get_courses()
        for course in courses:
            self._course_listbox.insert(tk.END, f"{course.course_number}: {course.title}")
    
    def _on_course_selected(self, event) -> None:
        """Handle course selection from listbox."""
        selection = self._course_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        courses = self._controller.get_courses()
        if index < len(courses):
            course = courses[index]
            try:
                self._controller.select_course(course.course_number)
                self._display_course_info(course)
                self._refresh_student_list()
                self._clear_assessment_display()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to select course: {e}")
    
    def _display_course_info(self, course) -> None:
        """Display detailed information about a course."""
        info = (f"Course: {course.course_number}\n"
                f"Title: {course.title}\n"
                f"Revision: {course.revision_number}\n"
                f"Professor: {course.professor_name}\n"
                f"Assessment Items: {len(course.assessment_schedule)}")
        self._course_info_label.config(text=info)
    
    def _on_add_course(self) -> None:
        """Handle 'Add New Course' button click."""
        dialog = tk.Toplevel(self._root)
        dialog.title("Add New Course")
        dialog.geometry("500x400")
        
        # Course details frame
        tk.Label(dialog, text="Course Number:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        course_number_entry = tk.Entry(dialog)
        course_number_entry.grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Title:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        title_entry = tk.Entry(dialog)
        title_entry.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Revision Number:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        revision_entry = tk.Entry(dialog)
        revision_entry.grid(row=2, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Initial Offering Date (YYYY-MM-DD):").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        date_entry = tk.Entry(dialog)
        date_entry.grid(row=3, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Professor Name:").grid(row=4, column=0, sticky=tk.W, padx=5, pady=5)
        professor_entry = tk.Entry(dialog)
        professor_entry.grid(row=4, column=1, sticky=tk.EW, padx=5, pady=5)
        
        # Assessment items frame
        tk.Label(dialog, text="Assessment Items (ID, Name, Weight %):").grid(row=5, column=0, columnspan=2, sticky=tk.W, padx=5, pady=(10, 5))
        
        assessment_frame = tk.Frame(dialog)
        assessment_frame.grid(row=6, column=0, columnspan=2, sticky=tk.NSEW, padx=5, pady=5)
        
        assessment_listbox = tk.Listbox(assessment_frame, height=5)
        assessment_listbox.pack(fill=tk.BOTH, expand=True)
        
        assessment_entries = []
        
        def _add_assessment_item():
            item_dialog = tk.Toplevel(dialog)
            item_dialog.title("Add Assessment Item")
            item_dialog.geometry("300x150")
            
            tk.Label(item_dialog, text="Assessment ID:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
            item_id_entry = tk.Entry(item_dialog)
            item_id_entry.grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)
            
            tk.Label(item_dialog, text="Assessment Name:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
            item_name_entry = tk.Entry(item_dialog)
            item_name_entry.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=5)
            
            tk.Label(item_dialog, text="Weight (%):").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
            item_weight_entry = tk.Entry(item_dialog)
            item_weight_entry.grid(row=2, column=1, sticky=tk.EW, padx=5, pady=5)
            
            def _save_item():
                try:
                    item_id = int(item_id_entry.get())
                    item_name = item_name_entry.get().strip()
                    item_weight = float(item_weight_entry.get())
                    
                    if not item_name:
                        messagebox.showerror("Error", "Assessment name cannot be empty.")
                        return
                    
                    assessment_entries.append((item_id, item_name, item_weight))
                    assessment_listbox.insert(tk.END, f"{item_id}: {item_name} ({item_weight}%)")
                    item_dialog.destroy()
                except ValueError:
                    messagebox.showerror("Error", "Invalid input. Check ID (int), Name (text), Weight (decimal).")
            
            tk.Button(item_dialog, text="Save", command=_save_item).grid(row=3, column=0, columnspan=2, padx=5, pady=10)
        
        tk.Button(dialog, text="Add Assessment Item", command=_add_assessment_item).grid(row=7, column=0, columnspan=2, sticky=tk.EW, padx=5, pady=5)
        
        def _save_course():
            try:
                course_number = course_number_entry.get().strip()
                title = title_entry.get().strip()
                revision_str = revision_entry.get().strip()
                date_str = date_entry.get().strip()
                professor = professor_entry.get().strip()
                
                # Validate inputs
                if not course_number or not title or not revision_str or not date_str or not professor:
                    messagebox.showerror("Error", "All fields are required.")
                    return
                
                if not assessment_entries:
                    messagebox.showerror("Error", "At least one assessment item is required.")
                    return
                
                # Parse revision number
                revision_number = int(revision_str)
                
                # Parse date
                try:
                    initial_offering_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                except ValueError:
                    messagebox.showerror("Error", "Date format invalid. Use YYYY-MM-DD.")
                    return
                
                course_data = {
                    'course_number': course_number,
                    'title': title,
                    'revision_number': revision_number,
                    'initial_offering_date': initial_offering_date,
                    'professor_name': professor
                }
                
                # Create course
                course = self._controller.create_course(course_data, assessment_entries)
                messagebox.showinfo("Success", f"Course {course_number} created successfully.")
                self._refresh_course_list()
                dialog.destroy()
                
            except ValueError as e:
                messagebox.showerror("Error", f"Invalid input: {e}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create course: {e}")
        
        tk.Button(dialog, text="Create Course", command=_save_course).grid(row=8, column=0, columnspan=2, sticky=tk.EW, padx=5, pady=10)
        
        dialog.columnconfigure(1, weight=1)
    
    def _refresh_student_list(self) -> None:
        """Update the student listbox display."""
        self._student_listbox.delete(0, tk.END)
        try:
            course = self._controller.get_selected_course()
            if course:
                students = self._controller.get_students_for_course(course.course_number)
                for student in students:
                    self._student_listbox.insert(tk.END, f"{student.student_id}: {student.name}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh student list: {e}")
    
    def _on_student_selected(self, event) -> None:
        """Handle student selection from listbox."""
        selection = self._student_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        try:
            course = self._controller.get_selected_course()
            if course:
                students = self._controller.get_students_for_course(course.course_number)
                if index < len(students):
                    student = students[index]
                    self._controller.select_student(student.student_id)
                    self._refresh_assessment_display()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to select student: {e}")
    
    def _on_add_student(self) -> None:
        """Handle 'Add Student' button click."""
        course = self._controller.get_selected_course()
        if course is None:
            messagebox.showwarning("Warning", "Please select a course first.")
            return
        
        dialog = tk.Toplevel(self._root)
        dialog.title("Add Student")
        dialog.geometry("400x250")
        
        tk.Label(dialog, text="Student Name:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        name_entry = tk.Entry(dialog)
        name_entry.grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Student ID:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        student_id_entry = tk.Entry(dialog)
        student_id_entry.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Course Start Date (YYYY-MM-DD):").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        date_entry = tk.Entry(dialog)
        date_entry.grid(row=2, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Tutor Name:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        tutor_entry = tk.Entry(dialog)
        tutor_entry.grid(row=3, column=1, sticky=tk.EW, padx=5, pady=5)
        
        def _save_student():
            try:
                name = name_entry.get().strip()
                student_id = student_id_entry.get().strip()
                date_str = date_entry.get().strip()
                tutor = tutor_entry.get().strip()
                
                if not name or not student_id or not date_str or not tutor:
                    messagebox.showerror("Error", "All fields are required.")
                    return
                
                try:
                    course_start_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                except ValueError:
                    messagebox.showerror("Error", "Date format invalid. Use YYYY-MM-DD.")
                    return
                
                student_data = {
                    'name': name,
                    'student_id': student_id,
                    'course_start_date': course_start_date,
                    'tutor_name': tutor
                }
                
                self._controller.add_student_to_course(course.course_number, student_data)
                messagebox.showinfo("Success", f"Student {student_id} added successfully.")
                self._refresh_student_list()
                dialog.destroy()
                
            except ValueError as e:
                messagebox.showerror("Error", f"Invalid input: {e}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add student: {e}")
        
        tk.Button(dialog, text="Add Student", command=_save_student).grid(row=4, column=0, columnspan=2, sticky=tk.EW, padx=5, pady=10)
        
        dialog.columnconfigure(1, weight=1)
    
    def _refresh_assessment_display(self) -> None:
        """Update the assessment display for the selected student."""
        self._assessment_listbox.delete(0, tk.END)
        self._final_grade_label.config(text="Final Grade: N/A")
        
        try:
            student = self._controller.get_selected_student()
            if student:
                summary = self._controller.get_student_assessment_summary()
                for assessment_id, name, weight, mark in summary:
                    self._assessment_listbox.insert(tk.END, 
                        f"{assessment_id}: {name} ({weight}%) - Mark: {mark}")
                
                final_grade = student.calculate_final_grade()
                self._final_grade_label.config(text=f"Final Grade: {final_grade:.2f}%")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh assessment display: {e}")
    
    def _clear_assessment_display(self) -> None:
        """Clear the assessment display."""
        self._assessment_listbox.delete(0, tk.END)
        self._final_grade_label.config(text="Final Grade: N/A")
    
    def _on_record_assessment(self) -> None:
        """Handle 'Record Assessment' button click."""
        student = self._controller.get_selected_student()
        course = self._controller.get_selected_course()
        
        if student is None or course is None:
            messagebox.showwarning("Warning", "Please select a course and student first.")
            return
        
        # Get assessment items for selection
        assessment_items = course.assessment_schedule
        if not assessment_items:
            messagebox.showwarning("Warning", "Course has no assessments.")
            return
        
        dialog = tk.Toplevel(self._root)
        dialog.title("Record Assessment")
        dialog.geometry("400x200")
        
        tk.Label(dialog, text="Select Assessment:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        
        assessment_listbox = tk.Listbox(dialog, height=5)
        assessment_listbox.grid(row=1, column=0, columnspan=2, sticky=tk.NSEW, padx=5, pady=5)
        
        for item_id, item_name, weight in assessment_items:
            assessment_listbox.insert(tk.END, f"{item_id}: {item_name}")
        
        tk.Label(dialog, text="Mark (0-100):").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        mark_entry = tk.Entry(dialog)
        mark_entry.grid(row=2, column=1, sticky=tk.EW, padx=5, pady=5)
        
        def _save_mark():
            selection = assessment_listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Please select an assessment.")
                return
            
            try:
                mark_str = mark_entry.get().strip()
                if not mark_str:
                    messagebox.showerror("Error", "Mark cannot be empty.")
                    return
                
                mark = float(mark_str)
                assessment_id, _, _ = assessment_items[selection[0]]
                
                final_grade = self._controller.record_assessment_mark(assessment_id, mark)
                messagebox.showinfo("Success", f"Mark recorded. New final grade: {final_grade:.2f}%")
                self._refresh_assessment_display()
                dialog.destroy()
                
            except ValueError as e:
                messagebox.showerror("Error", f"Invalid mark: {e}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to record mark: {e}")
        
        tk.Button(dialog, text="Record Mark", command=_save_mark).grid(row=3, column=0, columnspan=2, sticky=tk.EW, padx=5, pady=10)
        
        dialog.columnconfigure(1, weight=1)
    
    def handle_shutdown(self) -> None:
        """Handle safe application shutdown."""
        if messagebox.askyesno("Shut Down", "Save all courses and close the application?"):
            try:
                self._controller.shutdown()
                self._root.destroy()
            except IOError as e:
                messagebox.showerror("Error", f"Failed to save courses: {e}\nApplication will remain open.")
            except Exception as e:
                messagebox.showerror("Error", f"Unexpected error during shutdown: {e}")
    
    def run(self) -> None:
        """Start the Tkinter event loop."""
        self._root.mainloop()
