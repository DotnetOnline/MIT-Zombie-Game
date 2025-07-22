import tkinter as tk
from tkinter import ttk, messagebox
from config import BG_COLOR, FG_COLOR
from gameplay.survivors import Survivor
import re

class Managment(object):
    def __init__(self, root, main_frame, management_frame, show_main_callback):
        self.root = root
        self.main_frame = main_frame
        self.management_frame = management_frame
        self.show_main_callback = show_main_callback
        self.survivor_list = [
            Survivor("Alice", 'Doctor',"Idle", 8, 7, 3, 6, 4),
            Survivor("Bob", 'Farmer', "Idle", 4, 5, 9, 2, 3),
            Survivor("Charlie",'Engineer', "Idle", 5, 6, 4, 9, 5),
        ]

        # Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TButton", font=("Segoe UI", 12, "bold"), padding=8, background="#222", foreground=FG_COLOR)
        style.configure("TCombobox", font=("Segoe UI", 12), padding=4)
        style.map("TButton", background=[('active', '#444'), ('pressed', '#111')], foreground=[('active', FG_COLOR)])

        container = tk.Frame(self.management_frame, bg=BG_COLOR, bd=2, relief="ridge")
        container.pack(expand=True, fill="both", padx=40, pady=40)

        tk.Label(container, text="Survivor Management", font=("Segoe UI", 26, "bold"), bg=BG_COLOR, fg=FG_COLOR).pack(pady=(0, 30))

        # Base Stats    
        base_stats_frame = tk.LabelFrame(container, text="Base Stats", font=("Segoe UI", 15, "bold"), bg=BG_COLOR, fg=FG_COLOR, bd=3, relief="ridge", labelanchor="n")
        base_stats_frame.pack(pady=(0, 25), fill="x", padx=10)
        self.base_stat_labels = {}
        for i, (label, value) in enumerate(self.get_base_stats().items()):
            tk.Label(base_stats_frame, text=f"{label}: ", font=("Segoe UI", 13, "bold"), bg=BG_COLOR, fg="#4ecdc4").grid(row=i, column=0, sticky="w", padx=10, pady=4)
            lbl = tk.Label(base_stats_frame, text=str(value), font=("Segoe UI", 13, "bold"), bg=BG_COLOR, fg=FG_COLOR)
            lbl.grid(row=i, column=1, sticky="e", padx=10, pady=4)
            self.base_stat_labels[label] = lbl

        # Dropdown + Assignment    
        selection_frame = tk.Frame(container, bg=BG_COLOR)
        selection_frame.pack(pady=10, fill="x")

        tk.Label(selection_frame, text="Select Survivor", font=("Segoe UI", 14, "bold"), bg=BG_COLOR, fg=FG_COLOR).grid(row=0, column=0, sticky="w", padx=5, pady=(0, 2))
        self.survivor_var = tk.StringVar()
        self.update_survivor_dropdown()
        self.survivor_dropdown = ttk.Combobox(selection_frame, textvariable=self.survivor_var, values=self.survivor_names, state="readonly", width=28)
        self.survivor_dropdown.grid(row=1, column=0, sticky="w", padx=5, pady=(0, 10))

        tk.Label(selection_frame, text="Assign to", font=("Segoe UI", 14, "bold"), bg=BG_COLOR, fg=FG_COLOR).grid(row=0, column=1, sticky="w", padx=20, pady=(0, 2))
        self.work_var = tk.StringVar()
        work_options = ["Clown School", "Farm", "Hospital", "Defense", "Idle"]
        self.work_dropdown = ttk.Combobox(selection_frame, textvariable=self.work_var, values=work_options, state="readonly", width=20)
        self.work_dropdown.grid(row=1, column=1, sticky="w", padx=20, pady=(0, 10))

        ttk.Button(selection_frame, text="Assign Work", command=self.assign_work).grid(row=2, column=0, columnspan=2, pady=10, sticky="ew")

        # Survivor Stats    
        stats_frame = tk.LabelFrame(container, text="Survivor Stats", font=("Segoe UI", 15, "bold"), bg=BG_COLOR, fg=FG_COLOR, bd=2, relief="groove", labelanchor="n")
        stats_frame.pack(pady=(0, 20), fill="x", padx=10)
        self.stat_labels = {}
        for i, (label, value) in enumerate(self.get_survivor_stats().items()):
            tk.Label(stats_frame, text=f"{label}: ", font=("Segoe UI", 12), bg=BG_COLOR, fg="#aaa").grid(row=i, column=0, sticky="w", padx=10, pady=2)
            lbl = tk.Label(stats_frame, text=str(value), font=("Segoe UI", 12, "bold"), bg=BG_COLOR, fg=FG_COLOR)
            lbl.grid(row=i, column=1, sticky="e", padx=10, pady=2)
            self.stat_labels[label] = lbl

        ttk.Button(container, text="Back to Main", command=self.show_main_callback).pack(pady=(30, 0), anchor="center")

    # Logic Functions    
    def update_survivor_dropdown(self):
        # Show: Name (PreferredRole) - CurrentRole
        self.survivor_names = [f"{s.name} ({s.preffered_role}) - {s.role}" for s in self.survivor_list]

    def assign_work(self):
        selected_survivor = self.survivor_var.get()
        selected_work = self.work_var.get()
        if not selected_survivor or not selected_work:
            messagebox.showwarning("Missing Selection", "Please select both a survivor and a work assignment.")
            return
        # Parse name and preferred role from dropdown string
        match = re.match(r"(.+?) \((.+?)\) - (.+)", selected_survivor)
        if not match:
            messagebox.showerror("Error", "Could not parse survivor selection.")
            return
        name, preffered_role, _ = match.groups()
        for s in self.survivor_list:
            if s.name == name and s.preffered_role == preffered_role:
                s.role = selected_work
                break
        self.update_survivor_dropdown()
        self.survivor_dropdown.config(values=self.survivor_names)
        self.update_stats()
        self.update_base_stats()
        messagebox.showinfo("Assignment", f"Assigned {name} ({preffered_role}) to {selected_work}")

    def get_survivor_stats(self):
        return {
            "Total Survivors": len(self.survivor_list),
            "Clowns": sum(1 for s in self.survivor_list if s.role == "Clown School"),
            "Farmers": sum(1 for s in self.survivor_list if s.role == "Farm"),
            "Hospital": sum(1 for s in self.survivor_list if s.role == "Hospital"),
            "Security": sum(1 for s in self.survivor_list if s.role == "Defense"),
            "Idle": sum(1 for s in self.survivor_list if s.role == "Idle"),
        }

    def get_base_stats(self):
        return {
            "Medicine": sum(s.medicine for s in self.survivor_list if s.role == "Hospital"),
            "Morale": sum(s.morale for s in self.survivor_list if s.role == "Clown School"),
            "Agriculture": sum(s.agriculture for s in self.survivor_list if s.role == "Farm"),
            "Technology": sum(s.technology for s in self.survivor_list if s.role == "Lab"),
            "Defense": sum(s.defense for s in self.survivor_list if s.role == "Defense"),
        }

    def update_stats(self):
        for label, value in self.get_survivor_stats().items():
            if label in self.stat_labels:
                self.stat_labels[label].config(text=str(value))

    def update_base_stats(self):
        for label, value in self.get_base_stats().items():
            if label in self.base_stat_labels:
                self.base_stat_labels[label].config(text=str(value))
    def get_preffered_roles_by_idle_survivors(self):
        return {s.name: s. preffered_role for s in self.survivor_list if s.role == "Idle"}

    def get_preffered_roles_by_farm_survivors(self):
        return {s.name: s. preffered_role for s in self.survivor_list if s.role == "Farm"}

    def get_preffered_roles_by_hospital_survivors(self):
        return {s.name: s. preffered_role for s in self.survivor_list if s.role == "Hospital"}

    def get_preffered_roles_by_defense_survivors(self):
        return {s.name: s. preffered_role for s in self.survivor_list if s.role == "Defense"}

    def get_preffered_roles_by_clown_school_survivors(self):
        return {s.name: s. preffered_role for s in self.survivor_list if s.role == "Clown School"}

    def get_preffered_roles_by_lab_survivors(self):
        return {s.name: s. preffered_role for s in self.survivor_list if s.role == "Lab"}
