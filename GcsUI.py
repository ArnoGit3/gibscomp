import tkinter as tk
from tkinter import ttk, messagebox
import pymysql

# ---------------- Database Connection ----------------
db = pymysql.connect(
    host="localhost",
    user="root",
    password="Arno@2004",  # your MySQL password
    database="gibscomps"
)
cursor = db.cursor()

# ----------------- Helper Functions -----------------
def get_columns(table):
    cursor.execute(f"DESCRIBE {table}")
    columns = [row[0] for row in cursor.fetchall() if row[5] != "auto_increment"]
    return columns

def get_foreign_key_options(table, column):
    fk_map = {
        "employee": {"department_id": "department"},
        "employee2": {"department_id": "department"},
        "project": {"region_id": "region"},
        "salary": {"employee_id": "employee"},
    }
    try:
        if table in fk_map and column in fk_map[table]:
            ref_table = fk_map[table][column]
            cursor.execute(f"SELECT id FROM {ref_table}")
            return [str(row[0]) for row in cursor.fetchall()]
    except:
        return []
    return []

def create_input_fields(table):
    for widget in frame_fields.winfo_children():
        widget.destroy()

    columns = get_columns(table)
    entries.clear()

    for i, col in enumerate(columns):
        tk.Label(frame_fields, text=col, font=("Segoe UI", 12), bg="#f4f6f9", fg="#333").grid(row=i, column=0, padx=15, pady=8, sticky="w")
        fk_options = get_foreign_key_options(table, col)
        if fk_options:
            combo = ttk.Combobox(frame_fields, values=fk_options, state="readonly", font=("Segoe UI", 12))
            combo.grid(row=i, column=1, padx=15, pady=8, sticky="ew")
            entries[col] = combo
        else:
            entry = tk.Entry(frame_fields, font=("Segoe UI", 12))
            entry.grid(row=i, column=1, padx=15, pady=8, sticky="ew")
            entries[col] = entry

def save_record():
    table = combo_table.get()
    if not table:
        messagebox.showwarning("Warning", "Please select a table")
        return

    columns = list(entries.keys())
    values = []
    for col in columns:
        widget = entries[col]
        if isinstance(widget, ttk.Combobox):
            values.append(widget.get())
        else:
            values.append(widget.get())

    if any(v.strip() == "" for v in values):
        messagebox.showwarning("Warning", "All fields are required")
        return

    try:
        placeholders = ", ".join(["%s"] * len(values))
        cols = ", ".join(columns)
        sql = f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"
        cursor.execute(sql, values)
        db.commit()
        messagebox.showinfo("Success", f"Record added to {table} successfully")
        for widget in entries.values():
            if isinstance(widget, ttk.Combobox):
                widget.set("")
            else:
                widget.delete(0, tk.END)
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ----------------- GUI -----------------
root = tk.Tk()
root.title("Gibs Computers")
root.geometry("900x600")  # Larger window
root.configure(bg="#87aee9")  # Light dashboard background

style = ttk.Style()
style.configure("TButton", font=("Segoe UI", 12), padding=10)
style.configure("TCombobox", font=("Segoe UI", 12))

title_label = tk.Label(root, text="GCS Dynamic Table Entry", font=("Segoe UI", 18, "bold"), bg="#f4f6f9", fg="#2c3e50")
title_label.pack(pady=20)

tk.Label(root, text="Select Table:", font=("Segoe UI", 14), bg="#f4f6f9", fg="#333").pack(pady=5)
tables = ["department", "employee", "employee2", "project", "region", "salary"]
combo_table = ttk.Combobox(root, values=tables, state="readonly", font=("Segoe UI", 12))
combo_table.pack(pady=10)
combo_table.bind("<<ComboboxSelected>>", lambda e: create_input_fields(combo_table.get()))

frame_fields = tk.Frame(root, bg="#f4f6f9")
frame_fields.pack(pady=20, fill="x", padx=50)

entries = {}
save_btn = ttk.Button(root, text="Save Record", command=save_record)
save_btn.pack(pady=20)

root.mainloop()