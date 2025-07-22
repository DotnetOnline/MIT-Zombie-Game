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

        # Additional stats
        self.total_food_storage = 150
        self.technology_bar = 0
        self.checkpoint_count = 0
        
        # Daily stat accumulation system
        self.current_day = 1
        self.accumulated_stats = {
            "Medicine": 0,
            "Morale": 0,
            "Agriculture": 0,
            "Technology": 0,
            "Defense": 0
        }
        
        # Skill tree system
        self.unlocked_skills = set()
        self.skill_tree = self.create_skill_tree()
        
        # UI frames
        self.stats_frame = None
        self.skill_tree_frame = None
        self.survivor_actions_frame = None
        
        # Initialize UI
        self.create_ui()
        
    def create_skill_tree(self):
        """Define the skill tree with requirements and benefits"""
        return {
            # Medicine upgrades
            "basic_medicine": {
                "name": "Basic Medical Training",
                "requirements": {"Medicine": 10},
                "benefit": "0.5% less infection chance",
                "description": "Basic medical knowledge reduces infection risk"
            },
            "advanced_medicine": {
                "name": "Advanced Medical Care",
                "requirements": {"Medicine": 25},
                "benefit": "1% less infection chance",
                "description": "Advanced medical techniques"
            },
            "medical_expert": {
                "name": "Medical Expert",
                "requirements": {"Medicine": 50},
                "benefit": "2% less infection chance",
                "description": "Expert level medical care"
            },
            "master_medic": {
                "name": "Master Medic",
                "requirements": {"Medicine": 100},
                "benefit": "5% less infection chance",
                "description": "Master level medical expertise"
            },
            
            # Technology upgrades (10 skills)
            "basic_mechanics": {
                "name": "Basic Mechanics",
                "requirements": {"Technology": 10},
                "benefit": "Van uses 10% less fuel",
                "description": "Basic vehicle maintenance and efficiency"
            },
            "fuel_efficiency": {
                "name": "Fuel Efficiency Upgrade",
                "requirements": {"Technology": 20},
                "benefit": "Van uses 25% less fuel",
                "description": "Optimize engine for better fuel consumption"
            },
            "van_capacity_1": {
                "name": "Van Seating Upgrade",
                "requirements": {"Technology": 30},
                "benefit": "+2 van seats",
                "description": "Install additional seating in the van"
            },
            "fuel_tank_upgrade": {
                "name": "Extended Fuel Tank",
                "requirements": {"Technology": 40},
                "benefit": "+50% fuel tank capacity",
                "description": "Install larger fuel tank for longer trips"
            },
            "van_capacity_2": {
                "name": "Van Interior Redesign",
                "requirements": {"Technology": 50},
                "benefit": "+3 more van seats (total +5)",
                "description": "Redesign interior for maximum passenger capacity"
            },
            "solar_charging": {
                "name": "Solar Charging System",
                "requirements": {"Technology": 60},
                "benefit": "Van slowly regenerates fuel when parked",
                "description": "Solar panels provide auxiliary power"
            },
            "turbo_engine": {
                "name": "Turbo Engine Upgrade",
                "requirements": {"Technology": 80},
                "benefit": "Van moves 30% faster between locations",
                "description": "High-performance engine for faster travel"
            },
            "van_capacity_3": {
                "name": "Maximum Capacity Mod",
                "requirements": {"Technology": 100},
                "benefit": "+5 more van seats (total +10)",
                "description": "Ultimate van capacity modification"
            },
            "hybrid_system": {
                "name": "Hybrid Power System",
                "requirements": {"Technology": 120},
                "benefit": "Van uses 50% less fuel and moves faster",
                "description": "Combination electric-gas hybrid system"
            },
            "van_master": {
                "name": "Van Master Engineer",
                "requirements": {"Technology": 150},
                "benefit": "Van uses no fuel and carries unlimited passengers",
                "description": "Ultimate van engineering mastery"
            },
            
            # Agriculture upgrades
            "basic_farming": {
                "name": "Basic Farming",
                "requirements": {"Agriculture": 15},
                "benefit": "+20 food storage capacity",
                "description": "Improved food production"
            },
            "advanced_farming": {
                "name": "Advanced Agriculture",
                "requirements": {"Agriculture": 40},
                "benefit": "+50 food storage capacity",
                "description": "Advanced farming techniques"
            },
            "master_farmer": {
                "name": "Master Farmer",
                "requirements": {"Agriculture": 80},
                "benefit": "+100 food storage capacity",
                "description": "Master level agriculture"
            },
            
            # Defense upgrades
            "basic_defense": {
                "name": "Basic Defense",
                "requirements": {"Defense": 15},
                "benefit": "10% less zombie encounters",
                "description": "Basic defensive measures"
            },
            "fortification": {
                "name": "Base Fortification",
                "requirements": {"Defense": 35},
                "benefit": "20% less zombie encounters",
                "description": "Fortified defensive positions"
            },
            "defense_master": {
                "name": "Defense Master",
                "requirements": {"Defense": 70},
                "benefit": "35% less zombie encounters",
                "description": "Master defensive strategies"
            },
            
            # Morale upgrades
            "basic_morale": {
                "name": "Community Spirit",
                "requirements": {"Morale": 20},
                "benefit": "5% faster work completion",
                "description": "Improved community morale"
            },
            "high_morale": {
                "name": "High Morale",
                "requirements": {"Morale": 50},
                "benefit": "10% faster work completion",
                "description": "High community spirits"
            },
            "morale_master": {
                "name": "Morale Master",
                "requirements": {"Morale": 100},
                "benefit": "20% faster work completion",
                "description": "Exceptional community leadership"
            },
            
            # Combination upgrades
            "medtech": {
                "name": "Medical Technology",
                "requirements": {"Medicine": 30, "Technology": 30},
                "benefit": "Advanced medical equipment, 2% less infection",
                "description": "Combination of medical and tech expertise"
            },
            "tactical_medicine": {
                "name": "Tactical Medicine",
                "requirements": {"Medicine": 25, "Defense": 25},
                "benefit": "Field medic abilities, heal during combat",
                "description": "Combat medical training"
            },
            "sustainable_farming": {
                "name": "Sustainable Farming",
                "requirements": {"Agriculture": 30, "Technology": 20},
                "benefit": "+2 food per day, automated systems",
                "description": "Tech-enhanced agriculture"
            },
            
            # High-tier upgrades
            "legendary_leader": {
                "name": "Legendary Leader",
                "requirements": {"Medicine": 200, "Technology": 200, "Defense": 200, "Agriculture": 200, "Morale": 200},
                "benefit": "All bonuses +50%, legendary status",
                "description": "Ultimate leadership mastery"
            },
            "apocalypse_survivor": {
                "name": "Apocalypse Survivor",
                "requirements": {"Medicine": 500, "Technology": 500, "Defense": 500, "Agriculture": 500, "Morale": 500},
                "benefit": "Immunity to infections, unlimited resources",
                "description": "Master of survival in the apocalypse"
            },
            "civilization_rebuilder": {
                "name": "Civilization Rebuilder",
                "requirements": {"Medicine": 1000, "Technology": 1000, "Defense": 1000, "Agriculture": 1000, "Morale": 1000},
                "benefit": "Can rebuild civilization, ultimate victory",
                "description": "The power to rebuild the world"
            }
        }
    
    def create_ui(self):
        # Enhanced modern styling with muted colors matching the driving phase
        style = ttk.Style()
        style.theme_use('clam')
        
        # Base button style - muted colors
        style.configure("TButton", 
                       font=("Segoe UI", 11, "bold"), 
                       padding=(12, 8), 
                       background="#2c2c2c", 
                       foreground="#ffffff", 
                       borderwidth=1,
                       relief="flat")
        style.map("TButton", 
                 background=[('active', '#ff0000'), ('pressed', '#cc0000')], 
                 foreground=[('active', '#ffffff')])
        
        # Tab button styles - centered and muted
        style.configure("Tab.TButton", 
                       font=("Segoe UI", 13, "bold"), 
                       padding=(25, 15), 
                       background="#1a1a1a", 
                       foreground="#cccccc", 
                       borderwidth=1,
                       relief="flat")
        style.map("Tab.TButton", 
                 background=[('active', '#333333')], 
                 foreground=[('active', '#ffffff')])
        
        # Active tab style - red accent
        style.configure("ActiveTab.TButton", 
                       font=("Segoe UI", 13, "bold"), 
                       padding=(25, 15), 
                       background="#ff0000", 
                       foreground="#ffffff", 
                       borderwidth=0,
                       relief="flat")
        
        # Combobox style - muted
        style.configure("TCombobox", 
                       font=("Segoe UI", 10), 
                       padding=6, 
                       background="#2c2c2c", 
                       foreground="#ffffff")

        # Main container with proper sizing
        self.management_frame.configure(bg=BG_COLOR)
        
        # Create main container that fills the entire management frame
        self.main_container = tk.Frame(self.management_frame, bg=BG_COLOR)
        self.main_container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Header section - muted
        header_frame = tk.Frame(self.main_container, bg="#1a1a1a", height=80)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        tk.Label(header_frame, text="SURVIVOR MANAGEMENT SYSTEM", 
                font=("Segoe UI", 22, "bold"), bg="#1a1a1a", fg="#ffffff").pack(expand=True)
        
        # Tab navigation frame - centered and muted
        self.tab_frame = tk.Frame(self.main_container, bg="#0d0d0d", height=70)
        self.tab_frame.pack(fill="x", pady=(0, 20))
        self.tab_frame.pack_propagate(False)
        
        # Create tab buttons - centered
        self.tab_buttons = {}
        self.current_tab = "stats"
        
        # Center the tabs using a frame
        tab_container = tk.Frame(self.tab_frame, bg="#0d0d0d")
        tab_container.pack(expand=True)
        
        # Stats & Management tab
        self.tab_buttons["stats"] = ttk.Button(tab_container, text="Stats & Management", 
                                              command=lambda: self.switch_tab("stats"), 
                                              style="ActiveTab.TButton")
        self.tab_buttons["stats"].pack(side="left", padx=5)
        
        # Skill Tree tab
        self.tab_buttons["skills"] = ttk.Button(tab_container, text="Skill Tree", 
                                               command=lambda: self.switch_tab("skills"), 
                                               style="Tab.TButton")
        self.tab_buttons["skills"].pack(side="left", padx=5)
        
        # Survivor Actions tab
        self.tab_buttons["actions"] = ttk.Button(tab_container, text="Survivor Actions", 
                                                command=lambda: self.switch_tab("actions"), 
                                                style="Tab.TButton")
        self.tab_buttons["actions"].pack(side="left", padx=5)
        
        # Content frame for all pages
        self.content_frame = tk.Frame(self.main_container, bg=BG_COLOR)
        self.content_frame.pack(fill="both", expand=True)
        
        # Create all pages
        self.create_stats_page(self.content_frame)
        self.create_skill_tree_page(self.content_frame)
        self.create_survivor_actions_page(self.content_frame)
        
        # Back button at the bottom - muted
        back_frame = tk.Frame(self.main_container, bg="#2c2c2c", height=50)
        back_frame.pack(fill="x", pady=(20, 0))
        back_frame.pack_propagate(False)
        ttk.Button(back_frame, text="Back to Main Menu", 
                  command=self.show_main_callback, style="TButton").pack(expand=True, pady=12)
        
        # Show stats page by default
        self.switch_tab("stats")
    
    def switch_tab(self, tab_name):
        """Switch between tabs and update button styles"""
        # Update current tab
        self.current_tab = tab_name
        
        # Update button styles
        for name, button in self.tab_buttons.items():
            if name == tab_name:
                button.configure(style="ActiveTab.TButton")
            else:
                button.configure(style="Tab.TButton")
        
        # Hide all pages
        if hasattr(self, 'stats_frame') and self.stats_frame:
            self.stats_frame.pack_forget()
        if hasattr(self, 'skill_tree_frame') and self.skill_tree_frame:
            self.skill_tree_frame.pack_forget()
        if hasattr(self, 'survivor_actions_frame') and self.survivor_actions_frame:
            self.survivor_actions_frame.pack_forget()
        
        # Show selected page
        if tab_name == "stats":
            self.show_stats_page()
        elif tab_name == "skills":
            self.show_skill_tree_page()
        elif tab_name == "actions":
            self.show_survivor_actions_page()
    
    def create_stats_page(self, parent):
        self.stats_frame = tk.Frame(parent, bg=BG_COLOR)
        
        # Create scrollable frame for stats page
        stats_canvas = tk.Canvas(self.stats_frame, bg=BG_COLOR, highlightthickness=0)
        stats_scrollbar = ttk.Scrollbar(self.stats_frame, orient="vertical", command=stats_canvas.yview)
        self.stats_scrollable_frame = tk.Frame(stats_canvas, bg=BG_COLOR)
        
        self.stats_scrollable_frame.bind(
            "<Configure>",
            lambda e: stats_canvas.configure(scrollregion=stats_canvas.bbox("all"))
        )
        
        stats_canvas.create_window((0, 0), window=self.stats_scrollable_frame, anchor="nw")
        stats_canvas.configure(yscrollcommand=stats_scrollbar.set)
        
        # Base resources section - centered
        resources_frame = tk.Frame(self.stats_scrollable_frame, bg="#1a1a1a", relief="raised", bd=2)
        resources_frame.pack(fill="x", pady=(0, 15))
        
        tk.Label(resources_frame, text="BASE RESOURCES", font=("Segoe UI", 16, "bold"), 
                bg="#1a1a1a", fg="#ffffff").pack(pady=(15, 10))
        
        # Resource grid - centered with subtle color tints
        resource_grid = tk.Frame(resources_frame, bg="#1a1a1a")
        resource_grid.pack(pady=(0, 15))
        
        # Center the resource grid
        resource_grid.grid_columnconfigure(0, weight=1)
        resource_grid.grid_columnconfigure(1, weight=1)
        resource_grid.grid_columnconfigure(2, weight=1)
        resource_grid.grid_columnconfigure(3, weight=1)
        
        # Food storage - dark green tint
        food_card = tk.Frame(resource_grid, bg="#1a2e1a", relief="raised", bd=1)
        food_card.grid(row=0, column=0, padx=8, pady=5, ipadx=20, ipady=15)
        tk.Label(food_card, text="FOOD", font=("Segoe UI", 12, "bold"), bg="#1a2e1a", fg="#ffffff").pack()
        tk.Label(food_card, text="Storage", font=("Segoe UI", 10), bg="#1a2e1a", fg="#cccccc").pack()
        self.food_label = tk.Label(food_card, text=str(self.total_food_storage), 
                                  font=("Segoe UI", 16, "bold"), bg="#1a2e1a", fg="#ffffff")
        self.food_label.pack(pady=5)
        
        # Technology bar - dark blue tint
        tech_card = tk.Frame(resource_grid, bg="#1a1a2e", relief="raised", bd=1)
        tech_card.grid(row=0, column=1, padx=8, pady=5, ipadx=20, ipady=15)
        tk.Label(tech_card, text="TECH", font=("Segoe UI", 12, "bold"), bg="#1a1a2e", fg="#ffffff").pack()
        tk.Label(tech_card, text="Progress", font=("Segoe UI", 10), bg="#1a1a2e", fg="#cccccc").pack()
        self.tech_bar_label = tk.Label(tech_card, text=str(self.technology_bar), 
                                      font=("Segoe UI", 16, "bold"), bg="#1a1a2e", fg="#ffffff")
        self.tech_bar_label.pack(pady=5)
        
        # Checkpoint counter - dark yellow tint
        checkpoint_card = tk.Frame(resource_grid, bg="#2e2e1a", relief="raised", bd=1)
        checkpoint_card.grid(row=0, column=2, padx=8, pady=5, ipadx=20, ipady=15)
        tk.Label(checkpoint_card, text="GOALS", font=("Segoe UI", 12, "bold"), bg="#2e2e1a", fg="#ffffff").pack()
        tk.Label(checkpoint_card, text="Reached", font=("Segoe UI", 10), bg="#2e2e1a", fg="#cccccc").pack()
        self.checkpoint_label = tk.Label(checkpoint_card, text=str(self.checkpoint_count), 
                                        font=("Segoe UI", 16, "bold"), bg="#2e2e1a", fg="#ffffff")
        self.checkpoint_label.pack(pady=5)
        
        # Day counter - dark purple tint
        day_card = tk.Frame(resource_grid, bg="#2e1a2e", relief="raised", bd=1)
        day_card.grid(row=0, column=3, padx=8, pady=5, ipadx=20, ipady=15)
        tk.Label(day_card, text="DAY", font=("Segoe UI", 12, "bold"), bg="#2e1a2e", fg="#ffffff").pack()
        tk.Label(day_card, text="Current", font=("Segoe UI", 10), bg="#2e1a2e", fg="#cccccc").pack()
        self.day_label = tk.Label(day_card, text=str(self.current_day), 
                                 font=("Segoe UI", 16, "bold"), bg="#2e1a2e", fg="#ffffff")
        self.day_label.pack(pady=5)
        
        # Main content container - properly centered
        main_content = tk.Frame(self.stats_scrollable_frame, bg=BG_COLOR)
        main_content.pack(expand=True, fill="both", pady=10)
        
        # Create a centered container
        centered_container = tk.Frame(main_content, bg=BG_COLOR)
        centered_container.pack(expand=True, fill="both")
        
        # Top row - Resource cards and charts side by side
        top_row = tk.Frame(centered_container, bg=BG_COLOR)
        top_row.pack(expand=True, fill="both", pady=(0, 15))
        
        # Left column - Charts
        charts_column = tk.Frame(top_row, bg=BG_COLOR)
        charts_column.pack(side="left", fill="both", expand=True, padx=(0, 15))
        
        # Base and Survivor stats side by side (compact, visually appealing)
        stats_row = tk.Frame(charts_column, bg=BG_COLOR)
        stats_row.pack(fill="x", pady=(0, 10))

        # --- Base stats box ---
        base_stats_frame = tk.Frame(stats_row, bg="#232323", relief="ridge", bd=2, highlightbackground="#444", highlightthickness=1)
        base_stats_frame.pack(side="left", fill="both", expand=True, padx=(0, 12), pady=8)
        
        tk.Label(base_stats_frame, text="CURRENT WORKERS", font=("Segoe UI", 14, "bold"), bg="#232323", fg="#f0f0f0", pady=8).pack()
        
        # Radar chart for base stats
        self.base_radar_canvas = tk.Canvas(base_stats_frame, width=360, height=360, bg="#232323", highlightthickness=0)
        self.base_radar_canvas.pack(pady=(0, 5))
        
        # Centered stat grid
        base_stats_grid = tk.Frame(base_stats_frame, bg="#232323")
        base_stats_grid.pack(expand=True)
        base_stats = list(self.get_base_stats().items())
        self.base_stat_labels = {}
        for i, (label, value) in enumerate(base_stats):
            row = i // 2
            col = i % 2
            stat_cell = tk.Frame(base_stats_grid, bg="#232323")
            stat_cell.grid(row=row, column=col, padx=30, pady=8)
            tk.Label(stat_cell, text=f"{label}", font=("Segoe UI", 11, "bold"), bg="#232323", fg="#bbbbbb").pack()
            lbl = tk.Label(stat_cell, text=str(value), font=("Segoe UI", 20, "bold"), bg="#232323", fg="#ffffff")
            lbl.pack()
            self.base_stat_labels[label] = lbl
        self.draw_base_radar_chart()

        # --- Survivor stats box ---
        survivor_stats_frame = tk.Frame(stats_row, bg="#232323", relief="ridge", bd=2, highlightbackground="#444", highlightthickness=1)
        survivor_stats_frame.pack(side="right", fill="both", expand=True, padx=(12, 0), pady=8)
        
        tk.Label(survivor_stats_frame, text="SURVIVOR STATS", font=("Segoe UI", 14, "bold"), bg="#232323", fg="#ff4444", pady=8).pack()
        
        # Radar chart for survivor stats
        self.survivor_radar_canvas = tk.Canvas(survivor_stats_frame, width=360, height=360, bg="#232323", highlightthickness=0)
        self.survivor_radar_canvas.pack(pady=(0, 5))
        
        survivor_stats_grid = tk.Frame(survivor_stats_frame, bg="#232323")
        survivor_stats_grid.pack(expand=True)
        survivor_labels = ["Medicine", "Morale", "Agriculture", "Technology", "Defense"]
        self.survivor_stat_labels = {}
        for i, label in enumerate(survivor_labels):
            row = i // 2
            col = i % 2
            stat_cell = tk.Frame(survivor_stats_grid, bg="#232323")
            stat_cell.grid(row=row, column=col, padx=30, pady=8)
            tk.Label(stat_cell, text=f"{label}", font=("Segoe UI", 11, "bold"), bg="#232323", fg="#bbbbbb").pack()
            lbl = tk.Label(stat_cell, text="-", font=("Segoe UI", 20, "bold"), bg="#232323", fg="#ffffff")
            lbl.pack()
            self.survivor_stat_labels[label] = lbl
        self.draw_survivor_radar_chart()

        # Assignment control section - full width below charts
        assignment_frame = tk.Frame(charts_column, bg="#1a1a1a", relief="raised", bd=2)
        assignment_frame.pack(fill="x", pady=(10, 0))
        
        tk.Label(assignment_frame, text="ASSIGNMENT CONTROL", font=("Segoe UI", 16, "bold"), 
                bg="#1a1a1a", fg="#ffffff").pack(pady=(20, 15))
        
        # Assignment controls in horizontal layout - centered
        controls_container = tk.Frame(assignment_frame, bg="#1a1a1a")
        controls_container.pack(expand=True, padx=30, pady=(0, 20))
        
        # Create centered controls layout
        controls_inner = tk.Frame(controls_container, bg="#1a1a1a")
        controls_inner.pack(expand=True)
        
        # Survivor selection
        survivor_frame = tk.Frame(controls_inner, bg="#1a1a1a")
        survivor_frame.pack(side="left", padx=(0, 15))
        tk.Label(survivor_frame, text="Select Survivor:", font=("Segoe UI", 12, "bold"), bg="#1a1a1a", fg="#cccccc").pack(anchor="w", pady=(0, 5))
        self.survivor_var = tk.StringVar()
        self.survivor_dropdown = ttk.Combobox(survivor_frame, textvariable=self.survivor_var, 
                                             values=[], state="readonly", font=("Segoe UI", 11), width=20)
        self.survivor_dropdown.pack()
        self.survivor_dropdown.bind("<<ComboboxSelected>>", lambda e: self.draw_survivor_radar_chart())
        
        # Role selection
        role_frame = tk.Frame(controls_inner, bg="#1a1a1a")
        role_frame.pack(side="left", padx=(15, 15))
        tk.Label(role_frame, text="Assign to Role:", font=("Segoe UI", 12, "bold"), bg="#1a1a1a", fg="#cccccc").pack(anchor="w", pady=(0, 5))
        self.work_var = tk.StringVar()
        work_options = ["Clown School", "Farm", "Hospital", "Defense", "Idle"]
        self.work_dropdown = ttk.Combobox(role_frame, textvariable=self.work_var, 
                                         values=work_options, state="readonly", font=("Segoe UI", 11), width=18)
        self.work_dropdown.pack()
        
        # Assign button
        assign_frame = tk.Frame(controls_inner, bg="#1a1a1a")
        assign_frame.pack(side="left", padx=(15, 0))
        tk.Label(assign_frame, text=" ", font=("Segoe UI", 12), bg="#1a1a1a").pack(pady=(0, 5))  # Spacer
        ttk.Button(assign_frame, text="Assign Work", command=self.assign_work, style="TButton").pack(ipady=8, ipadx=10)
        # Auto Assign Roles button
        ttk.Button(assign_frame, text="Auto Assign Roles", command=self.auto_assign_roles, style="TButton").pack(ipady=6, ipadx=8, pady=(10,0))

    def auto_assign_roles(self):
        for survivor in self.survivor_list:
            survivor.role = survivor.preffered_role
        self.update_stats()
        self.update_base_stats()
        self.create_survivor_action_widgets()

    def create_survivor_actions_page(self, parent):
        self.survivor_actions_frame = tk.Frame(parent, bg=BG_COLOR)
        
        # Header - centered
        header_frame = tk.Frame(self.survivor_actions_frame, bg="#1a1a1a", height=70)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        tk.Label(header_frame, text="MANAGE SURVIVORS", font=("Segoe UI", 18, "bold"), 
                bg="#1a1a1a", fg="#ffffff").pack(expand=True)
        
        # Survivor list with actions - centered
        survivors_canvas = tk.Canvas(self.survivor_actions_frame, bg="#0d0d0d", highlightthickness=0)
        survivors_scrollbar = ttk.Scrollbar(self.survivor_actions_frame, orient="vertical", command=survivors_canvas.yview)
        self.survivors_scrollable_frame = tk.Frame(survivors_canvas, bg="#0d0d0d")
        
        self.survivors_scrollable_frame.bind(
            "<Configure>",
            lambda e: survivors_canvas.configure(scrollregion=survivors_canvas.bbox("all"))
        )
        
        survivors_canvas.create_window((0, 0), window=self.survivors_scrollable_frame, anchor="nw")
        survivors_canvas.configure(yscrollcommand=survivors_scrollbar.set)
        
        survivors_canvas.pack(side="left", fill="both", expand=True, padx=15, pady=15)
        survivors_scrollbar.pack(side="right", fill="y", pady=15)
        
        self.create_survivor_action_widgets()
    
    def create_survivor_action_widgets(self):
        # Clear existing widgets
        for widget in self.survivors_scrollable_frame.winfo_children():
            widget.destroy()
        # Display survivors in a grid (side by side, wrapping)
        columns = 3
        for i, survivor in enumerate(self.survivor_list):
            row = i // columns
            col = i % columns
            survivor_frame = tk.Frame(self.survivors_scrollable_frame, bg="#1a1a1a", relief="raised", bd=2)
            survivor_frame.grid(row=row, column=col, padx=15, pady=8, sticky="n")
            info_frame = tk.Frame(survivor_frame, bg="#1a1a1a")
            info_frame.pack(side="top", fill="both", expand=True, padx=20, pady=15)
            info_container = tk.Frame(info_frame, bg="#1a1a1a")
            info_container.pack(expand=True, fill="both")
            tk.Label(info_container, text=f"{survivor.name} ({survivor.preffered_role})", 
                    font=("Segoe UI", 14, "bold"), bg="#1a1a1a", fg="#ffffff").pack(anchor="w", pady=2)
            tk.Label(info_container, text=f"Currently: {survivor.role}", 
                    font=("Segoe UI", 11), bg="#1a1a1a", fg="#cccccc").pack(anchor="w", pady=2)
            tk.Label(info_container, text=f"Stats: Med:{survivor.medicine} Mor:{survivor.morale} Agr:{survivor.agriculture} Tech:{survivor.technology} Def:{survivor.defense}", 
                    font=("Segoe UI", 10), bg="#1a1a1a", fg="#999999").pack(anchor="w", pady=2)
            actions_frame = tk.Frame(survivor_frame, bg="#1a1a1a")
            actions_frame.pack(side="bottom", padx=20, pady=15)
            ttk.Button(actions_frame, text="Feed Survivor", 
                      command=lambda s=survivor: self.feed_survivor(s), style="TButton").pack(pady=4)
            ttk.Button(actions_frame, text="Kick Out", 
                      command=lambda s=survivor: self.kick_survivor(s), style="TButton").pack(pady=4)

    def feed_survivor(self, survivor):
        if self.total_food_storage >= 10:
            self.total_food_storage -= 10
            self.food_label.config(text=str(self.total_food_storage))
            # Add health/morale boost (simulate by increasing morale)
            survivor.morale += 2
            if survivor.morale > 20:  # Cap at reasonable level
                survivor.morale = 20
            messagebox.showinfo("Fed Survivor", f"Fed {survivor.name}! Used 10 food. {survivor.name}'s morale increased by 2.")
            self.create_survivor_action_widgets()  # Refresh display
            self.update_base_stats()  # Update charts if on stats page
        else:
            messagebox.showwarning("Not Enough Food", "You need at least 10 food to feed a survivor!")
    
    def kick_survivor(self, survivor):
        result = messagebox.askyesno("Kick Survivor", f"Are you sure you want to kick {survivor.name} out of the base? This action cannot be undone!")
        if result:
            self.survivor_list.remove(survivor)
            messagebox.showinfo("Survivor Kicked", f"{survivor.name} has been kicked out of the base.")
            self.create_survivor_action_widgets()  # Refresh display
            self.update_survivor_dropdown()  # Update dropdown
            self.update_base_stats()  # Update charts
    
    def show_stats_page(self):
        if hasattr(self, 'survivor_actions_frame') and self.survivor_actions_frame:
            self.survivor_actions_frame.pack_forget()
        if hasattr(self, 'skill_tree_frame') and self.skill_tree_frame:
            self.skill_tree_frame.pack_forget()
        if hasattr(self, 'stats_frame') and self.stats_frame:
            self.stats_frame.pack(fill="both", expand=True)
    
    def show_skill_tree_page(self):
        if hasattr(self, 'survivor_actions_frame') and self.survivor_actions_frame:
            self.survivor_actions_frame.pack_forget()
        if hasattr(self, 'stats_frame') and self.stats_frame:
            self.stats_frame.pack_forget()
        if hasattr(self, 'skill_tree_frame') and self.skill_tree_frame:
            self.skill_tree_frame.pack(fill="both", expand=True)
        self.update_skill_tree_display()
    
    def show_survivor_actions_page(self):
        if hasattr(self, 'stats_frame') and self.stats_frame:
            self.stats_frame.pack_forget()
        if hasattr(self, 'skill_tree_frame') and self.skill_tree_frame:
            self.skill_tree_frame.pack_forget()
        if hasattr(self, 'survivor_actions_frame') and self.survivor_actions_frame:
            self.survivor_actions_frame.pack(fill="both", expand=True)
        self.create_survivor_action_widgets()  # Refresh when showing
    
    def simulate_checkpoint(self):
        """Simulate reaching a checkpoint for testing"""
        self.checkpoint_count += 1
        self.technology_bar += 5
        self.checkpoint_label.config(text=str(self.checkpoint_count))
        self.tech_bar_label.config(text=str(self.technology_bar))
        self.update_skill_tree_display()
        messagebox.showinfo("Checkpoint", f"Checkpoint reached! Technology bar increased to {self.technology_bar}")
    
    def add_food(self):
        """Add food for testing"""
        self.total_food_storage += 25
        self.food_label.config(text=str(self.total_food_storage))
        messagebox.showinfo("Food Added", f"Food storage increased to {self.total_food_storage}")
    
    def advance_day(self):
        """Advance to the next day and accumulate stats based on worker assignments"""
        self.current_day += 1
        
        # Calculate daily stat gains based on worker assignments
        daily_gains = {
            "Medicine": sum(1 for s in self.survivor_list if s.role == "Hospital"),
            "Morale": sum(1 for s in self.survivor_list if s.role == "Clown School"),
            "Agriculture": sum(1 for s in self.survivor_list if s.role == "Farm"),
            "Technology": sum(1 for s in self.survivor_list if s.role == "Lab"),
            "Defense": sum(1 for s in self.survivor_list if s.role == "Defense")
        }
        
        # Add individual survivor stats to the daily gains
        for survivor in self.survivor_list:
            if survivor.role == "Hospital":
                daily_gains["Medicine"] += survivor.medicine
            elif survivor.role == "Clown School":
                daily_gains["Morale"] += survivor.morale
            elif survivor.role == "Farm":
                daily_gains["Agriculture"] += survivor.agriculture
            elif survivor.role == "Lab":
                daily_gains["Technology"] += survivor.technology
            elif survivor.role == "Defense":
                daily_gains["Defense"] += survivor.defense
        
        # Accumulate the stats
        gain_text = []
        for stat, gain in daily_gains.items():
            if gain > 0:
                self.accumulated_stats[stat] += gain
                gain_text.append(f"{stat}: +{gain}")
        
        # Update UI labels
        self.day_label.config(text=str(self.current_day))
        for stat, value in self.accumulated_stats.items():
            self.accumulated_stat_labels[stat].config(text=str(value))
        
        # Update skill tree with new accumulated stats
        self.update_skill_tree_display()
        
        # Show daily gains message
        if gain_text:
            messagebox.showinfo("Day Advanced", f"Day {self.current_day}\n\nDaily Gains:\n" + "\n".join(gain_text) + f"\n\nTotal accumulated stats updated!")
        else:
            messagebox.showinfo("Day Advanced", f"Day {self.current_day}\n\nNo workers assigned - no stat gains today!")
    
    def update_skill_tree_display(self):
        for skill_id, widget in self.skill_widgets.items():
            skill = self.skill_tree[skill_id]
            requirements_met = all(self.accumulated_stats.get(stat, 0) >= req for stat, req in skill["requirements"].items())
            if skill_id in self.unlocked_skills or requirements_met:
                widget["status_label"].config(text="COMPLETE", fg="#00ff44", font=("Segoe UI", 11, "bold"))
                widget["frame"].config(bg=widget["category_color"], relief="raised")
                widget["name_label"].config(bg=widget["category_color"])
            else:
                widget["status_label"].config(text="LOCKED", fg="#666666", font=("Segoe UI", 11, "bold"))
                widget["frame"].config(bg="#0d0d0d", relief="sunken")
                widget["name_label"].config(bg="#0d0d0d")

    # Logic Functions    
    def update_survivor_dropdown(self):
        # Show: Name (PreferredRole) - CurrentRole
        self.survivor_names = [f"{s.name} ({s.preffered_role}) - {s.role}" for s in self.survivor_list]
        self.survivor_dropdown.config(values=self.survivor_names)
        # Redraw survivor radar chart on dropdown update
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
        self.update_survivor_dropdown()
        self.update_skill_tree_display()

    def update_base_stats(self):
        for label, value in self.get_base_stats().items():
            if label in self.base_stat_labels:
                self.base_stat_labels[label].config(text=str(value))
        self.draw_base_radar_chart()
        self.update_skill_tree_display()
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
        import numpy as np
        import matplotlib.pyplot as plt
        from PIL import Image, ImageTk
        import io
        N = len(labels)
        values = list(values)
        values += values[:1]  # close the loop
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
        angles += angles[:1]
        fig = plt.figure(figsize=(4.5,4.5), dpi=100)  # 3x previous size
        ax = fig.add_subplot(111, polar=True)
        ax.plot(angles, values, color='#ff4444', linewidth=2)
        ax.fill(angles, values, color='#ff4444', alpha=0.4)
        ax.set_xticks(angles[:-1])  # Only the original N angles
        ax.set_xticklabels(labels, fontsize=16, color='#f0f0f0')
        ax.set_yticklabels([])
        ax.set_title(title, fontsize=18, color='#f0f0f0', pad=18)
        ax.spines['polar'].set_color('#f0f0f0')
        ax.tick_params(colors='#f0f0f0')
        fig.patch.set_facecolor('#232323')
        ax.set_facecolor('#232323')
        fig.tight_layout(pad=1.0)
        fig.canvas.draw()
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', transparent=True)
        buf.seek(0)
        img = Image.open(buf)
        img = img.resize((360, 360), Image.LANCZOS)
        if img_attr:
            setattr(self, img_attr, ImageTk.PhotoImage(img))
            tk_img = getattr(self, img_attr)
        else:
            tk_img = ImageTk.PhotoImage(img)
        canvas.delete("all")
        canvas.create_image(180, 180, image=tk_img)
        plt.close(fig)
