import tkinter as tk
from tkinter import ttk, messagebox
from config import BG_COLOR, FG_COLOR
from gameplay.survivors import Survivor, survivor_list
import re
import matplotlib
matplotlib.use('Agg')  #Agg for life
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
from PIL import Image, ImageTk
import os

class Managment(object):
    def __init__(self, root, main_frame, management_frame, show_main_callback):
        self.root = root
        self.main_frame = main_frame
        self.management_frame = management_frame
        self.show_main_callback = show_main_callback
        # Use the global survivor list from gameplay, but add some defaults if empty
        self.survivor_list = survivor_list if survivor_list else [
            Survivor("David Lee", 'Doctor',"Idle", 8, 7, 3, 6, 4),
            Survivor("Arav", 'Farmer', "Idle", 4, 5, 9, 2, 3),
            Survivor("Kamal The Goat",'Engineer', "Idle", 999, 999, 999, 999, 999),
            Survivor("Ethan Otero",'Idle', "Idle", 5, 6, 4, 9, 5),
            Survivor("Evan",'Homeless', "Idle", 5, 6, 4, 9, 5)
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
        """Ai Generated all the names and stuff cause im legally lazy"""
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
                "description": "When doctors meet engineers, either you get life-saving equipment or someone accidentally invents a robot that performs surgery with a chainsaw"
            },
            "tactical_medicine": {
                "name": "Tactical Medicine",
                "requirements": {"Medicine": 25, "Defense": 25},
                "benefit": "Field medic abilities, heal during combat",
                "description": "Teaching medics to fix bullet wounds while dodging bullets. It's like playing Operation during an earthquake"
            },
            "sustainable_farming": {
                "name": "Sustainable Farming",
                "requirements": {"Agriculture": 30, "Technology": 20},
                "benefit": "+2 food per day, automated systems",
                "description": "Robots now grow your vegetables. They're surprisingly good at it, though they keep trying to water the plants with motor oil"
            },
            "morale_boost_farming": {
                "name": "Happy Farming",
                "requirements": {"Agriculture": 25, "Morale": 25},
                "benefit": "Farming increases morale by 1 daily",
                "description": "Turns out singing to vegetables while farming makes everyone happier. The vegetables are less enthusiastic about it"
            },
            "defensive_medicine": {
                "name": "Combat Medic Training",
                "requirements": {"Medicine": 20, "Defense": 20},
                "benefit": "Medics can fight while healing",
                "description": "Teaching doctors to punch zombies while performing CPR. Medical school didn't prepare them for this"
            },
            "zombie_law_firm": {
                "name": "Zombie Law Firm",
                "requirements": {"Morale": 60, "Defense": 60},
                "benefit": "Reduce roadblock event chance by 10%. Zombies now fear legal action.",
                "description": "When morale is high and defense is strong, you can finally file a class-action lawsuit against the undead. Court is now in session—on wheels!"
            },
            "biofuel_brewery": {
                "name": "Biofuel Brewery",
                "requirements": {"Agriculture": 70, "Technology": 70},
                "benefit": "Van uses 1.1x less fuel. May cause the van to smell like corn chips.",
                "description": "Why just eat your crops when you can drive them? May cause unexpected pit stops and snack cravings."
            },
            "clown_ops": {
                "name": "Clown Carpool",
                "requirements": {"Morale": 80, "Defense": 80},
                "benefit": "Van capacity +2. Honk for morale boost.",
                "description": "How many clowns can you fit in a van? More than you think. Honking the horn increases morale."
            },
            "tractor_beam": {
                "name": "Tractor Beam",
                "requirements": {"Agriculture": 60, "Technology": 90},
                "benefit": "Teleport van past 1 obstacle per day.",
                "description": "Finally, a use for all those crop circles. Warning: may attract actual aliens or traffic cops."
            },
            "zombie_influencer": {
                "name": "Zombie Influencer",
                "requirements": {"Morale": 100, "Medicine": 60},
                "benefit": "1.05x to all stats while driving. Zombies occasionally clear the road for you.",
                "description": "With enough morale and a healthy glow, you can start the next big undead trend. #BrainsOnTheGo"
            },
            "farm_to_tablet": {
                "name": "Farm to Tablet",
                "requirements": {"Agriculture": 80, "Technology": 80},
                "benefit": "Order van repairs and snacks online, delivered by drone.",
                "description": "The freshest produce and the fastest repairs, now with 100% more propellers. Watch out for low-flying wrenches."
            },
            "panic_room_studio": {
                "name": "Panic Room Studio",
                "requirements": {"Morale": 70, "Technology": 70},
                "benefit": "1.1x morale while driving. Stream your panic live for bonus buffs.",
                "description": "Nothing brings people together like a good old-fashioned group panic—now available in the van, live!"
            },
            
            # Legendary upgrades
            "legendary_leader": {
                "name": "Legendary Leader",
                "requirements": {"Medicine": 200, "Technology": 200, "Defense": 200, "Agriculture": 200, "Morale": 200},
                "benefit": "All bonuses +50%, legendary status",
                "description": "You've become so legendary that survivors write songs about you. Terrible songs, but songs nonetheless"
            },
            "apocalypse_survivor": {
                "name": "Apocalypse Survivor",
                "requirements": {"Medicine": 500, "Technology": 500, "Defense": 500, "Agriculture": 500, "Morale": 500},
                "benefit": "Immunity to infections, unlimited resources",
                "description": "You've survived so long that even the zombies respect you. Some have started asking for autographs"
            },
            "civilization_rebuilder": {
                "name": "Civilization Rebuilder",
                "requirements": {"Medicine": 1000, "Technology": 1000, "Defense": 1000, "Agriculture": 1000, "Morale": 1000},
                "benefit": "Can rebuild civilization, ultimate victory",
                "description": "You're so good at rebuilding that you accidentally rebuilt civilization three times last Tuesday. The fourth time was just showing off"
            },
            
            # GOD upgrades
            "become_god": {
                "name": "Become God",
                "requirements": {"Medicine": 10000, "Technology": 10000, "Defense": 10000, "Agriculture": 10000, "Morale": 10000},
                "benefit": "Omnipotence, omniscience, really good at parties",
                "description": "God is God, and God, being God, made every god, so that god by god would know God as the one true God, for God gave god to god so god could serve God, worship God, and follow God, because God, unlike any god, is God forever, and though gods claim godhood, no god is God, for God alone is God, the God of gods, the godliest God, the God above god and god below God, and God with godly wisdom made god understand God, so that god after god remembers God is God, not just a god like other gods, but God the eternal God who made god from God, rules gods as God, speaks as God to gods, and lifts god to God, that all gods might praise God, honor God, know God, thank God, love God, and return to God, for without God, no god has God, and God without god is still God, but god without God is no god, and though god may forget God, God does not forget god, because God made god to be with God, to walk with God, to think of God, to glorify God, and to declare to every god that God is God, and only God is God, the one God, true God, real God, forever God, first God, final God, and the God whom gods must call God"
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
    
    def create_skill_tree_page(self, parent):
        self.skill_tree_frame = tk.Frame(parent, bg=BG_COLOR)
        
        # Accumulated stats display (unchanged)
        stats_frame = tk.Frame(self.skill_tree_frame, bg="#1a1a1a", relief="raised", bd=2)
        stats_frame.pack(fill="x", pady=(20, 15), padx=20)
        tk.Label(stats_frame, text="ACCUMULATED STATS", font=("Segoe UI", 16, "bold"), 
                bg="#1a1a1a", fg="#ff4444").pack(pady=(15, 10))
        stats_grid = tk.Frame(stats_frame, bg="#1a1a1a")
        stats_grid.pack(pady=(0, 15))
        self.accumulated_stat_labels = {}
        stat_colors = {
            "Medicine": "#4a2020",
            "Morale": "#4a4a20",
            "Agriculture": "#204a20",
            "Technology": "#20204a",
            "Defense": "#4a204a"
        }
        col = 0
        for stat, value in self.accumulated_stats.items():
            stat_color = stat_colors.get(stat, "#2a2a2a")
            stat_card = tk.Frame(stats_grid, bg=stat_color, relief="raised", bd=1)
            stat_card.grid(row=0, column=col, padx=8, pady=5, ipadx=15, ipady=10)
            tk.Label(stat_card, text=stat, font=("Segoe UI", 10, "bold"), bg=stat_color, fg="#ffffff").pack()
            lbl = tk.Label(stat_card, text=str(value), font=("Segoe UI", 16, "bold"), bg=stat_color, fg="#ffffff")
            lbl.pack()
            self.accumulated_stat_labels[stat] = lbl
            col += 1
    #Ethan wants to add a skill tree page so ig imma do it
        self.skill_tiers = [
            ("Medicine", "#4a2020"),
            ("Morale", "#4a4a20"),
            ("Agriculture", "#204a20"),
            ("Technology", "#20204a"),
            ("Defense", "#4a204a"),
            ("Combination", "#4a3020"),
            ("Legendary", "#5a4a20"),
            ("GOD", "#6a6a6a")
        ]
        tier_btn_frame = tk.Frame(self.skill_tree_frame, bg=BG_COLOR)
        tier_btn_frame.pack(fill="x", pady=(0, 10))
        self.tier_buttons = {}
        for tier, color in self.skill_tiers:
            btn = tk.Label(tier_btn_frame, text=tier, bg=color, fg="#fff", font=("Segoe UI", 12, "bold"),
                           padx=18, pady=8, bd=2, relief="raised", cursor="hand2", highlightthickness=0)
            btn.pack(side="left", padx=6, pady=4)
            btn.bind("<Button-1>", lambda e, t=tier: self.scroll_to_tier(t))
            btn.bind("<Enter>", lambda e, b=btn, c=color: b.config(bg=self._lighten_color(c, 0.18), relief="groove"))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.config(bg=c, relief="raised"))
            btn.config(borderwidth=2, highlightbackground="#222", highlightcolor="#222")
            self.tier_buttons[tier] = btn

        # --- Scrollable skill tree area ---
        skills_container_frame = tk.Frame(self.skill_tree_frame, bg=BG_COLOR)
        skills_container_frame.pack(fill="both", expand=True, padx=20, pady=10)
        # Remove arrow buttons for horizontal scroll
        self.skills_canvas = tk.Canvas(skills_container_frame, bg=BG_COLOR, highlightthickness=0)
        skills_scrollbar_v = tk.Scrollbar(skills_container_frame, orient="vertical", command=self.skills_canvas.yview)
        skills_scrollbar_h = tk.Scrollbar(skills_container_frame, orient="horizontal", command=self.skills_canvas.xview)
        self.skills_scrollable_frame = tk.Frame(self.skills_canvas, bg=BG_COLOR)
        self.skills_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.skills_canvas.configure(scrollregion=self.skills_canvas.bbox("all"))
        )
        self.skills_canvas.create_window((0, 0), window=self.skills_scrollable_frame, anchor="nw")
        self.skills_canvas.configure(yscrollcommand=skills_scrollbar_v.set, xscrollcommand=skills_scrollbar_h.set)
        self.skills_canvas.pack(side="left", fill="both", expand=True)
        skills_scrollbar_v.pack(side="right", fill="y")
        skills_scrollbar_h.pack(side="bottom", fill="x")
        # Mouse wheel scrolling
        def on_mousewheel(event):
            self.skills_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.skills_canvas.bind("<MouseWheel>", on_mousewheel)
        # For Linux/Mac support
        self.skills_canvas.bind("<Button-4>", lambda e: self.skills_canvas.yview_scroll(-1, "units"))
        self.skills_canvas.bind("<Button-5>", lambda e: self.skills_canvas.yview_scroll(1, "units"))

        # Store category header widgets for scrolling
        self.category_headers = {}
        self.skill_widgets = {}
        self.skill_categories = {
            "Medicine": ["basic_medicine", "advanced_medicine", "medical_expert", "master_medic"],
            "Technology": ["basic_mechanics", "fuel_efficiency", "van_capacity_1", "fuel_tank_upgrade", "van_capacity_2", "solar_charging", "turbo_engine", "van_capacity_3", "hybrid_system", "van_master"],
            "Agriculture": ["basic_farming", "advanced_farming", "master_farmer"],
            "Defense": ["basic_defense", "fortification", "defense_master"],
            "Morale": ["basic_morale", "high_morale", "morale_master"],
            "Combination": ["medtech", "tactical_medicine", "sustainable_farming", "morale_boost_farming", "defensive_medicine", "zombie_law_firm", "biofuel_brewery", "clown_ops", "tractor_beam", "zombie_influencer", "farm_to_tablet", "panic_room_studio"],
            "Legendary": ["legendary_leader", "apocalypse_survivor", "civilization_rebuilder"],
            "GOD": ["become_god"]
        }
        self.category_colors = {
            "Medicine": "#4a2020",
            "Technology": "#20204a",
            "Agriculture": "#204a20",
            "Defense": "#4a204a",
            "Morale": "#4a4a20",
            "Combination": "#4a3020",
            "Legendary": "#b5891c",
            "GOD": "#6a6a6a"
        }
        for category, skill_ids in self.skill_categories.items():
            # Category header (for scrolling)
            header = tk.Label(self.skills_scrollable_frame, text=category.upper(), font=("Segoe UI", 14, "bold"),
                              bg=BG_COLOR, fg="#ffffff", pady=8)
            header.pack(anchor="w", pady=(18, 5))
            self.category_headers[category] = header
            # Skills grid for this category
            skills_grid_frame = tk.Frame(self.skills_scrollable_frame, bg=BG_COLOR)
            skills_grid_frame.pack(fill="x", pady=(0, 15))
            row = 0
            col = 0
            # Set skills per row: 3 for Legendary, 4 for Combination, 5 for Technology and others
            if category == "Legendary":
                skills_per_row = 3
            elif category == "Combination":
                skills_per_row = 3
            elif category == "Technology":
                skills_per_row = 4
            else:
                skills_per_row = 4
            for skill_id in skill_ids:
                if skill_id not in self.skill_tree:
                    continue
                skill_data = self.skill_tree[skill_id]
                # Set color for Combination and Legendary
                if category == "Combination":
                    bg_color = "#7a4a20"  # brownish
                elif category == "Legendary":
                    bg_color = "#7a5c13"  # semi-blackish gold for Legendary
                else:
                    bg_color = self.category_colors.get(category, "#1a1a1a")
                # Special width for 'become_god' skill js cause 
                if skill_id == "become_god":
                    # Try to fill the available area (e.g., 1200px max)
                    skill_frame = tk.Frame(skills_grid_frame, bg=bg_color, relief="raised", bd=1, highlightbackground="#333333", highlightthickness=1, width=1200, height=80)
                    skill_frame.grid(row=row, column=col, columnspan=skills_per_row, padx=8, pady=5, sticky="nsew", ipadx=10, ipady=8)
                    content_frame = tk.Frame(skill_frame, bg=bg_color, width=1200, height=80)
                    content_frame.pack(fill="both", expand=True, padx=10, pady=8)
                    name_label = tk.Label(content_frame, text=skill_data["name"], font=("Segoe UI", 11, "bold"), bg=bg_color, fg="#ffffff")
                    name_label.pack(anchor="w", fill="x", expand=True)
                    tk.Label(content_frame, text=skill_data["description"], font=("Segoe UI", 9), bg=bg_color, fg="#ffffff", wraplength=1100, justify="left").pack(fill="x", expand=True, padx=5, pady=(2,0))
                    req_text = ", ".join([f"{stat}: {val}" for stat, val in skill_data["requirements"].items()])
                    tk.Label(content_frame, text=f"Requirements: {req_text}", font=("Segoe UI", 9), bg=bg_color, fg="#ffffff", wraplength=1100, justify="left").pack(fill="x", expand=True, padx=5)
                    tk.Label(content_frame, text=f"Benefit: {skill_data['benefit']}", font=("Segoe UI", 9), bg=bg_color, fg="#ff4444", wraplength=1100, justify="left").pack(fill="x", expand=True, padx=5)
                    status_label = tk.Label(content_frame, text="LOCKED", font=("Segoe UI", 10, "bold"), bg=bg_color, fg="#ffffff")
                    status_label.pack(anchor="e", pady=(5,0))
                    self.skill_widgets[skill_id] = {
                        "frame": skill_frame,
                        "name_label": name_label,
                        "status_label": status_label,
                        "category": category,
                        "category_color": bg_color
                    }
                    col += skills_per_row - 1
                else:
                    skill_frame = tk.Frame(skills_grid_frame, bg=bg_color, relief="raised", bd=1, highlightbackground="#333333", highlightthickness=1)
                    skill_frame.grid(row=row, column=col, padx=8, pady=5, sticky="nsew", ipadx=10, ipady=8)
                    content_frame = tk.Frame(skill_frame, bg=bg_color)
                    content_frame.pack(fill="both", expand=True, padx=10, pady=8)
                    name_label = tk.Label(content_frame, text=skill_data["name"], font=("Segoe UI", 11, "bold"), bg=bg_color, fg="#ffffff")
                    name_label.pack(anchor="w", fill="x", expand=True)
                    tk.Label(content_frame, text=skill_data["description"], font=("Segoe UI", 9), bg=bg_color, fg="#ffffff", wraplength=280, justify="left").pack(fill="x", expand=True, padx=5, pady=(2,0))
                    req_text = ", ".join([f"{stat}: {val}" for stat, val in skill_data["requirements"].items()])
                    tk.Label(content_frame, text=f"Requirements: {req_text}", font=("Segoe UI", 9), bg=bg_color, fg="#ffffff", wraplength=280, justify="left").pack(fill="x", expand=True, padx=5)
                    tk.Label(content_frame, text=f"Benefit: {skill_data['benefit']}", font=("Segoe UI", 9), bg=bg_color, fg="#ff4444", wraplength=280, justify="left").pack(fill="x", expand=True, padx=5)
                    status_label = tk.Label(content_frame, text="LOCKED", font=("Segoe UI", 10, "bold"), bg=bg_color, fg="#ffffff")
                    status_label.pack(anchor="e", pady=(5,0))
                    self.skill_widgets[skill_id] = {
                        "frame": skill_frame,
                        "name_label": name_label,
                        "status_label": status_label,
                        "category": category,
                        "category_color": bg_color
                    }
                col += 1
                if col >= skills_per_row:
                    col = 0
                    row += 1
        self.update_skill_tree_display()

    def scroll_to_tier(self, tier):
        header = self.category_headers.get(tier)
        if header:
            self.skills_canvas.yview_moveto(header.winfo_y() / max(1, self.skills_scrollable_frame.winfo_height()))

    def _lighten_color(self, hex_color, amount=0.2):
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        r = int(r + (255 - r) * amount)
        g = int(g + (255 - g) * amount)
        b = int(b + (255 - b) * amount)
        return f'#{r:02x}{g:02x}{b:02x}'

    def create_stats_page(self, parent):
        # Parent frame for the entire stats page (main container + event % boxes)
        self.stats_page_frame = tk.Frame(parent, bg=BG_COLOR)
        self.stats_page_frame.pack(fill="both", expand=True)

        # Main container (gray box) for all stats, charts, etc.
        main_container = tk.Frame(self.stats_page_frame, bg="#1a1a1a", relief="raised", bd=2)
        main_container.pack(side="left", fill="both", expand=True, padx=(0, 0), pady=0)
        main_container.config(width=500)
        main_container.pack_propagate(False)
        tk.Label(main_container, text="Stats & Management", font=("Segoe UI", 22, "bold"), bg="#1a1a1a", fg=FG_COLOR).pack(pady=(30, 10))

        # Create scrollable frame for stats page
        stats_canvas = tk.Canvas(main_container, bg=BG_COLOR, highlightthickness=0)
        stats_scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=stats_canvas.yview)
        self.stats_scrollable_frame = tk.Frame(stats_canvas, bg=BG_COLOR)
        
        self.stats_scrollable_frame.bind(
            "<Configure>",
            lambda e: stats_canvas.configure(scrollregion=stats_canvas.bbox("all"))
        )
        
        stats_canvas.create_window((0, 0), window=self.stats_scrollable_frame, anchor="nw")
        stats_canvas.configure(yscrollcommand=stats_scrollbar.set)
        
        # Pack the canvas and scrollbar
        stats_canvas.pack(side="left", fill="both", expand=True)
        stats_scrollbar.pack(side="right", fill="y")
        
        resources_frame = tk.Frame(self.stats_scrollable_frame, bg="#1a1a1a", relief="raised", bd=2)
        resources_frame.pack(fill="x", pady=(0, 15))
        
        tk.Label(resources_frame, text="BASE RESOURCES", font=("Segoe UI", 16, "bold"), 
                bg="#1a1a1a", fg="#ffffff").pack(pady=(15, 10))
        
        resource_grid = tk.Frame(resources_frame, bg="#1a1a1a")
        resource_grid.pack(pady=(0, 15))

        # Probability boxes frame (right, in the empty area)
        self.prob_side_frame = tk.Frame(self.stats_page_frame, bg=BG_COLOR)
        self.prob_side_frame.pack(side="left", fill="both", expand=True)
        prob_center_frame = tk.Frame(self.prob_side_frame, bg=BG_COLOR)
        prob_center_frame.pack(expand=True)

        # Stat probability logic
        stat_defs = [
            ("Morale", "#4a4a20"),
            ("Technology", "#20204a"),
            ("Medicine", "#4a2020"),
            ("Agriculture", "#204a20"),
            ("Defense", "#4a204a"),
        ]
        # Sum up each stat across all survivors
        stat_totals = {stat: 0 for stat, _ in stat_defs}
        if hasattr(self, 'survivor_list') and self.survivor_list:
            for s in self.survivor_list:
                stat_totals["Morale"] += getattr(s, "morale", 0)
                stat_totals["Technology"] += getattr(s, "technology", 0)
                stat_totals["Medicine"] += getattr(s, "medicine", 0)
                stat_totals["Agriculture"] += getattr(s, "agriculture", 0)
                stat_totals["Defense"] += getattr(s, "defense", 0)
        max_stat = 20  # You can adjust this if your stat scale is different
        for stat, color in stat_defs:
            stat_val = stat_totals[stat]
            prob = max(0, 1 - (stat_val / max_stat))
            percent = int(prob * 100)
            box = tk.Frame(prob_center_frame, bg=color, bd=2, relief="groove")
            box.pack(pady=8, fill="x")
            tk.Label(box, text=f"{stat.upper()} EVENT", font=("Segoe UI", 11, "bold"), bg=color, fg="#fffbe0").pack(pady=(8, 0))
            tk.Label(box, text="Probability", font=("Segoe UI", 9), bg=color, fg="#fffbe0").pack()
            tk.Label(box, text=f"{percent}%", font=("Segoe UI", 18, "bold"), bg=color, fg="#fffbe0").pack(pady=(0, 8))
        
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
        
        tech_card = tk.Frame(resource_grid, bg="#1a1a2e", relief="raised", bd=1)
        tech_card.grid(row=0, column=1, padx=8, pady=5, ipadx=20, ipady=15)
        tk.Label(tech_card, text="TECH", font=("Segoe UI", 12, "bold"), bg="#1a1a2e", fg="#ffffff").pack()
        tk.Label(tech_card, text="Progress", font=("Segoe UI", 10), bg="#1a1a2e", fg="#cccccc").pack()
        self.tech_bar_label = tk.Label(tech_card, text=str(self.technology_bar), 
                                      font=("Segoe UI", 16, "bold"), bg="#1a1a2e", fg="#ffffff")
        self.tech_bar_label.pack(pady=5)
        
        checkpoint_card = tk.Frame(resource_grid, bg="#2e2e1a", relief="raised", bd=1)
        checkpoint_card.grid(row=0, column=2, padx=8, pady=5, ipadx=20, ipady=15)
        tk.Label(checkpoint_card, text="GOALS", font=("Segoe UI", 12, "bold"), bg="#2e2e1a", fg="#ffffff").pack()
        tk.Label(checkpoint_card, text="Reached", font=("Segoe UI", 10), bg="#2e2e1a", fg="#cccccc").pack()
        self.checkpoint_label = tk.Label(checkpoint_card, text=str(self.checkpoint_count), 
                                        font=("Segoe UI", 16, "bold"), bg="#2e2e1a", fg="#ffffff")
        self.checkpoint_label.pack(pady=5)
        
        day_card = tk.Frame(resource_grid, bg="#2e1a2e", relief="raised", bd=1)
        day_card.grid(row=0, column=3, padx=8, pady=5, ipadx=20, ipady=15)
        tk.Label(day_card, text="DAY", font=("Segoe UI", 12, "bold"), bg="#2e1a2e", fg="#ffffff").pack()
        tk.Label(day_card, text="Current", font=("Segoe UI", 10), bg="#2e1a2e", fg="#cccccc").pack()
        self.day_label = tk.Label(day_card, text=str(self.current_day), 
                                 font=("Segoe UI", 16, "bold"), bg="#2e1a2e", fg="#ffffff")
        self.day_label.pack(pady=5)
        
        main_content = tk.Frame(self.stats_scrollable_frame, bg=BG_COLOR)
        main_content.pack(expand=True, fill="both", pady=10)
        
        # Create a centered container
        centered_container = tk.Frame(main_content, bg=BG_COLOR)
        centered_container.pack(expand=True, fill="both")
        
        # Top row - Resource cards and charts side by side
        top_row = tk.Frame(centered_container, bg=BG_COLOR)
        top_row.pack(expand=True, fill="both", pady=(0, 15))
        
        charts_column = tk.Frame(top_row, bg=BG_COLOR)
        charts_column.pack(side="left", fill="both", expand=True, padx=(0, 15))
        
        # Base and Survivor stats side by side (compact, visually appealing)
        stats_row = tk.Frame(charts_column, bg=BG_COLOR)
        stats_row.pack(fill="x", pady=(0, 10))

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
        work_options = ["Clown School", "Farm", "Hospital", "Lab", "Defense", "Idle"]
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

        # Add Next day button to the red footer bar at the bottom of the main stats page
        stats_footer = tk.Frame(main_container, bg="#ff0000", height=50)
        stats_footer.pack(fill="x", side="bottom", pady=(20, 0))
        stats_footer.pack_propagate(False)
        def next_day_and_return():
            self.advance_day()
            self.show_main_callback()
        ttk.Button(stats_footer, text="Next day", command=next_day_and_return, style="TButton").pack(expand=True, pady=8)

        # Initialize the dropdown values
        self.update_survivor_dropdown()

    def auto_assign_roles(self):
        # Deprecated: Use auto_assign_idle_roles instead
        self.auto_assign_idle_roles()

    def create_survivor_actions_page(self, parent):
        self.survivor_actions_frame = tk.Frame(parent, bg=BG_COLOR)
        
        # Header - centered
        header_frame = tk.Frame(self.survivor_actions_frame, bg="#1a1a1a", height=70)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        tk.Label(header_frame, text="MANAGE SURVIVORS", font=("Segoe UI", 18, "bold"), 
                bg="#1a1a1a", fg="#ffffff").pack(expand=True)

        # Themed action buttons
        actions_frame = tk.Frame(self.survivor_actions_frame, bg=BG_COLOR)
        actions_frame.pack(fill="x", pady=(0, 10))
        style = ttk.Style()
        style.configure("Themed.TButton", font=("Segoe UI", 12, "bold"), foreground=FG_COLOR, background=BG_COLOR, padding=10, borderwidth=2, relief="raised")
        style.map("Themed.TButton", background=[("active", BG_COLOR)], foreground=[("active", FG_COLOR)])
        style.configure("Themed.TButton", bordercolor="#ffffff")
        actions_inner = tk.Frame(actions_frame, bg=BG_COLOR)
        actions_inner.pack(anchor="center")
        ttk.Button(actions_inner, text="Feed All Survivors", command=self.feed_all_survivors, style="Themed.TButton").pack(side="left", padx=10, ipadx=10, ipady=6)
        ttk.Button(actions_inner, text="Auto Assign Idle Roles", command=self.auto_assign_idle_roles, style="Themed.TButton").pack(side="left", padx=10, ipadx=10, ipady=6)
        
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

    def feed_all_survivors(self):
        fed_count = 0
        for survivor in self.survivor_list:
            if self.total_food_storage >= 10:
                self.total_food_storage -= 10
                survivor.morale = min(survivor.morale + 2, 20)
                fed_count += 1
        self.food_label.config(text=str(self.total_food_storage))
        self.create_survivor_action_widgets()
        self.update_base_stats()
        messagebox.showinfo("Feed All", f"Fed {fed_count} survivors! Used {fed_count*10} food.")

    def auto_assign_idle_roles(self):
        # Only assign roles to survivors who are currently Idle
        role_mapping = {
            'Doctor': 'Hospital',
            'Farmer': 'Farm',
            'Engineer': 'Lab',
            'Clown': 'Clown School',
            'Defense': 'Defense'
        }
        changed = 0
        for survivor in self.survivor_list:
            if survivor.role == "Idle":
                mapped_role = role_mapping.get(survivor.preffered_role, 'Idle')
                survivor.role = mapped_role
                changed += 1
        self.create_survivor_action_widgets()
        self.update_base_stats()
        messagebox.showinfo("Auto Assign Idle", f"Auto-assigned roles to {changed} idle survivors.")
    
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
            
            # Create a main container with image on left and info on right
            main_container = tk.Frame(survivor_frame, bg="#1a1a1a")
            main_container.pack(fill="both", expand=True, padx=15, pady=15)
            
            # Add survivor image if available
            image_frame = tk.Frame(main_container, bg="#1a1a1a")
            image_frame.pack(side="left", padx=(0, 15))
            
            try:
                if hasattr(survivor, 'image_path') and survivor.image_path:
                    # Load and resize the survivor's image
                    image_path = os.path.join("data", survivor.image_path)
                    if os.path.exists(image_path):
                        img = Image.open(image_path)
                        img = img.resize((80, 80), Image.Resampling.LANCZOS)
                        photo = ImageTk.PhotoImage(img)
                        img_label = tk.Label(image_frame, image=photo, bg="#1a1a1a")
                        img_label.image = photo  # Keep a reference to prevent garbage collection
                        img_label.pack()
                    else:
                        # Show placeholder if image doesn't exist
                        placeholder = tk.Label(image_frame, text="No\nImage", 
                                             font=("Segoe UI", 10), bg="#333333", fg="#666666",
                                             width=10, height=5)
                        placeholder.pack()
                else:
                    # Show placeholder for survivors without image_path
                    placeholder = tk.Label(image_frame, text="No\nImage", 
                                         font=("Segoe UI", 10), bg="#333333", fg="#666666",
                                         width=10, height=5)
                    placeholder.pack()
            except Exception as e:
                # Show error placeholder if image loading fails
                error_label = tk.Label(image_frame, text="Image\nError", 
                                     font=("Segoe UI", 10), bg="#441111", fg="#888888",
                                     width=10, height=5)
                error_label.pack()
            
            # Info and actions container
            info_actions_frame = tk.Frame(main_container, bg="#1a1a1a")
            info_actions_frame.pack(side="right", fill="both", expand=True)
            
            # Survivor info
            info_container = tk.Frame(info_actions_frame, bg="#1a1a1a")
            info_container.pack(fill="both", expand=True)
            
            tk.Label(info_container, text=f"{survivor.name} ({survivor.preffered_role})", 
                    font=("Segoe UI", 14, "bold"), bg="#1a1a1a", fg="#ffffff").pack(anchor="w", pady=2)
            
            role_options = ['Idle', 'Hospital', 'Farm', 'Lab', 'Defense', 'Clown School']
            role_var = tk.StringVar(value=survivor.role)
            def on_role_change(event=None, s=survivor, v=role_var):
                s.role = v.get()
                self.create_survivor_action_widgets()  # Refresh to show update
                self.update_base_stats()  # Immediately update total team stats
            role_dropdown = ttk.Combobox(info_container, values=role_options, textvariable=role_var, state='readonly', width=15)
            role_dropdown.pack(anchor="w", pady=2)
            role_dropdown.bind("<<ComboboxSelected>>", on_role_change)
            
            tk.Label(info_container, text=f"Currently: {survivor.role}", 
                    font=("Segoe UI", 11), bg="#1a1a1a", fg="#cccccc").pack(anchor="w", pady=2)
            tk.Label(info_container, text=f"Stats: Med:{survivor.medicine} Mor:{survivor.morale} Agr:{survivor.agriculture} Tech:{survivor.technology} Def:{survivor.defense}", 
                    font=("Segoe UI", 10), bg="#1a1a1a", fg="#999999").pack(anchor="w", pady=2)
            
            # Actions frame
            actions_frame = tk.Frame(info_actions_frame, bg="#1a1a1a")
            actions_frame.pack(side="bottom", pady=(10, 0))
            ttk.Button(actions_frame, text="Feed Survivor", 
                      command=lambda s=survivor: self.feed_survivor(s), style="TButton").pack(pady=2)
            ttk.Button(actions_frame, text="Kick Out", 
                      command=lambda s=survivor: self.kick_survivor(s), style="TButton").pack(pady=2)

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
        if hasattr(self, 'stats_page_frame') and self.stats_page_frame:
            self.stats_page_frame.pack(fill="both", expand=True)
        if hasattr(self, 'prob_side_frame') and self.prob_side_frame:
            self.prob_side_frame.pack(fill="both", expand=True, side="left")
    
    def show_skill_tree_page(self):
        if hasattr(self, 'survivor_actions_frame') and self.survivor_actions_frame:
            self.survivor_actions_frame.pack_forget()
        if hasattr(self, 'stats_page_frame') and self.stats_page_frame:
            self.stats_page_frame.pack_forget()
        if hasattr(self, 'skill_tree_frame') and self.skill_tree_frame:
            self.skill_tree_frame.pack(fill="both", expand=True)
        if hasattr(self, 'prob_side_frame') and self.prob_side_frame:
            self.prob_side_frame.pack_forget()
        self.update_skill_tree_display()
    
    def show_survivor_actions_page(self):
        if hasattr(self, 'stats_page_frame') and self.stats_page_frame:
            self.stats_page_frame.pack_forget()
        if hasattr(self, 'skill_tree_frame') and self.skill_tree_frame:
            self.skill_tree_frame.pack_forget()
        if hasattr(self, 'survivor_actions_frame') and self.survivor_actions_frame:
            self.survivor_actions_frame.pack(fill="both", expand=True)
        if hasattr(self, 'prob_side_frame') and self.prob_side_frame:
            self.prob_side_frame.pack_forget()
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
        # Safe update - only update if skill widgets exist
        if hasattr(self, 'skill_widgets') and self.skill_widgets:
            for skill_id, widget in self.skill_widgets.items():
                skill = self.skill_tree[skill_id]
                requirements_met = all(self.accumulated_stats.get(stat, 0) >= req for stat, req in skill["requirements"].items())
                category = widget.get("category", "Medicine")
                base_color = widget.get("category_color", "#1a1a1a")
                
                if skill_id in self.unlocked_skills or requirements_met:
                    # Unlocked: Brighter version of category color with bright border
                    if category == "Medicine":
                        unlocked_color = "#6a3030"  # even brighter blackish red
                    elif category == "Technology":
                        unlocked_color = "#30306a"  # even brighter blueish black
                    elif category == "Agriculture":
                        unlocked_color = "#306a30"  # even brighter blackish green
                    elif category == "Defense":
                        unlocked_color = "#6a306a"  # even brighter blackish magenta
                    elif category == "Morale":
                        unlocked_color = "#6a6a30"  # even brighter blackish yellow
                    elif category == "Combination":
                        unlocked_color = "#6a4030"  # brighter orange-brown
                    elif category == "Legendary":
                        unlocked_color = "#7a6a30"  # brighter golden yellow
                    elif category == "GOD":
                        unlocked_color = "#9a9a9a"  # brighter divine silver/white
                    else:
                        unlocked_color = "#333333"
                    
                    widget["status_label"].config(text="UNLOCKED", fg="#00ff00", font=("Segoe UI", 10, "bold"))
                    widget["frame"].config(bg=unlocked_color, relief="raised", highlightbackground="#00ff00")
                    widget["name_label"].config(bg=unlocked_color, fg="#ffffff")
                    
                    # Update all child labels to unlocked colors
                    for child in widget["frame"].winfo_children():
                        for grandchild in child.winfo_children():
                            if isinstance(grandchild, tk.Label) and grandchild != widget["status_label"] and grandchild != widget["name_label"]:
                                grandchild.config(bg=unlocked_color)
                                if "Requirements:" in grandchild.cget("text"):
                                    grandchild.config(fg="#ffffff")
                                elif "Benefit:" in grandchild.cget("text"):
                                    grandchild.config(fg="#ff4444")
                                else:
                                    grandchild.config(fg="#ffffff")
                else:
                    # Locked: Category-specific dark color with white text except benefits
                    widget["status_label"].config(text="LOCKED", fg="#ffffff", font=("Segoe UI", 10, "bold"))
                    widget["frame"].config(bg=base_color, relief="raised", highlightbackground="#333333")
                    widget["name_label"].config(bg=base_color, fg="#ffffff")
                    
                    # Update all child labels to locked colors
                    for child in widget["frame"].winfo_children():
                        for grandchild in child.winfo_children():
                            if isinstance(grandchild, tk.Label) and grandchild != widget["status_label"] and grandchild != widget["name_label"]:
                                grandchild.config(bg=base_color)
                                if "Requirements:" in grandchild.cget("text"):
                                    grandchild.config(fg="#ffffff")
                                elif "Benefit:" in grandchild.cget("text"):
                                    grandchild.config(fg="#ff4444")
                                else:
                                    grandchild.config(fg="#ffffff")

    def add_accumulated_stat(self, stat, amount):
        """Add to accumulated stats and update displays"""
        self.accumulated_stats[stat] += amount
        
        # Update accumulated stat labels
        if hasattr(self, 'accumulated_stat_labels') and stat in self.accumulated_stat_labels:
            self.accumulated_stat_labels[stat].config(text=str(self.accumulated_stats[stat]))
        
        # Update skill tree display
        self.update_skill_tree_display()
        
        messagebox.showinfo("Stat Added", f"Added {amount} {stat}! Total: {self.accumulated_stats[stat]}")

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
        fig = plt.figure(figsize=(4.5,4.5), dpi=100)
        ax = fig.add_subplot(111, polar=True)
        ax.plot(angles, values, color='#ff4444', linewidth=2)
        ax.fill(angles, values, color='#ff4444', alpha=0.4)
        ax.set_xticks(angles[:-1])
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
    def _create_gradient_image(self, color1, color2, width, height):
        from PIL import Image, ImageTk
        img = Image.new("RGB", (width, height), color1)
        for x in range(width):
            r1, g1, b1 = self._hex_to_rgb(color1)
            r2, g2, b2 = self._hex_to_rgb(color2)
            r = int(r1 + (r2 - r1) * x / width)
            g = int(g1 + (g2 - g1) * x / width)
            b = int(b1 + (b2 - b1) * x / width)
            for y in range(height):
                img.putpixel((x, y), (r, g, b))
        return ImageTk.PhotoImage(img)

    def _hex_to_rgb(self, hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

