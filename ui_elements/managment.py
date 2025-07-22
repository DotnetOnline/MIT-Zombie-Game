import tkinter as tk
from tkinter import ttk, messagebox
from config import BG_COLOR, FG_COLOR
from gameplay.survivors import Survivor
import re
import matplotlib
matplotlib.use('Agg')  #Agg for life
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class Managment(object):
    def __init__(self, root, main_frame, management_frame, show_main_callback):
        self.root = root
        self.main_frame = main_frame
        self.management_frame = management_frame
        self.show_main_callback = show_main_callback
        self.survivor_list = [
            Survivor("Alice", 'Doctor',"Idle", 8, 7, 3, 6, 4), #(name, preffered_role, role, medicine, morale, agriculture, technology, defense)
            Survivor("Bob", 'Farmer', "Idle", 4, 5, 9, 2, 3),
            Survivor("Charlie",'Engineer', "Idle", 5, 6, 4, 9, 5),
        ]

        # Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TButton", font=("Segoe UI", 12, "bold"), padding=8, background="#222", foreground=FG_COLOR)
        style.configure("TCombobox", font=("Segoe UI", 12), padding=4)
        style.map("TButton", background=[('active', '#444'), ('pressed', '#111')], foreground=[('active', FG_COLOR)])

        # Modernize and center the management UI
        container = tk.Frame(self.management_frame, bg=BG_COLOR, bd=0)
        container.pack(expand=True, fill=None, padx=0, pady=0)
        container.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(container, text="Survivor Management", font=("Segoe UI", 30, "bold"), bg=BG_COLOR, fg="#cb1e1e").pack(pady=(0, 30))

        # Use the full window for all content, no tight cards
        charts_frame = tk.Frame(container, bg=BG_COLOR)
        charts_frame.pack(fill="both", expand=True, pady=(0, 10))
        charts_frame.columnconfigure(0, weight=1)
        charts_frame.columnconfigure(1, weight=1)

        # Base Stats (left, now full height, no card)
        base_stats_frame = tk.Frame(charts_frame, bg=BG_COLOR)
        base_stats_frame.grid(row=0, column=0, sticky="nsew", padx=40, pady=10)
        tk.Label(base_stats_frame, text="Base Stats", font=("Segoe UI", 18, "bold"), bg=BG_COLOR, fg="#4ecdc4").pack(pady=(10, 4))
        base_stats_label_frame = tk.Frame(base_stats_frame, bg=BG_COLOR)
        base_stats_label_frame.pack(pady=(0, 8))
        self.base_stat_labels = {}
        for label, value in self.get_base_stats().items():
            stat_row = tk.Frame(base_stats_label_frame, bg=BG_COLOR)
            stat_row.pack(anchor="center", padx=2, pady=1)
            tk.Label(stat_row, text=f"{label}: ", font=("Segoe UI", 13, "bold"), bg=BG_COLOR, fg="#aaa").pack(side="left")
            lbl = tk.Label(stat_row, text=str(value), font=("Segoe UI", 13, "bold"), bg=BG_COLOR, fg="#fff")
            lbl.pack(side="left")
            self.base_stat_labels[label] = lbl
        self.base_radar_canvas = tk.Canvas(base_stats_frame, width=200, height=200, bg=BG_COLOR, highlightthickness=0)
        self.base_radar_canvas.pack(pady=(8, 2))
        self.draw_base_radar_chart()

        # Survivor Stats (right, now full height, no card)
        survivor_stats_frame = tk.Frame(charts_frame, bg=BG_COLOR)
        survivor_stats_frame.grid(row=0, column=1, sticky="nsew", padx=40, pady=10)
        tk.Label(survivor_stats_frame, text="Survivor Stats", font=("Segoe UI", 18, "bold"), bg=BG_COLOR, fg="#ff6f61").pack(pady=(10, 4))
        survivor_stats_label_frame = tk.Frame(survivor_stats_frame, bg=BG_COLOR)
        survivor_stats_label_frame.pack(pady=(0, 8))
        self.survivor_stat_labels = {}
        for label in ["Medicine", "Morale", "Agriculture", "Technology", "Defense"]:
            stat_row = tk.Frame(survivor_stats_label_frame, bg=BG_COLOR)
            stat_row.pack(anchor="center", padx=2, pady=1)
            tk.Label(stat_row, text=f"{label}: ", font=("Segoe UI", 13, "bold"), bg=BG_COLOR, fg="#aaa").pack(side="left")
            lbl = tk.Label(stat_row, text="-", font=("Segoe UI", 13, "bold"), bg=BG_COLOR, fg="#fff")
            lbl.pack(side="left")
            self.survivor_stat_labels[label] = lbl
        self.survivor_radar_canvas = tk.Canvas(survivor_stats_frame, width=200, height=200, bg=BG_COLOR, highlightthickness=0)
        self.survivor_radar_canvas.pack(pady=(8, 2))
        self.draw_survivor_radar_chart()

        # Dropdown + Assignment (below charts)
        selection_frame = tk.Frame(container, bg=BG_COLOR)
        selection_frame.pack(pady=8)
        tk.Label(selection_frame, text="Select Survivor", font=("Segoe UI", 12, "bold"), bg=BG_COLOR, fg="#fff").grid(row=0, column=0, sticky="w", padx=2, pady=(0, 1))
        self.survivor_var = tk.StringVar()
        self.survivor_dropdown = ttk.Combobox(selection_frame, textvariable=self.survivor_var, values=[], state="readonly", width=20, font=("Segoe UI", 10))
        self.survivor_dropdown.grid(row=1, column=0, sticky="w", padx=2, pady=(0, 5))
        self.survivor_dropdown.bind("<<ComboboxSelected>>", lambda e: self.draw_survivor_radar_chart())
        tk.Label(selection_frame, text="Assign to", font=("Segoe UI", 12, "bold"), bg=BG_COLOR, fg="#fff").grid(row=0, column=1, sticky="w", padx=8, pady=(0, 1))
        self.work_var = tk.StringVar()
        work_options = ["Clown School", "Farm", "Hospital", "Defense", "Idle"]
        self.work_dropdown = ttk.Combobox(selection_frame, textvariable=self.work_var, values=work_options, state="readonly", width=14, font=("Segoe UI", 10))
        self.work_dropdown.grid(row=1, column=1, sticky="w", padx=8, pady=(0, 5))
        ttk.Button(selection_frame, text="Assign Work", command=self.assign_work, style="TButton").grid(row=2, column=0, columnspan=2, pady=5, sticky="ew")
        self.update_survivor_dropdown()

        ttk.Button(container, text="Back to Main", command=self.show_main_callback, style="TButton").pack(pady=(10, 0), anchor="center")

    # Logic Functions    
    def update_survivor_dropdown(self):
        # Show: Name (PreferredRole) - CurrentRole
        self.survivor_names = [f"{s.name} ({s.preffered_role}) - {s.role}" for s in self.survivor_list]
        self.survivor_dropdown.config(values=self.survivor_names)
        # Redraw survivor radar chart on dropdown update
        if hasattr(self, 'draw_survivor_radar_chart'):
            self.draw_survivor_radar_chart()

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
        # Update survivor stat labels (for selected survivor)
        self.draw_survivor_radar_chart()

    def update_base_stats(self):
        for label, value in self.get_base_stats().items():
            if label in self.base_stat_labels:
                self.base_stat_labels[label].config(text=str(value))
        self.draw_base_radar_chart()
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

    def draw_base_radar_chart(self):
        stats = self.get_base_stats()
        labels = list(stats.keys())
        values = list(stats.values())
        self._draw_radar_chart(self.base_radar_canvas, values, labels, title="Base Stats", img_attr='_base_radar_img')
    def draw_survivor_radar_chart(self):
        # Get selected survivor, or first in list if none
        survivor = None
        if hasattr(self, 'survivor_var') and self.survivor_var.get():
            name = self.survivor_var.get().split(' (')[0]
            for s in self.survivor_list:
                if s.name == name:
                    survivor = s
                    break
        if survivor is None and self.survivor_list:
            survivor = self.survivor_list[0]
        if survivor:
            labels = ["Medicine", "Morale", "Agriculture", "Technology", "Defense"]
            values = [survivor.medicine, survivor.morale, survivor.agriculture, survivor.technology, survivor.defense]
            # Update stat labels
            for i, label in enumerate(labels):
                self.survivor_stat_labels[label].config(text=str(values[i]))
            self._draw_radar_chart(self.survivor_radar_canvas, values, labels, title=f"{survivor.name} Stats", img_attr='_survivor_radar_img')
        else:
            for label in ["Medicine", "Morale", "Agriculture", "Technology", "Defense"]:
                self.survivor_stat_labels[label].config(text="-")
            self.survivor_radar_canvas.delete("all")
    def _draw_radar_chart(self, canvas, values, labels, title="Stats", img_attr=None):
        # Radar chart logic
        N = len(labels)
        values = list(values)
        values += values[:1]  # close the loop
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
        angles += angles[:1]
        fig = plt.figure(figsize=(2.5,2.5), dpi=100)
        ax = fig.add_subplot(111, polar=True)
        ax.plot(angles, values, color='red', linewidth=2)
        ax.fill(angles, values, color='red', alpha=0.4)
        ax.set_xticks(angles[:-1])  # Only the original N angles
        ax.set_xticklabels(labels, fontsize=13)
        ax.set_yticklabels([])
        ax.set_title(title, fontsize=15, color='#fff', pad=20)
        ax.spines['polar'].set_color('#fff')
        ax.tick_params(colors='#fff')
        fig.patch.set_facecolor(BG_COLOR)
        ax.set_facecolor(BG_COLOR)
        # Remove previous chart
        for child in canvas.winfo_children():
            child.destroy()
        # Draw chart to canvas
        fig.tight_layout(pad=2.0)
        fig.canvas.draw()
        # Convert to image
        import io
        from PIL import Image, ImageTk
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', transparent=True)
        buf.seek(0)
        img = Image.open(buf)
        img = img.resize((canvas.winfo_width(), canvas.winfo_height()), Image.LANCZOS)
        if img_attr:
            setattr(self, img_attr, ImageTk.PhotoImage(img))
            tk_img = getattr(self, img_attr)
        else:
            tk_img = ImageTk.PhotoImage(img)
        canvas.delete("all")
        canvas.create_image(canvas.winfo_width()//2, canvas.winfo_height()//2, image=tk_img)
        plt.close(fig)
