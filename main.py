"""Student Management System — Tkinter desktop application."""
from __future__ import annotations

import csv
import sqlite3
import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "students.db"


class StudentStore:
    def __init__(self, path: Path = DB_PATH):
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("""CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            email TEXT NOT NULL DEFAULT '',
            phone TEXT NOT NULL DEFAULT '',
            course TEXT NOT NULL DEFAULT '',
            year TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_DATE
        )""")
        self.connection.commit()

    def all(self, query: str = ""):
        term = f"%{query.strip()}%"
        return self.connection.execute("""SELECT * FROM students
            WHERE ? = '%%' OR student_id LIKE ? OR name LIKE ? OR email LIKE ? OR course LIKE ?
            ORDER BY name COLLATE NOCASE""", (term, term, term, term, term)).fetchall()

    def save(self, values: dict, student_id: int | None = None):
        if student_id:
            self.connection.execute("""UPDATE students SET student_id=?, name=?, email=?, phone=?, course=?, year=? WHERE id=?""",
                (*values.values(), student_id))
        else:
            self.connection.execute("INSERT INTO students (student_id,name,email,phone,course,year) VALUES (?,?,?,?,?,?)", tuple(values.values()))
        self.connection.commit()

    def delete(self, row_id: int):
        self.connection.execute("DELETE FROM students WHERE id=?", (row_id,))
        self.connection.commit()


class StudentApp(tk.Tk):
    FIELDS = (("student_id", "Student ID *"), ("name", "Full name *"), ("email", "Email"),
              ("phone", "Phone"), ("course", "Course / Program"), ("year", "Year / Level"))

    def __init__(self):
        super().__init__()
        self.title("Student Management System")
        self.geometry("1050x680")
        self.minsize(850, 560)
        self.configure(bg="#f4f6fa")
        self.store = StudentStore()
        self.selected_db_id: int | None = None
        self.vars = {key: tk.StringVar() for key, _ in self.FIELDS}
        self.search_var = tk.StringVar()
        self._style()
        self._layout()
        self.refresh()

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background="white", fieldbackground="white", rowheight=34, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#eef2f8", foreground="#334155", font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#dbeafe")], foreground=[("selected", "#172554")])
        style.configure("TEntry", padding=9)
        style.configure("TCombobox", padding=8)

    def _layout(self):
        header = tk.Frame(self, bg="#14213d", padx=28, pady=20)
        header.pack(fill="x")
        tk.Label(header, text="STUDENT MANAGEMENT", bg="#14213d", fg="white", font=("Segoe UI", 19, "bold")).pack(anchor="w")
        tk.Label(header, text="Keep student records organized in one place", bg="#14213d", fg="#bac8df", font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 0))

        body = tk.Frame(self, bg="#f4f6fa", padx=24, pady=20)
        body.pack(fill="both", expand=True)
        form = tk.Frame(body, bg="white", padx=18, pady=16, highlightbackground="#e3e8f0", highlightthickness=1)
        form.pack(side="left", fill="y", padx=(0, 18))
        tk.Label(form, text="Student details", bg="white", fg="#172033", font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 12))
        for key, label in self.FIELDS:
            tk.Label(form, text=label, bg="white", fg="#526076", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(5, 3))
            if key == "year":
                widget = ttk.Combobox(form, textvariable=self.vars[key], values=("Year 1", "Year 2", "Year 3", "Year 4", "Graduate", "Other"), width=27)
            else:
                widget = ttk.Entry(form, textvariable=self.vars[key], width=30)
            widget.pack(fill="x")
        actions = tk.Frame(form, bg="white")
        actions.pack(fill="x", pady=(18, 0))
        self._button(actions, "Save student", "#2563eb", self.save_student).pack(fill="x", pady=3)
        self._button(actions, "Clear form", "#64748b", self.clear_form).pack(fill="x", pady=3)
        self._button(actions, "Delete selected", "#dc3c48", self.delete_student).pack(fill="x", pady=3)

        right = tk.Frame(body, bg="#f4f6fa")
        right.pack(side="left", fill="both", expand=True)
        top = tk.Frame(right, bg="#f4f6fa")
        top.pack(fill="x", pady=(0, 12))
        tk.Label(top, text="Students", bg="#f4f6fa", fg="#172033", font=("Segoe UI", 16, "bold")).pack(side="left")
        self._button(top, "Export CSV", "#0f766e", self.export_csv).pack(side="right")
        search = ttk.Entry(right, textvariable=self.search_var)
        search.pack(fill="x", pady=(0, 12), ipady=3)
        search.bind("<KeyRelease>", lambda _event: self.refresh())
        columns = ("student_id", "name", "email", "phone", "course", "year")
        self.table = ttk.Treeview(right, columns=columns, show="headings", selectmode="browse")
        labels = ("Student ID", "Full name", "Email", "Phone", "Course", "Year")
        widths = (90, 140, 165, 105, 125, 80)
        for col, label, width in zip(columns, labels, widths):
            self.table.heading(col, text=label)
            self.table.column(col, width=width, minwidth=65, anchor="w")
        self.table.pack(fill="both", expand=True)
        self.table.bind("<<TreeviewSelect>>", self.on_select)
        self.count_label = tk.Label(right, text="", bg="#f4f6fa", fg="#64748b", font=("Segoe UI", 9))
        self.count_label.pack(anchor="w", pady=(8, 0))

    @staticmethod
    def _button(parent, label, color, command):
        return tk.Button(parent, text=label, command=command, bg=color, fg="white", activebackground=color,
                         activeforeground="white", relief="flat", cursor="hand2", padx=12, pady=9,
                         font=("Segoe UI", 9, "bold"))

    def refresh(self):
        for item in self.table.get_children():
            self.table.delete(item)
        rows = self.store.all(self.search_var.get())
        for row in rows:
            self.table.insert("", "end", iid=str(row["id"]), values=tuple(row[key] for key, _ in self.FIELDS))
        self.count_label.config(text=f"{len(rows)} student{'s' if len(rows) != 1 else ''} shown")

    def save_student(self):
        values = {key: var.get().strip() for key, var in self.vars.items()}
        if not values["student_id"] or not values["name"]:
            messagebox.showwarning("Missing details", "Student ID and full name are required.")
            return
        try:
            self.store.save(values, self.selected_db_id)
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate ID", "That Student ID is already in use. Please enter a unique ID.")
            return
        self.clear_form()
        self.refresh()

    def on_select(self, _event=None):
        selection = self.table.selection()
        if not selection:
            return
        self.selected_db_id = int(selection[0])
        row = self.store.connection.execute("SELECT * FROM students WHERE id=?", (self.selected_db_id,)).fetchone()
        for key, _ in self.FIELDS:
            self.vars[key].set(row[key])

    def clear_form(self):
        self.selected_db_id = None
        for var in self.vars.values():
            var.set("")
        for item in self.table.selection():
            self.table.selection_remove(item)

    def delete_student(self):
        if not self.selected_db_id:
            messagebox.showinfo("Select a student", "Choose a student in the table first.")
            return
        if messagebox.askyesno("Delete student", "Delete this student record? This cannot be undone."):
            self.store.delete(self.selected_db_id)
            self.clear_form()
            self.refresh()

    def export_csv(self):
        path = filedialog.asksaveasfilename(title="Export student records", defaultextension=".csv",
            filetypes=(("CSV files", "*.csv"),), initialfile=f"students-{date.today().isoformat()}.csv")
        if not path:
            return
        rows = self.store.all(self.search_var.get())
        with open(path, "w", newline="", encoding="utf-8-sig") as output:
            writer = csv.writer(output)
            writer.writerow([label for _, label in self.FIELDS])
            writer.writerows([row[key] for key, _ in self.FIELDS] for row in rows)
        messagebox.showinfo("Export complete", f"Exported {len(rows)} records to:\n{path}")


if __name__ == "__main__":
    StudentApp().mainloop()
