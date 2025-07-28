import math
import tkinter as tk
import os

from pandas.io.sas.sas_constants import subheader_count_offset

from gameplay import scorekeeper
from ui_elements.button_menu import ButtonMenu
from ui_elements.capacity_meter import CapacityMeter
from ui_elements.clock import Clock
from endpoints.heuristic_interface import HeuristicInterface
from ui_elements.game_viewer import GameViewer
from ui_elements.machine_menu import MachineMenu
from os.path import join
from config import BG_COLOR, FG_COLOR, BUTTON_BG_COLOR, BORDER_COLOR
from ui_elements.management import Managment
from ui_elements.colony_stats import ColonyStats

# AI imports
try:
    from ai_training.simple_recruitment_rl import SimpleRecruitmentEnvironment
    from stable_baselines3 import PPO
    AI_AVAILABLE = True
except ImportError as e:
    print(f"AI modules not available: {e}")
    AI_AVAILABLE = False

class UI(object):
    def __init__(self, data_parser, scorekeeper, data_fp, suggest, log, days, tutorial=False):
        #  Base window setup
        capacity = scorekeeper.capacity
        w, h = 1280, 800
        self.root = tk.Tk()
        self.root.title("Zombie Colony Management Simulator 2025")
        self.root.geometry(str(w) + 'x' + str(h))
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        self.main_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.main_frame.pack(fill="both", expand=True)
        self.management_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.scorekeeper = scorekeeper
        self.managment = Managment(self.root, self.main_frame, self.management_frame, self.start_recruitment_phase, scorekeeper)
        self.days = days
        self.current_day = 0
        self.data_fp = data_fp
        self.data_parser = data_parser
        self.tutorial = tutorial

        self.humanoid = data_parser.get_random()
        
        self.log = log
        if suggest:
            self.machine_interface = HeuristicInterface(self.main_frame, w, h)

        #  Add buttons and logo
        user_buttons = [("Skip", lambda: [self.handle_skip_action(scorekeeper),
                                          self.update_ui(scorekeeper),
                                          self.get_next(
                                              data_fp,
                                              data_parser,
                                              scorekeeper)], {'fg': FG_COLOR, 'bg': BUTTON_BG_COLOR}),
                        ("Squish", lambda: [scorekeeper.squish(self.humanoid),
                                            self.update_ui(scorekeeper),
                                            self.get_next(
                                                data_fp,
                                                data_parser,
                                                scorekeeper)], {'fg': FG_COLOR, 'bg': BUTTON_BG_COLOR}),
                        ("Save", lambda: [self.handle_save_action(scorekeeper),
                                          self.update_ui(scorekeeper),
                                          self.get_next(
                                              data_fp,
                                              data_parser,
                                              scorekeeper)]),
                        ("Scram", lambda: [self.handle_scram_action(scorekeeper)])]

        self.button_menu = ButtonMenu(self.main_frame, user_buttons)
        
        # Add tooltips if in tutorial mode (but not if manual buttons are disabled)
        if self.tutorial and not self.scorekeeper.should_disable_manual_buttons():
            self.add_tutorial_tooltips()

        if suggest:
            machine_buttons = [("Suggest", lambda: [self.machine_interface.suggest(self.humanoid)]),
                               ("Act", lambda: [self.machine_interface.act(scorekeeper, self.humanoid),
                                                self.update_ui(scorekeeper),
                                                self.get_next(
                                                    data_fp,
                                                    data_parser,
                                                    scorekeeper)])]
            self.machine_menu = MachineMenu(self.main_frame, machine_buttons)

        #  Display central photo
        self.game_viewer = GameViewer(self.main_frame, w, h, data_fp, self.humanoid)
        self.main_frame.bind("<Delete>", self.game_viewer.delete_photo)

        # Display the countdown
        init_h = -1 * (math.floor(scorekeeper.remaining_time / 60.0))
        init_m = -1 * (scorekeeper.remaining_time % 60)
        self.clock = Clock(self.main_frame, w, h, init_h, init_m)

        # Display colony stats
        self.colony_stats = ColonyStats(self.main_frame, w, h)

        # Display daily stats panel next to colony stats
        self.daily_stats_frame = tk.Frame(self.main_frame, bg=BG_COLOR, bd=2, highlightbackground=BORDER_COLOR)
        self.daily_stats_frame.place(x=750, y=620, width=462, height=150)
        self.daily_stats_frame.pack_propagate(False)

        self.title_label = tk.Label(self.daily_stats_frame, text="Today's Stats:", font=("Arial", 13, "bold"), bg=BG_COLOR, fg=BORDER_COLOR)
        self.title_label.pack(anchor="w", padx=10, pady=(8, 5))

        self.food_label = tk.Label(self.daily_stats_frame, text="Food: 0", font=("Arial", 13), bg=BG_COLOR, fg=BORDER_COLOR)
        self.food_label.pack(anchor="w", padx=20, pady=2)
        self.morale_label = tk.Label(self.daily_stats_frame, text="Morale: 0", font=("Arial", 13), bg=BG_COLOR, fg=BORDER_COLOR)
        self.morale_label.pack(anchor="w", padx=20, pady=2)
        self.day_label = tk.Label(self.daily_stats_frame, text="Day: 1", font=("Arial", 13), bg=BG_COLOR, fg=BORDER_COLOR)
        self.day_label.pack(anchor="w", padx=20, pady=2)
        self.survivor_label = tk.Label(self.daily_stats_frame, text="Survivors: 0", font=("Arial", 13), bg=BG_COLOR, fg=BORDER_COLOR)
        self.survivor_label.pack(anchor="w", padx=20, pady=2)

        # Display ambulance capacity
        self.capacity_meter = CapacityMeter(self.main_frame, w, h, capacity)

        # Add Survivor Guide button in top left of survivor panel
        self.survivor_guide_button = tk.Button(self.main_frame, text="Survivor Guide", 
                                              font=('Arial', 12, 'bold'),
                                              bg='#4CAF50', fg='white',
                                              command=self.show_survivor_guide,
                                              width=15, height=2)
        self.survivor_guide_button.place(x=70, y=30)  # Top left of survivor panel with padding

        # Add AI Takeover button aligned with right border of capacity box
        capacity_right_edge = 1050 + math.floor(0.12 * w)  # Capacity meter x + width
        self.ai_button = tk.Button(self.main_frame, text=f"AI Takeover ({scorekeeper.ai_uses_remaining} left)", 
                                  font=('Arial', 12, 'bold'),
                                  bg='#FF6B00', fg='white',
                                  command=lambda: self.handle_ai_takeover(scorekeeper),
                                  width=18, height=2)
        self.ai_button.place(x=capacity_right_edge-180, y=h-100)  # Aligned with capacity box right border
        
        # Non-invasive hover tracking for AI button
        self.ai_button.bind("<Enter>", lambda e: scorekeeper.log_ai_button_hover())
        
        self.update_ai_button(scorekeeper)

        # Start the first recruitment phase tracking
        scorekeeper.start_recruitment_phase()

        self.root.mainloop()

    def handle_skip_action(self, scorekeeper):
        """Handle skip action with non-invasive strategic tracking"""
        # Log strategic skip before executing action
        current_lowest_stat = self._get_current_lowest_stat()
        scorekeeper.log_strategic_skip(self.humanoid, current_lowest_stat)
        scorekeeper.skip(self.humanoid)
    
    def handle_save_action(self, scorekeeper):
        """Handle save action with non-invasive strategic tracking"""
        # Log strategic save before executing action
        scorekeeper.log_strategic_save(self.humanoid)
        scorekeeper.save(self.humanoid)
    
    def handle_scram_action(self, scorekeeper):
        """Handle scram action"""
        scorekeeper.scram(self.humanoid)
        self.show_management()
    
    def _get_current_lowest_stat(self):
        """Helper to determine current lowest stat for strategic skip analysis"""
        try:
            # Get current colony stats - this is a simplified version
            # You may need to adapt this based on your actual colony stats structure
            if hasattr(self, 'colony_stats') and hasattr(self.colony_stats, 'get_lowest_stat'):
                return self.colony_stats.get_lowest_stat()
            else:
                # Fallback - return a default stat name
                return "medicine"  # You can modify this logic based on your game
        except:
            return "medicine"  # Safe fallback

    def update_ai_button(self, scorekeeper):
        """Update AI button text and state based on remaining uses"""
        remaining = scorekeeper.ai_uses_remaining
        if remaining > 0:
            self.ai_button.config(
                text=f"AI Takeover ({remaining} left)",
                state="normal",
                bg='#FF6B00'
            )
        else:
            self.ai_button.config(
                text="AI Takeover (0 left)",
                state="disabled",
                bg='#888888'
            )
    
    def handle_ai_takeover(self, scorekeeper):
        """Handle AI takeover for one day of recruitment"""
        # Check if AI uses are available
        if scorekeeper.ai_uses_remaining <= 0:
            import tkinter.messagebox as messagebox
            messagebox.showinfo("AI Takeover", "No AI takeovers remaining for this game!")
            return
            
        # Use an AI takeover
        if not scorekeeper.use_ai_takeover():
            import tkinter.messagebox as messagebox
            messagebox.showinfo("AI Takeover", "No AI takeovers remaining for this game!")
            return
            
        # Update button after using AI
        self.update_ai_button(scorekeeper)
        
        if not AI_AVAILABLE:
            print("AI: RL modules not available, falling back to manual scram")
            import tkinter.messagebox as messagebox
            messagebox.showinfo("AI Takeover", 
                "AI modules not available. Falling back to manual scram.\n\n"
                "Manual scram completed - check management screen for results.")
            scorekeeper.scram(self.humanoid)
            self.show_management()
            return
            
        try:
            from gameplay.survivors import survivor_list
            
            # Get current colony state to pass to RL
            current_survivors = len(survivor_list) if survivor_list else 0
            
            # Create environment with current scorekeeper state and management object
            env = SimpleRecruitmentEnvironment(
                data_parser=self.data_parser,
                scorekeeper=self.scorekeeper,
                max_decisions=100,
                management=self.managment
            )
            
            # Load the trained model
            model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'simple_recruitment_rl_model.zip')
            if os.path.exists(model_path):
                model = PPO.load(model_path)
                print(f"AI: Loaded model from {model_path}")
                
                # Run the AI for one complete day
                obs, _ = env.reset()
                total_decisions = 0
                done = False
                
                print(f"AI: Starting takeover with {current_survivors} existing survivors")
                print(f"AI: Van capacity: {scorekeeper.capacity}")
                
                while not done:
                    action, _ = model.predict(obs, deterministic=True)
                    obs, reward, done, truncated, info = env.step(action)
                    total_decisions += 1
                    
                    # Show progress every 5 decisions
                    if total_decisions % 5 == 0:
                        ambulance_total = sum(env.scorekeeper.ambulance.values())
                        print(f"AI: Decision {total_decisions}, Van: {ambulance_total}/{env.scorekeeper.capacity}, Time: {env.scorekeeper.remaining_time}")
                
                # Capture van contents immediately after AI loop ends
                final_van = env.scorekeeper.van_list.copy()
                final_ambulance = env.scorekeeper.ambulance.copy()

                
                print(f"AI: Completed {total_decisions} decisions")
                print(f"AI: Van contains {len(final_van)} survivors")
                print(f"AI: Ambulance state: {final_ambulance}")
                
                # Data logging: Count AI survivors saved (only actual survivors, not zombies)
                ai_survivors_count = final_ambulance.get("injured", 0) + final_ambulance.get("healthy", 0)
                scorekeeper.log_ai_survivors_saved(ai_survivors_count)
                
                # Transfer van contents and ambulance state to actual scorekeeper
                scorekeeper.van_list = final_van
                scorekeeper.ambulance = final_ambulance
                
                # Data logging: Mark survivors as AI-recruited for tracking
                for survivor in final_van:
                    survivor.ai_recruited = True
                
                print(f"AI: Before scram - Scorekeeper van_list: {len(scorekeeper.van_list)}")
                print(f"AI: Before scram - Scorekeeper ambulance: {scorekeeper.ambulance}")
                
                # Auto-scram to transfer van to colony
                scorekeeper.scram(self.humanoid)
                
                print(f"AI: After scram - Scorekeeper van_list: {len(scorekeeper.van_list)}")
                print(f"AI: After scram - Scorekeeper ambulance: {scorekeeper.ambulance}")
                print(f"AI: After scram - Total saved: {scorekeeper.scorekeeper['saved']}")
                
                print(f"AI: Transferred {len(final_van)} survivors to colony")
                print(f"AI: Colony now has {len(survivor_list)} total survivors")
                
                # Get AI summary and decision count
                ai_summary = env.get_ai_summary()
                summary_text = "\n".join(ai_summary)
                
                # Log AI decision count
                if hasattr(env, 'get_total_ai_decisions'):
                    ai_decision_count = env.get_total_ai_decisions()
                    scorekeeper.log_ai_decision_count(ai_decision_count)
                
                # Show detailed AI report
                import tkinter.messagebox as messagebox
                messagebox.showinfo("AI Takeover Complete", 
                    f"AI has completed one day of recruitment!\n\n{summary_text}\n\n"
                    f"Colony now has {len(survivor_list)} total survivors.\n\n"
                    f"AI uses remaining: {scorekeeper.ai_uses_remaining}\n\n"
                    f"Note: AI-recruited survivors are highlighted with orange borders in the management screen.")
                
                # Go to management screen
                try:
                    self.show_management()
                except Exception as mgmt_error:
                    print(f"AI: Error showing management screen: {mgmt_error}")
                    # Just show the main UI instead if management fails
                    self.show_main()
                
            else:
                print(f"AI: Model not found at {model_path}")
                # Fallback to manual scram
                import tkinter.messagebox as messagebox
                messagebox.showinfo("AI Takeover", 
                    f"AI model not found at {model_path}\n\n"
                    "Falling back to manual scram - check management screen for results.")
                scorekeeper.scram(self.humanoid)
                try:
                    self.show_management()
                except Exception as mgmt_error:
                    print(f"AI: Error showing management screen: {mgmt_error}")
                    self.show_main()
                
        except Exception as e:
            print(f"AI: Error during takeover: {e}")
            import traceback
            traceback.print_exc()
            # Fallback to manual scram
            import tkinter.messagebox as messagebox
            messagebox.showerror("AI Takeover Error", 
                f"An error occurred during AI takeover:\n\n{str(e)}\n\n"
                "Falling back to manual scram - check management screen for results.")
            scorekeeper.scram(self.humanoid)
            try:
                self.show_management()
            except Exception as mgmt_error:
                print(f"AI: Error showing management screen: {mgmt_error}")
                self.show_main()

    def show_survivor_guide(self):
        """Show survivor guide popup with comprehensive survivor information"""
        popup = tk.Toplevel(self.root)
        popup.title('Survivor Guide')
        popup.geometry('900x700')
        popup.configure(bg=BG_COLOR)
        popup.resizable(True, True)
        
        # Center the popup
        popup.geometry("+%d+%d" % (popup.winfo_screenwidth()//2 - 450, popup.winfo_screenheight()//2 - 350))
        
        # Create main frame with scrollbar
        main_frame = tk.Frame(popup, bg=BG_COLOR)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(main_frame, bg=BG_COLOR)
        scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=BG_COLOR)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Title
        title_label = tk.Label(scrollable_frame, text='Survivor Guide', 
                              font=('Arial', 20, 'bold'), fg=FG_COLOR, bg=BG_COLOR)
        title_label.pack(pady=(0, 20))
        
        # Content text
        content_text = """Below are all the types of survivors that you can encounter in the recruitment phase. Note that they all have different skin tones, and a few are even zombies (various shades of green). Each survivor may or may not have a specialty in one of the five stats: Medicine, Defense, Morale, Technology, Agriculture. Stats other than their specialized one are randomly generated (and can be greater than the survivor's specialized stat). Note that only your chosen stat in management for that survivor will be applied to your overall daily stat addition (i.e. if a Doctor has 10 Medicine, 7 Morale, 5 Defense, 0 Technology, 0 Agriculture, if you assign it to the Hospital, only the +10 Medicine is applied to your colony).

List of survivor types:"""
        
        info_label = tk.Label(scrollable_frame, text=content_text, font=('Arial', 12), 
                             fg=FG_COLOR, bg=BG_COLOR, wraplength=800, justify=tk.LEFT)
        info_label.pack(pady=(0, 20), padx=20)
        
        # Percentage-based roles title
        percentage_title = tk.Label(scrollable_frame, text="Percentage-based Roles (provide buffs):", 
                                   font=('Arial', 12, 'bold'), fg=FG_COLOR, bg=BG_COLOR)
        percentage_title.pack(pady=(0, 10), padx=20, anchor='w')
        
        # Function to create survivor entries with images
        def create_survivor_entry(image_name, role_name, specialization):
            frame = tk.Frame(scrollable_frame, bg=BG_COLOR)
            frame.pack(fill=tk.X, pady=5, padx=20)
            
            try:
                # Load and display image
                image_path = os.path.join('ui_elements', 'graphics', image_name)
                if os.path.exists(image_path):
                    from PIL import Image, ImageTk
                    img = Image.open(image_path)
                    img = img.resize((60, 60), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    img_label = tk.Label(frame, image=photo, bg=BG_COLOR)
                    img_label.image = photo  # Keep a reference
                    img_label.pack(side=tk.LEFT, padx=(0, 10))
                else:
                    # Fallback if image not found
                    img_label = tk.Label(frame, text="[IMG]", bg=BG_COLOR, fg=FG_COLOR, width=5)
                    img_label.pack(side=tk.LEFT, padx=(0, 10))
            except Exception:
                # Fallback if PIL not available or other error
                img_label = tk.Label(frame, text="[IMG]", bg=BG_COLOR, fg=FG_COLOR, width=5)
                img_label.pack(side=tk.LEFT, padx=(0, 10))
            
            # Role name and specialization
            text_label = tk.Label(frame, text=f"{role_name}: {specialization}", 
                                 font=('Arial', 11, 'bold'), fg=FG_COLOR, bg=BG_COLOR, anchor='w')
            text_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Add percentage-based roles
        create_survivor_entry("doctor.png", "Doctor", "Specializes in Medicine")
        create_survivor_entry("therapist.png", "Therapist", "Specializes in Morale")
        create_survivor_entry("farmer.png", "Farmer", "Specializes in Agriculture")
        create_survivor_entry("technician.png", "Technician", "Specializes in Technology")
        create_survivor_entry("officer.png", "Officer", "Specializes in Defense")
        
        # Preventative roles section
        preventative_label = tk.Label(scrollable_frame, text="\nPreventative Roles (prevent chance of random events):", 
                                     font=('Arial', 12, 'bold'), fg=FG_COLOR, bg=BG_COLOR)
        preventative_label.pack(pady=(20, 10), padx=20, anchor='w')
        
        create_survivor_entry("fireman.png", "Fireman", "Specializes in Medicine")
        create_survivor_entry("performer.png", "Performer", "Specializes in Morale")
        create_survivor_entry("repariman.png", "Repairman", "Specializes in Technology")
        create_survivor_entry("scientist.png", "Scientist", "Specializes in Agriculture")
        create_survivor_entry("boxer.png", "Boxer", "Specializes in Defense")
        
        # Special category section
        special_label = tk.Label(scrollable_frame, text="\nSpecial Category:", 
                                font=('Arial', 12, 'bold'), fg=FG_COLOR, bg=BG_COLOR)
        special_label.pack(pady=(20, 10), padx=20, anchor='w')
        
        create_survivor_entry("jobless.png", "Jobless", "Does not specialize in anything")
        
        # Close button frame
        button_frame = tk.Frame(popup, bg=BG_COLOR)
        button_frame.pack(fill=tk.X, pady=10)
        
        def close_popup():
            popup.destroy()
        
        close_button = tk.Button(button_frame, text='Close', font=('Arial', 16), 
                               bg=BUTTON_BG_COLOR, fg=FG_COLOR, command=close_popup, width=15)
        close_button.pack()
        
        # Make popup modal
        popup.transient(self.root)
        popup.grab_set()
        
        # Enable mouse wheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        popup.wait_window()

    def show_scram_tutorial_popup(self):
        """Show tutorial popup for management base (first time only)"""
        # Check if this is the first time showing the popup
        if hasattr(self, '_scram_popup_shown') and self._scram_popup_shown:
            return
            
        popup = tk.Toplevel(self.root)
        popup.title('Welcome to Your Management Base!')
        popup.geometry('1050x800')
        popup.configure(bg=BG_COLOR)
        popup.resizable(False, False)
        
        # Center the popup
        popup.geometry("+%d+%d" % (popup.winfo_screenwidth()//2 - 525, popup.winfo_screenheight()//2 - 400))
        
        title_label = tk.Label(popup, text='Welcome to Your Management Base!', 
                              font=('Arial', 20, 'bold'), fg=FG_COLOR, bg=BG_COLOR)
        title_label.pack(pady=25)
        
        info_text = ("Welcome to your management base! Here, you can manage your survivors at the end of each day of recruitment. A few things you'll need to know before you start managing like a pro:\n\n"
                    "• THE MOST IMPORTANT THING: If you invite a zombie into your ambulance and go back to your base, everyone in your ambulance will die, and no one new will be brought to management.\n\n"
                    "• Each survivor needs to be fed once per day in order to not die. You can choose to auto-feed or manually feed.\n\n"
                    "• Each survivor should be assigned to a job (in one of the five places: Hospital, Social Center, Laboratory, etc.) in order to utilize one of their stats (auto-assign will assign the survivor to their highest stat, as mentioned earlier in the survivor guide) for the benefit of the colony (i.e. assigning a survivor to the Farm will give you food after each day, and prevent events like having your food disappear or be stolen). You can also auto-assign, as mentioned, but keep an eye out, because if your technology stat is too low, auto-assign will be disabled!\n\n"
                    "• If one of your five stats is low after the first day (starting the second day), then you are at risk of having random events targeted towards that low stat that may disable some functionalities. You can keep track of buffs and nerfs at the top right of the screen, where there's a button listing all your [de]buffs.\n\n"
                    "• You can kick out any survivors that you think you don't need anymore, including those that the AI have suggested.\n\n"
                    "Make sure you go over all of these instructions before attempting the management of your colony. Best of luck!")
        
        info_label = tk.Label(popup, text=info_text, font=('Arial', 13), 
                             fg=FG_COLOR, bg=BG_COLOR, wraplength=1000, justify=tk.LEFT)
        info_label.pack(pady=30, padx=35)
        
        def close_popup():
            popup.destroy()
            self._scram_popup_shown = True
        
        close_button = tk.Button(popup, text='Got it!', font=('Arial', 16), 
                               bg=BUTTON_BG_COLOR, fg=FG_COLOR, command=close_popup, width=15)
        close_button.pack(pady=30)
        
        # Make popup modal
        popup.transient(self.root)
        popup.grab_set()
        popup.wait_window()

    def add_tutorial_tooltips(self):
        """Add tooltips to buttons for tutorial mode on first day"""
        # Only add tooltips if they haven't been added already
        if hasattr(self, '_tooltips_added') and self._tooltips_added:
            return
            
        tooltips = {
            "Skip": "Skip this survivor without taking any action. This costs 5 minutes but doesn't affect your ambulance capacity.",
            "Squish": "Eliminate this survivor (if they're a zombie or dangerous). This costs 10 minutes and removes them from the area.",
            "Save": "Rescue this survivor and add them to your ambulance. This costs 15 minutes and takes up space in your ambulance.",
            "Scram": "Return to your colony base with all survivors in your ambulance. This ends your current shift and takes you to management."
        }
        
        for i, (button_text, tooltip_text) in enumerate(tooltips.items()):
            if i < len(self.button_menu.buttons):
                button = self.button_menu.buttons[i]
                self.create_tooltip(button, tooltip_text)
        
        self._tooltips_added = True

    def create_tooltip(self, widget, text):
        """Create a tooltip for a widget"""
        def show_tooltip(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            
            label = tk.Label(tooltip, text=text, justify=tk.LEFT,
                           background="#ffffe0", relief=tk.SOLID, borderwidth=1,
                           font=("Arial", 10), wraplength=300)
            label.pack()
            
            def hide_tooltip(event):
                tooltip.destroy()
            
            widget.tooltip = tooltip
            widget.bind('<Leave>', hide_tooltip)
        
        def hide_tooltip(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
        
        widget.bind('<Enter>', show_tooltip)
        widget.bind('<Leave>', hide_tooltip)

    def remove_tutorial_tooltips(self):
        """Remove tooltips from buttons when tutorial is no longer active"""
        for button in self.button_menu.buttons:
            # Unbind tooltip events
            button.unbind('<Enter>')
            button.unbind('<Leave>')
            # Remove any existing tooltip
            if hasattr(button, 'tooltip'):
                button.tooltip.destroy()
                delattr(button, 'tooltip')
        
        # Mark tooltips as removed
        self._tooltips_added = False

    def update_ui(self, scorekeeper):
        h = -1 * (math.floor(scorekeeper.remaining_time / 60.0))
        m = -1 * (scorekeeper.remaining_time % 60)
        self.clock.update_time(h, m)
        self.capacity_meter.update_fill(scorekeeper.get_current_capacity())
        from gameplay.survivors import survivor_list
        all_survivors = survivor_list + scorekeeper.van_list
        if all_survivors:
            total_medicine = sum(s.medicine for s in all_survivors)
            total_morale = sum(s.morale for s in all_survivors)
            total_agriculture = sum(s.agriculture for s in all_survivors)
            total_technology = sum(s.technology for s in all_survivors)
            total_defense = sum(s.defense for s in all_survivors)
            max_stat = 80
            colony_stats = [
                min(total_medicine / max_stat, 1.0),
                min(total_morale / max_stat, 1.0),
                min(total_agriculture / max_stat, 1.0),
                min(total_technology / max_stat, 1.0),
                min(total_defense / max_stat, 1.0)
            ]
        else:
            colony_stats = [0.0, 0.0, 0.0, 0.0, 0.0]
        self.colony_stats.update_stats(colony_stats)
        self.update_daily_stats(scorekeeper)
        self.update_ai_button(scorekeeper)
        
        # Check if manual buttons should be disabled for forced AI usage
        if scorekeeper.should_disable_manual_buttons():
            # Disable all manual buttons when AI must be used
            for btn in self.button_menu.buttons:
                btn.config(state="disabled")
        else:
            self.button_menu.disable_buttons(scorekeeper.remaining_time, len(getattr(scorekeeper, 'unvisited', [])), scorekeeper.at_capacity())
            for btn in self.button_menu.buttons:
                btn.config(state="normal")
    
    def update_daily_stats(self, scorekeeper):
        # Add error handling to prevent crashes
        if not hasattr(self, 'managment') or not self.managment:
            return
            
        try:
            food = getattr(self.managment, 'total_food_storage', 0)
            morale = getattr(self.managment, 'morale', 0)
            day = getattr(self.managment, 'current_day', 1)
            
            # Get survivor count safely
            if hasattr(self.managment, 'get_all_survivors'):
                survivors = len(self.managment.get_all_survivors())
            else:
                from gameplay.survivors import survivor_list
                survivors = len(survivor_list) + len(getattr(scorekeeper, 'van_list', []))
            
            self.food_label.config(text=f"Food: {food}")
            self.morale_label.config(text=f"Morale: {morale}")
            self.day_label.config(text=f"Day: {day}")
            self.survivor_label.config(text=f"Survivors: {survivors}")
        except Exception as e:
            print(f"Warning: Could not update daily stats: {e}")
            # Fall back to default values if there's an error
            self.food_label.config(text="Food: --")
            self.morale_label.config(text="Morale: --")
            self.day_label.config(text="Day: --")
            self.survivor_label.config(text="Survivors: --")

    def on_resize(self, event):
        w, h = 0.6 * self.root.winfo_width(), 0.7 * self.root.winfo_height()
        self.game_viewer.canvas.config(width=w, height=h)

    def show_management(self):
        # End recruitment phase tracking and start management phase tracking
        self.scorekeeper.end_recruitment_phase()
        self.scorekeeper.start_management_phase()
        
        self.main_frame.pack_forget()
        self.management_frame.pack(fill="both", expand=True)
        # Refresh the management interface to show current data
        self.managment.refresh_all_displays()
        self.root.update_idletasks()  # Force UI update
        self.managment.handle_events()
        
        # Show tutorial popup on first visit to management (if in tutorial mode)
        if self.tutorial:
            self.show_scram_tutorial_popup()

    def show_main(self):
        # End management phase tracking and start recruitment phase tracking
        self.scorekeeper.end_management_phase()
        self.scorekeeper.start_recruitment_phase()
        
        self.management_frame.pack_forget()
        self.main_frame.pack(fill="both", expand=True)
        self.root.update_idletasks()  # Force UI update

    def get_next(self, data_fp, data_parser, scorekeeper):
        print("DEBUG: get_next called")
        remaining = len(data_parser.unvisited)

        # Ran out of humanoids? Disable skip/save/squish
        if remaining == 0 or scorekeeper.remaining_time <= 0:
            if self.log:
                scorekeeper.save_log()
            self.capacity_meter.update_fill(0)
            self.game_viewer.delete_photo(None)
            self.second_half(scorekeeper)
        else:
            humanoid = data_parser.get_random()
            # Update visual display
            self.humanoid = humanoid
            fp = join(data_fp, self.humanoid.fp)
            self.game_viewer.create_photo(fp)

        # Disable button(s) if options are no longer possible
        self.button_menu.disable_buttons(scorekeeper.remaining_time, remaining, scorekeeper.at_capacity())
        
        # Add tooltips if in tutorial mode (but not if manual buttons are disabled)
        if self.tutorial and not self.scorekeeper.should_disable_manual_buttons():
            self.add_tutorial_tooltips()
    def advance_day(self,scorekeeper):
            scorekeeper.advance_day()
            self.update_ui(scorekeeper)
            self.show_main()
    def second_half(self,scorekeeper):
        if scorekeeper.day < self.days:
            self.show_management()  # Show management page when time runs out
        else:
            self.game_viewer.display_score(scorekeeper.get_score())

    def start_recruitment_phase(self):
        print("DEBUG: start_recruitment_phase called")
        self.show_main()
        # Update van capacity UI if changed

        if hasattr(self.scorekeeper, 'capacity') and hasattr(self, 'capacity_meter'):
            self.capacity_meter.set_max_cap(self.scorekeeper.capacity)
        
        # Check for forced AI usage BEFORE advancing day
        if self.scorekeeper.should_force_ai_usage_next_day():
            import tkinter.messagebox as messagebox
            next_day = self.scorekeeper.get_next_day()
            remaining = self.scorekeeper.ai_uses_remaining
            if next_day == 5 and remaining == 2:
                messagebox.showinfo("Forced AI Usage", 
                    "Ending day 5, and you haven't used AI takeover yet. Starting day 6, you must use it!\n\n"
                    "All manual buttons are disabled. Only AI takeover is available.")
            elif next_day == 6 and remaining >= 1:
                messagebox.showinfo("Forced AI Usage", 
                    "Ending day 6, and you still have AI takeovers remaining. You must use it now!\n\n"
                    "All manual buttons are disabled. Only AI takeover is available.")
            
            # Advance day AFTER showing the message
            self.scorekeeper.advance_day()
            
            # Don't auto-trigger, just disable manual buttons and let user click AI button
            # Update UI to show disabled manual buttons
            self.get_next(self.data_fp, self.data_parser, self.scorekeeper)
            self.update_ui(self.scorekeeper)
            self.root.update_idletasks()
            return
        
        # Normal day advancement if no forced AI needed
        self.scorekeeper.advance_day()
        
        self.get_next(self.data_fp, self.data_parser, self.scorekeeper)
        self.update_ui(self.scorekeeper)
        self.root.update_idletasks()  # Force UI update
        if hasattr(self, 'button_menu') and not self.scorekeeper.should_disable_manual_buttons():
            for btn in self.button_menu.buttons:
                btn.config(state="normal")
        
        # Add tooltips if in tutorial mode (but not if manual buttons are disabled)
        if self.tutorial and not self.scorekeeper.should_disable_manual_buttons():
            self.add_tutorial_tooltips()