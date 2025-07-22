import tkinter as tk
from tkinter import ttk, messagebox
from config import BG_COLOR, FG_COLOR
from gameplay.survivors import Survivor

class Managment(object):
    def __init__(self, root, main_frame, management_frame, show_main_callback):
        self.main_frame = main_frame
        self.management_frame = management_frame
        self.show_main_callback = show_main_callback
        self.survivor_list = [
            Survivor("Alice", "Medic", 8, 7, 3, 6, 4),
            Survivor("Bob", "Farmer", 4, 5, 9, 2, 3),
            Survivor("Charlie", "Engineer", 5, 6, 4, 9, 5),
        ]

        # Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TButton", font=("Segoe UI", 12, "bold"), padding=8, background="#222", foreground=FG_COLOR)
        style.configure("TCombobox", font=("Segoe UI", 12), padding=4)
        style.map("TButton",
                  background=[('active', '#444'), ('pressed', '#111')],
                  foreground=[('active', FG_COLOR)])

        # Main container
        container = tk.Frame(self.management_frame, bg=BG_COLOR, bd=2, relief="ridge")
        container.pack(expand=True, fill="both", padx=40, pady=40)

        # Title
        tk.Label(
            container,
            text="Survivor Management",
            font=("Segoe UI", 26, "bold"),
            bg=BG_COLOR,
            fg=FG_COLOR
        ).pack(pady=(0, 30))

        # Selection Frame
        selection_frame = tk.Frame(container, bg=BG_COLOR)
        selection_frame.pack(pady=10, fill="x")

        # Survivor selection
        tk.Label(selection_frame, text="Select Survivor", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg=FG_COLOR).grid(row=0, column=0, sticky="w", padx=5, pady=(0, 2))

        self.survivor_var = tk.StringVar()
        survivor_names = [f"{s.name} - {s.role}" for s in self.survivor_list]
        self.survivor_dropdown = ttk.Combobox(
            selection_frame, textvariable=self.survivor_var,
            values=survivor_names, state="readonly", width=28
        )
        self.survivor_dropdown.grid(row=1, column=0, sticky="w", padx=5, pady=(0, 10))

        # Assignment selection
        tk.Label(selection_frame, text="Assign to", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg=FG_COLOR).grid(row=0, column=1, sticky="w", padx=20, pady=(0, 2))

        self.work_var = tk.StringVar()
        work_options = ["Hospital", "Farm", "Lab", "Defense", "Idle"]
        self.work_dropdown = ttk.Combobox(
            selection_frame, textvariable=self.work_var,
            values=work_options, state="readonly", width=20
        )
        self.work_dropdown.grid(row=1, column=1, sticky="w", padx=20, pady=(0, 10))

        ttk.Button(
            selection_frame,
            text="Assign Work",
            command=self.assign_work
        ).grid(row=2, column=0, columnspan=2, pady=10, sticky="ew")

        # Stats frame
        stats_frame = tk.LabelFrame(container, text="Survivor Stats",
                                    font=("Segoe UI", 14, "bold"), bg=BG_COLOR,
                                    fg=FG_COLOR, bd=2, relief="groove", labelanchor="n")
        stats_frame.pack(pady=30, fill="x", padx=10)

        stats = [
            ("Total Survivors", self.amount_of_survivors()),
            ("Engineers", self.amount_of_engineers()),
            ("Farmers", self.amount_of_Farmers()),
            ("Lab", self.amount_of_LabPpl()),
            ("Defense", self.amount_of_DefensePpl()),
            ("Idle", self.amount_of_uselessPpl()),
        ]

        self.stat_labels = {}
        for i, (label, value) in enumerate(stats):
            tk.Label(stats_frame, text=f"{label}: ", font=("Segoe UI", 12),
                     bg=BG_COLOR, fg="#aaa").grid(row=i, column=0, sticky="w", padx=10, pady=2)
            val_label = tk.Label(stats_frame, text=str(value), font=("Segoe UI", 12, "bold"),
                                 bg=BG_COLOR, fg=FG_COLOR)
            val_label.grid(row=i, column=1, sticky="e", padx=10, pady=2)
            self.stat_labels[label] = val_label

        ttk.Button(
            container,
            text="Back to Main",
            command=self.show_main_callback
        ).pack(pady=(30, 0), anchor="center")

    def assign_work(self):
        selected = self.survivor_var.get()
        new_role = self.work_var.get()

        if not selected or not new_role:
            return

        name = selected.split(" - ")[0]
        for survivor in self.survivor_list:
            if survivor.name == name:
                survivor.role = new_role
                break

        # Update dropdown label and stats
        self.survivor_dropdown['values'] = [f"{s.name} - {s.role}" for s in self.survivor_list]
        self.survivor_var.set(f"{name} - {new_role}")
        self.update_stats()
        messagebox.showinfo("Assignment", f"Assigned {name} to {new_role}")

    # --- Stat Helper Functions ---
    def amount_of_survivors(self):
        return len(self.survivor_list)

    def amount_of_engineers(self):
        return len([s for s in self.survivor_list if s.role == "Engineer"])

    def amount_of_Farmers(self):
        return len([s for s in self.survivor_list if s.role == "Farmer"])

    def amount_of_LabPpl(self):
        return len([s for s in self.survivor_list if s.role == "Lab"])

    def amount_of_DefensePpl(self):
        return len([s for s in self.survivor_list if s.role == "Defense"])

    def amount_of_uselessPpl(self):
        return len([s for s in self.survivor_list if s.role == "Idle"])

    def update_stats(self):
        self.stat_labels["Total Survivors"].config(text=str(self.amount_of_survivors()))
        self.stat_labels["Engineers"].config(text=str(self.amount_of_engineers()))
        self.stat_labels["Farmers"].config(text=str(self.amount_of_Farmers()))
        self.stat_labels["Lab"].config(text=str(self.amount_of_LabPpl()))
        self.stat_labels["Defense"].config(text=str(self.amount_of_DefensePpl()))
        self.stat_labels["Idle"].config(text=str(self.amount_of_uselessPpl()))
