"""
Module: course_management_gui.py
Purpose: Graphical user interface for the course management system using tkinter.
Author: Rodolfo Cota Borbon
Student ID: 3774866
Date: 2026-08-19
"""

import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
from controllers.course_management_controller import CourseManagementController


class CourseManagementGUI:
    """Graphical interface for the Course Management System.
    
    Manages Tkinter widgets, captures user input, displays results and errors,
    and delegates application logic to the controller.
    """
    
    def __init__(self, root: tk.Tk, controller: CourseManagementController) -> None:
        """Initialize the GUI with a root window and controller.
        
        Parameters:
            root (tk.Tk): The root Tkinter window.
            controller (CourseManagementController): The application controller.
        """
        self._root = root
        self._controller = controller
        
        self._root.title("Course Management System")
        self._root.geometry("900x700")
        self._root.configure(bg="white")
        self._root.protocol("WM_DELETE_WINDOW", self.handle_shutdown)
        
        self._configure_styles()
        self._create_widgets()
        self._refresh_course_list()
    
    def _configure_styles(self) -> None:
        """Configure Ttk styles for modern appearance."""
        style = ttk.Style()
        
        style.theme_use("aqua" if self._root.tk.call("tk", "windowingsystem") == "aqua" else "clam")
        
        style.configure(
            "CourseSection.TLabelframe",
            background="white",
            foreground="#1a5490",
            borderwidth=2,
            relief="solid"
        )
        style.configure(
            "CourseSection.TLabelframe.Label",
            background="white",
            foreground="#1a5490",
            font=("Arial", 11, "bold")
        )
        
        style.configure(
            "StudentSection.TLabelframe",
            background="white",
            foreground="#2e7d32",
            borderwidth=2,
            relief="solid"
        )
        style.configure(
            "StudentSection.TLabelframe.Label",
            background="white",
            foreground="#2e7d32",
            font=("Arial", 11, "bold")
        )
        
        style.configure(
            "AssessmentSection.TLabelframe",
            background="white",
            foreground="#d9480f",
            borderwidth=2,
            relief="solid"
        )
        style.configure(
            "AssessmentSection.TLabelframe.Label",
            background="white",
            foreground="#d9480f",
            font=("Arial", 11, "bold")
        )
        
        style.configure(
            "Modern.TButton",
            font=("Arial", 10),
            padding=5
        )
        
        style.map(
            "Modern.TButton",
            background=[("pressed", "#f0f0f0"), ("active", "#e8e8e8")]
        )
    
    def _create_widgets(self) -> None:
        """Create and layout all GUI widgets."""
        header_frame = tk.Frame(self._root, bg="white")
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        
        title_label = tk.Label(
            header_frame,
            text="📚 Course Management System",
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#1a5490"
        )
        title_label.pack(pady=(15, 5), padx=10)
        
        subtitle_label = tk.Label(
            header_frame,
            text="Manage courses, track students, and record assessments",
            font=("Arial", 10),
            bg="white",
            fg="#666666"
        )
        subtitle_label.pack(pady=(0, 15), padx=10)
        
        separator = tk.Frame(self._root, bg="#d0d0d0", height=3)
        separator.pack(fill=tk.X, padx=0, pady=0)
        
        main_frame = tk.Frame(self._root, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)
        
        course_frame = ttk.LabelFrame(
            main_frame,
            text="📖 COURSES",
            style="CourseSection.TLabelframe"
        )
        course_frame.pack(fill=tk.BOTH, expand=False, pady=(0, 12))
        
        button_frame = tk.Frame(course_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=8, padx=8)
        
        ttk.Button(button_frame, text="📋 Get Course List", command=self._on_get_course_list, style="Modern.TButton").pack(side=tk.LEFT, padx=3, pady=2)
        ttk.Button(button_frame, text="➕ Add New Course", command=self._on_add_course, style="Modern.TButton").pack(side=tk.LEFT, padx=3, pady=2)
        
        tk.Label(course_frame, text="Available Courses:", bg="white", fg="#555555", font=("Arial", 9, "bold")).pack(anchor=tk.W, padx=8, pady=(5, 3))
        self._course_listbox = tk.Listbox(course_frame, height=4, bg="#fafafa", fg="black", font=("Arial", 10), bd=1)
        self._course_listbox.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 5))
        self._course_listbox.bind('<<ListboxSelect>>', self._on_course_selected)
        
        separator_course = tk.Frame(course_frame, bg="#e8e8e8", height=1)
        separator_course.pack(fill=tk.X, padx=8, pady=5)
        
        tk.Label(course_frame, text="Course Details:", bg="white", fg="#555555", font=("Arial", 9, "bold")).pack(anchor=tk.W, padx=8, pady=(5, 3))
        self._course_info_label = tk.Label(
            course_frame,
            text="No course selected",
            justify=tk.LEFT,
            wraplength=500,
            bg="white",
            fg="black",
            font=("Arial", 9),
            relief=tk.FLAT,
            padx=8,
            pady=8
        )
        self._course_info_label.pack(anchor=tk.W, fill=tk.X, padx=8, pady=(0, 8))
        
        student_frame = ttk.LabelFrame(
            main_frame,
            text="👥 STUDENTS",
            style="StudentSection.TLabelframe"
        )
        student_frame.pack(fill=tk.BOTH, expand=False, pady=(0, 12))
        
        button_frame = tk.Frame(student_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=8, padx=8)
        
        ttk.Button(button_frame, text="➕ Add Student", command=self._on_add_student, style="Modern.TButton").pack(side=tk.LEFT, padx=3, pady=2)
        
        tk.Label(student_frame, text="Students in Course:", bg="white", fg="#555555", font=("Arial", 9, "bold")).pack(anchor=tk.W, padx=8, pady=(5, 3))
        self._student_listbox = tk.Listbox(student_frame, height=4, bg="#fafafa", fg="black", font=("Arial", 10), bd=1)
        self._student_listbox.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        self._student_listbox.bind('<<ListboxSelect>>', self._on_student_selected)
        
        assessment_frame = ttk.LabelFrame(
            main_frame,
            text="📊 ASSESSMENT",
            style="AssessmentSection.TLabelframe"
        )
        assessment_frame.pack(fill=tk.BOTH, expand=True, pady=0)
        
        button_frame = tk.Frame(assessment_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=8, padx=8)
        
        ttk.Button(button_frame, text="📝 Record Assessment", command=self._on_record_assessment, style="Modern.TButton").pack(side=tk.LEFT, padx=3, pady=2)
        
        tk.Label(assessment_frame, text="Student Assessments:", bg="white", fg="#555555", font=("Arial", 9, "bold")).pack(anchor=tk.W, padx=8, pady=(5, 3))
        
        treeview_frame = tk.Frame(assessment_frame, bg="white")
        treeview_frame.pack(fill=tk.BOTH, expand=False, padx=8, pady=(0, 5))
        
        self._assessment_treeview = ttk.Treeview(
            treeview_frame,
            columns=("Assessment", "Weight", "Mark"),
            height=4,
            show="headings"
        )
        self._assessment_treeview.column("#0", width=0, stretch=tk.NO)
        self._assessment_treeview.column("Assessment", anchor=tk.W, width=250)
        self._assessment_treeview.column("Weight", anchor=tk.CENTER, width=100)
        self._assessment_treeview.column("Mark", anchor=tk.CENTER, width=100)
        
        self._assessment_treeview.heading("#0", text="")
        self._assessment_treeview.heading("Assessment", text="Assessment Item")
        self._assessment_treeview.heading("Weight", text="Weight (%)")
        self._assessment_treeview.heading("Mark", text="Mark")
        
        scrollbar = ttk.Scrollbar(treeview_frame, orient=tk.VERTICAL, command=self._assessment_treeview.yview)
        self._assessment_treeview.configure(yscroll=scrollbar.set)
        
        self._assessment_treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        separator_assessment = tk.Frame(assessment_frame, bg="#e8e8e8", height=1)
        separator_assessment.pack(fill=tk.X, padx=8, pady=5)
        
        self._final_grade_label = tk.Label(
            assessment_frame,
            text="Final Grade: N/A",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#d9480f"
        )
        self._final_grade_label.pack(anchor=tk.W, padx=8, pady=(0, 8))
    
    def _on_get_course_list(self) -> None:
        """Handle 'Get Course List' button click."""
        try:
            courses = self._controller.get_courses()
            if not courses:
                messagebox.showinfo("Courses", "No courses available.")
                return
            
            dialog = tk.Toplevel(self._root)
            dialog.title("Available Courses")
            dialog.geometry("900x450")
            dialog.configure(bg="white")
            
            tk.Label(dialog, text="Available Courses:", bg="white", fg="black", font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(10, 5))
            
            treeview_frame = tk.Frame(dialog, bg="white")
            treeview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
            
            course_treeview = ttk.Treeview(
                treeview_frame,
                columns=("Number", "Title", "Professor", "Revision", "Offerings"),
                height=15,
                show="headings"
            )
            
            course_treeview.column("#0", width=0, stretch=tk.NO)
            course_treeview.column("Number", anchor=tk.W, width=80)
            course_treeview.column("Title", anchor=tk.W, width=300)
            course_treeview.column("Professor", anchor=tk.W, width=180)
            course_treeview.column("Revision", anchor=tk.CENTER, width=70)
            course_treeview.column("Offerings", anchor=tk.CENTER, width=80)
            
            course_treeview.heading("#0", text="")
            course_treeview.heading("Number", text="Course #")
            course_treeview.heading("Title", text="Title")
            course_treeview.heading("Professor", text="Professor Name")
            course_treeview.heading("Revision", text="Rev.")
            course_treeview.heading("Offerings", text="# Assessments")
            
            scrollbar = ttk.Scrollbar(treeview_frame, orient=tk.VERTICAL, command=course_treeview.yview)
            course_treeview.configure(yscroll=scrollbar.set)
            
            for i, course in enumerate(courses):
                course_treeview.insert(
                    "",
                    tk.END,
                    values=(
                        course.course_number,
                        course.title,
                        course.professor_name,
                        course.revision_number,
                        len(course.assessment_schedule)
                    ),
                    tags=("oddrow" if i % 2 == 0 else "evenrow",)
                )
            
            course_treeview.tag_configure("oddrow", background="#f0f0f0")
            course_treeview.tag_configure("evenrow", background="white")
            
            course_treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            button_frame = tk.Frame(dialog, bg="white")
            button_frame.pack(pady=(10, 10))
            ttk.Button(button_frame, text="Close", command=dialog.destroy, style="Modern.TButton").pack()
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
        dialog.configure(bg="white")
        
        tk.Label(dialog, text="Course Number:", bg="white", fg="black").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        course_number_entry = tk.Entry(dialog)
        course_number_entry.grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Title:", bg="white", fg="black").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        title_entry = tk.Entry(dialog)
        title_entry.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Revision Number:", bg="white", fg="black").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        revision_entry = tk.Entry(dialog)
        revision_entry.grid(row=2, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Initial Offering Date (YYYY-MM-DD):", bg="white", fg="black").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        date_entry = tk.Entry(dialog)
        date_entry.grid(row=3, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Professor Name:", bg="white", fg="black").grid(row=4, column=0, sticky=tk.W, padx=5, pady=5)
        professor_entry = tk.Entry(dialog)
        professor_entry.grid(row=4, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Assessment Items (ID, Name, Weight %):", bg="white", fg="black").grid(row=5, column=0, columnspan=2, sticky=tk.W, padx=5, pady=(10, 5))
        
        assessment_frame = tk.Frame(dialog, bg="white")
        assessment_frame.grid(row=6, column=0, columnspan=2, sticky=tk.NSEW, padx=5, pady=5)
        
        assessment_listbox = tk.Listbox(assessment_frame, height=5)
        assessment_listbox.pack(fill=tk.BOTH, expand=True)
        
        assessment_entries = []
        
        def _add_assessment_item():
            item_dialog = tk.Toplevel(dialog)
            item_dialog.title("Add Assessment Item")
            item_dialog.geometry("300x150")
            item_dialog.configure(bg="white")
            
            tk.Label(item_dialog, text="Assessment ID:", bg="white", fg="black").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
            item_id_entry = tk.Entry(item_dialog)
            item_id_entry.grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)
            
            tk.Label(item_dialog, text="Assessment Name:", bg="white", fg="black").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
            item_name_entry = tk.Entry(item_dialog)
            item_name_entry.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=5)
            
            tk.Label(item_dialog, text="Weight (%):", bg="white", fg="black").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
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
            
            ttk.Button(item_dialog, text="Save", command=_save_item, style="Modern.TButton").grid(row=3, column=0, columnspan=2, padx=5, pady=10, sticky=tk.EW)
        
        ttk.Button(dialog, text="Add Assessment Item", command=_add_assessment_item, style="Modern.TButton").grid(row=7, column=0, columnspan=2, sticky=tk.EW, padx=5, pady=5)
        
        def _save_course():
            try:
                course_number = course_number_entry.get().strip()
                title = title_entry.get().strip()
                revision_str = revision_entry.get().strip()
                date_str = date_entry.get().strip()
                professor = professor_entry.get().strip()
                
                if not course_number or not title or not revision_str or not date_str or not professor:
                    messagebox.showerror("Error", "All fields are required.")
                    return
                
                if not assessment_entries:
                    messagebox.showerror("Error", "At least one assessment item is required.")
                    return
                
                revision_number = int(revision_str)
                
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
                
                course = self._controller.create_course(course_data, assessment_entries)
                messagebox.showinfo("Success", f"Course {course_number} created successfully.")
                self._refresh_course_list()
                dialog.destroy()
                
            except ValueError as e:
                messagebox.showerror("Error", f"Invalid input: {e}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create course: {e}")
        
        ttk.Button(dialog, text="Create Course", command=_save_course, style="Modern.TButton").grid(row=8, column=0, columnspan=2, sticky=tk.EW, padx=5, pady=10)
        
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
        dialog.configure(bg="white")
        
        tk.Label(dialog, text="Student Name:", bg="white", fg="black").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        name_entry = tk.Entry(dialog)
        name_entry.grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Student ID:", bg="white", fg="black").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        student_id_entry = tk.Entry(dialog)
        student_id_entry.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Course Start Date (YYYY-MM-DD):", bg="white", fg="black").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        date_entry = tk.Entry(dialog)
        date_entry.grid(row=2, column=1, sticky=tk.EW, padx=5, pady=5)
        
        tk.Label(dialog, text="Tutor Name:", bg="white", fg="black").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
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
        
        ttk.Button(dialog, text="Add Student", command=_save_student, style="Modern.TButton").grid(row=4, column=0, columnspan=2, sticky=tk.EW, padx=5, pady=10)
        
        dialog.columnconfigure(1, weight=1)
    
    def _refresh_assessment_display(self) -> None:
        """Update the assessment display for the selected student."""
        for item in self._assessment_treeview.get_children():
            self._assessment_treeview.delete(item)
        self._final_grade_label.config(text="Final Grade: N/A")
        
        try:
            student = self._controller.get_selected_student()
            if student:
                summary = self._controller.get_student_assessment_summary()
                for assessment_id, name, weight, mark in summary:
                    self._assessment_treeview.insert(
                        "",
                        tk.END,
                        values=(f"{assessment_id}: {name}", f"{weight:.1f}", f"{mark:.2f}")
                    )
                
                final_grade = student.calculate_final_grade()
                self._final_grade_label.config(text=f"Final Grade: {final_grade:.2f}%")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh assessment display: {e}")
    
    def _clear_assessment_display(self) -> None:
        """Clear the assessment display."""
        for item in self._assessment_treeview.get_children():
            self._assessment_treeview.delete(item)
        self._final_grade_label.config(text="Final Grade: N/A")
    
    def _on_record_assessment(self) -> None:
        """Handle 'Record Assessment' button click."""
        student = self._controller.get_selected_student()
        course = self._controller.get_selected_course()
        
        if student is None or course is None:
            messagebox.showwarning("Warning", "Please select a course and student first.")
            return
        
        assessment_items = course.assessment_schedule
        if not assessment_items:
            messagebox.showwarning("Warning", "Course has no assessments.")
            return
        
        dialog = tk.Toplevel(self._root)
        dialog.title("Record Assessment")
        dialog.geometry("400x200")
        dialog.configure(bg="white")
        
        tk.Label(dialog, text="Select Assessment:", bg="white", fg="black").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        
        assessment_listbox = tk.Listbox(dialog, height=5)
        assessment_listbox.grid(row=1, column=0, columnspan=2, sticky=tk.NSEW, padx=5, pady=5)
        
        for item_id, item_name, weight in assessment_items:
            assessment_listbox.insert(tk.END, f"{item_id}: {item_name}")
        
        tk.Label(dialog, text="Mark (0-100):", bg="white", fg="black").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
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
        
        ttk.Button(dialog, text="Record Mark", command=_save_mark, style="Modern.TButton").grid(row=3, column=0, columnspan=2, sticky=tk.EW, padx=5, pady=10)
        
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
