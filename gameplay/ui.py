import math
import tkinter as tk
from ui_elements.button_menu import ButtonMenu
from ui_elements.capacity_meter import CapacityMeter
from ui_elements.clock import Clock
from endpoints.heuristic_interface import HeuristicInterface
from ui_elements.game_viewer import GameViewer
from ui_elements.machine_menu import MachineMenu
from os.path import join
from config import BG_COLOR, FG_COLOR, BUTTON_BG_COLOR
from ui_elements.management import Managment
from ui_elements.colony_stats import ColonyStats

class UI(object):
    def __init__(self, data_parser, scorekeeper, data_fp, suggest, log, days):
        #  Base window setup
        capacity = 10
        w, h = 1280, 800
        self.root = tk.Tk()
        self.root.title("Beaverworks SGAI 2025 - Dead or Alive")
        self.root.geometry(str(w) + 'x' + str(h))
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        self.main_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.main_frame.pack(fill="both", expand=True)
        self.management_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.scorekeeper = scorekeeper  # Store reference for management access
        self.managment = Managment(self.root, self.main_frame, self.management_frame, lambda: [self.advance_day(scorekeeper)], scorekeeper)
        self.days = days
        self.current_day = 0

        self.humanoid = data_parser.get_random()
        
        self.log = log
        if suggest:
            self.machine_interface = HeuristicInterface(self.main_frame, w, h)

        #  Add buttons and logo
        user_buttons = [("Skip", lambda: [scorekeeper.skip(self.humanoid),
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
                        ("Save", lambda: [scorekeeper.save(self.humanoid),
                                          self.update_ui(scorekeeper),
                                          self.get_next(
                                              data_fp,
                                              data_parser,
                                              scorekeeper)]),
                        ("Scram", self.show_management)]
        self.button_menu = ButtonMenu(self.main_frame, user_buttons)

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

        # Display ambulance capacity
        self.capacity_meter = CapacityMeter(self.main_frame, w, h, capacity)

        self.root.mainloop()

    def update_ui(self, scorekeeper):
        h = -1 * (math.floor(scorekeeper.remaining_time / 60.0))
        m = -1 * (scorekeeper.remaining_time % 60)
        self.clock.update_time(h, m)

        self.capacity_meter.update_fill(scorekeeper.get_current_capacity())
        
        # Update colony stats with actual survivor data from van_list
        from gameplay.survivors import survivor_list
        all_survivors = survivor_list + scorekeeper.van_list  # Include both colony and van survivors
        
        if all_survivors:
            # Calculate normalized stats (0-1 scale) based on survivor totals
            total_medicine = sum(s.medicine for s in all_survivors)
            total_morale = sum(s.morale for s in all_survivors) 
            total_agriculture = sum(s.agriculture for s in all_survivors)
            total_technology = sum(s.technology for s in all_survivors)
            total_defense = sum(s.defense for s in all_survivors)
            
            # Debug: Print actual values to see what we're working with
            print(f"DEBUG Colony Stats - Med:{total_medicine} Mor:{total_morale} Agr:{total_agriculture} Tech:{total_technology} Def:{total_defense}")
            
            # More realistic normalization - assuming individual stats are around 0-20 per survivor
            # With 4-6 survivors, max total per stat would be around 80-120
            max_stat = 80  # Adjusted for better visibility
            colony_stats = [
                min(total_medicine / max_stat, 1.0),
                min(total_morale / max_stat, 1.0), 
                min(total_agriculture / max_stat, 1.0),
                min(total_technology / max_stat, 1.0),
                min(total_defense / max_stat, 1.0)
            ]
            print(f"DEBUG Normalized Stats: {colony_stats}")
        else:
            # No survivors yet
            colony_stats = [0.0, 0.0, 0.0, 0.0, 0.0]
            
        self.colony_stats.update_stats(colony_stats)

    def on_resize(self, event):
        w, h = 0.6 * self.root.winfo_width(), 0.7 * self.root.winfo_height()
        self.game_viewer.canvas.config(width=w, height=h)

    def show_management(self):
        self.main_frame.pack_forget()
        self.management_frame.pack(fill="both", expand=True)
        # Refresh the management interface to show current data
        self.managment.refresh_all_displays()
        self.root.update_idletasks()  # Force UI update

    def show_main(self):
        self.management_frame.pack_forget()
        self.main_frame.pack(fill="both", expand=True)
        self.root.update_idletasks()  # Force UI update

    def get_next(self, data_fp, data_parser, scorekeeper):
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
    def advance_day(self,scorekeeper):
            scorekeeper.advance_day()
            self.update_ui(scorekeeper)
            self.show_main()
    def second_half(self,scorekeeper):
        if scorekeeper.day < self.days:
            self.show_management()  # Show management page when time runs out
        else:
            self.game_viewer.display_score(scorekeeper.get_score())