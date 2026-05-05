"""
Final Project: Employee Management System
Name: Kushav Shrestha
Course: CIS 189
"""

import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import csv
from datetime import datetime


class Employee:
    def __init__(self, emp_id, name, salary, department):
        self.emp_id = emp_id
        self.name = name
        self.salary = salary
        self.department = department
        self.date_added = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_tuple(self):
        return (self.emp_id, self.name, self.salary, self.department, self.date_added)


class DatabaseManager:
    def __init__(self, db_name="employees.db"):
        self.db_name = db_name
        self.create_table()

    def connect(self):
        return sqlite3.connect(self.db_name)

    def create_table(self):
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    emp_id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    salary REAL NOT NULL,
                    department TEXT NOT NULL,
                    date_added TEXT NOT NULL
                )
            """)
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print("Database error:", e)

    def add_employee(self, employee):
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO employees VALUES (?, ?, ?, ?, ?)
            """, employee.to_tuple())
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False

    def view_employees(self):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM employees")
        rows = cursor.fetchall()
        conn.close()
        return rows

    def search_employee(self, keyword):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM employees 
            WHERE emp_id LIKE ? OR name LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%"))
        rows = cursor.fetchall()
        conn.close()
        return rows

    def update_employee(self, emp_id, name, salary, department):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE employees
            SET name = ?, salary = ?, department = ?
            WHERE emp_id = ?
        """, (name, salary, department, emp_id))
        conn.commit()
        updated = cursor.rowcount
        conn.close()
        return updated

    def delete_employee(self, emp_id):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM employees WHERE emp_id = ?", (emp_id,))
        conn.commit()
        deleted = cursor.rowcount
        conn.close()
        return deleted


class EmployeeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Employee Management System")
        self.root.geometry("800x500")

        self.db = DatabaseManager()

        self.create_widgets()
        self.view_all()

    def create_widgets(self):
        tk.Label(self.root, text="Employee ID").grid(row=0, column=0, padx=10, pady=5)
        tk.Label(self.root, text="Name").grid(row=1, column=0, padx=10, pady=5)
        tk.Label(self.root, text="Salary").grid(row=2, column=0, padx=10, pady=5)
        tk.Label(self.root, text="Department").grid(row=3, column=0, padx=10, pady=5)

        self.emp_id_entry = tk.Entry(self.root)
        self.name_entry = tk.Entry(self.root)
        self.salary_entry = tk.Entry(self.root)
        self.department_entry = tk.Entry(self.root)

        self.emp_id_entry.grid(row=0, column=1)
        self.name_entry.grid(row=1, column=1)
        self.salary_entry.grid(row=2, column=1)
        self.department_entry.grid(row=3, column=1)

        tk.Button(self.root, text="Add", width=15, command=self.add_employee).grid(row=0, column=2, padx=10)
        tk.Button(self.root, text="View All", width=15, command=self.view_all).grid(row=1, column=2)
        tk.Button(self.root, text="Search", width=15, command=self.search_employee).grid(row=2, column=2)
        tk.Button(self.root, text="Update", width=15, command=self.update_employee).grid(row=3, column=2)
        tk.Button(self.root, text="Delete", width=15, command=self.delete_employee).grid(row=4, column=2)
        tk.Button(self.root, text="Clear", width=15, command=self.clear_entries).grid(row=5, column=2)
        tk.Button(self.root, text="Export CSV", width=15, command=self.export_csv).grid(row=6, column=2)

        columns = ("ID", "Name", "Salary", "Department", "Date Added")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130)

        self.tree.grid(row=7, column=0, columnspan=4, padx=10, pady=20)
        self.tree.bind("<ButtonRelease-1>", self.select_row)

    def validate_input(self):
        try:
            emp_id = int(self.emp_id_entry.get())
            name = self.name_entry.get().strip()
            salary = float(self.salary_entry.get())
            department = self.department_entry.get().strip()

            if name == "" or department == "":
                messagebox.showerror("Error", "Name and department cannot be empty.")
                return None

            if salary <= 0:
                messagebox.showerror("Error", "Salary must be greater than 0.")
                return None

            return emp_id, name, salary, department

        except ValueError:
            messagebox.showerror("Error", "Employee ID must be a number and salary must be valid.")
            return None

    def add_employee(self):
        data = self.validate_input()

        if data:
            emp_id, name, salary, department = data
            employee = Employee(emp_id, name, salary, department)

            if self.db.add_employee(employee):
                messagebox.showinfo("Success", "Employee added successfully.")
                self.view_all()
                self.clear_entries()
            else:
                messagebox.showerror("Error", "Employee ID already exists.")

    def view_all(self):
        self.clear_table()
        employees = self.db.view_employees()

        for employee in employees:
            self.tree.insert("", tk.END, values=employee)

    def search_employee(self):
        keyword = self.emp_id_entry.get().strip() or self.name_entry.get().strip()

        if keyword == "":
            messagebox.showerror("Error", "Enter Employee ID or Name to search.")
            return

        self.clear_table()
        results = self.db.search_employee(keyword)

        if results:
            for row in results:
                self.tree.insert("", tk.END, values=row)
        else:
            messagebox.showinfo("Not Found", "No employee found.")

    def update_employee(self):
        data = self.validate_input()

        if data:
            emp_id, name, salary, department = data
            updated = self.db.update_employee(emp_id, name, salary, department)

            if updated:
                messagebox.showinfo("Success", "Employee updated successfully.")
                self.view_all()
                self.clear_entries()
            else:
                messagebox.showerror("Error", "Employee not found.")

    def delete_employee(self):
        try:
            emp_id = int(self.emp_id_entry.get())

            deleted = self.db.delete_employee(emp_id)

            if deleted:
                messagebox.showinfo("Success", "Employee deleted successfully.")
                self.view_all()
                self.clear_entries()
            else:
                messagebox.showerror("Error", "Employee not found.")

        except ValueError:
            messagebox.showerror("Error", "Enter a valid Employee ID.")

    def export_csv(self):
        employees = self.db.view_employees()

        if not employees:
            messagebox.showinfo("Info", "No data to export.")
            return

        try:
            with open("employee_records.csv", "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["ID", "Name", "Salary", "Department", "Date Added"])
                writer.writerows(employees)

            messagebox.showinfo("Success", "Data exported to employee_records.csv")

        except Exception as e:
            messagebox.showerror("Error", f"Could not export file: {e}")

    def select_row(self, event):
        selected = self.tree.focus()

        if selected:
            values = self.tree.item(selected, "values")

            self.clear_entries()

            self.emp_id_entry.insert(0, values[0])
            self.name_entry.insert(0, values[1])
            self.salary_entry.insert(0, values[2])
            self.department_entry.insert(0, values[3])

    def clear_entries(self):
        self.emp_id_entry.delete(0, tk.END)
        self.name_entry.delete(0, tk.END)
        self.salary_entry.delete(0, tk.END)
        self.department_entry.delete(0, tk.END)

    def clear_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)


def main():
    root = tk.Tk()
    app = EmployeeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()