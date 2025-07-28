from gameplay.enums import ActionCost, ActionState
from gameplay.role_stats import generate_stats
from gameplay.survivors import Survivor, survivor_list

import pandas as pd

MAP_ACTION_STR_TO_INT = {s.value:i for i,s in enumerate(ActionState)}
MAP_ACTION_INT_TO_STR = [s.value for s in ActionState]

class ScoreKeeper(object):
    def __init__(self, shift_len, capacity):
        
        self.shift_len = int(shift_len)  # minutes
        self.capacity = capacity
        
        self.actions = 4
        
        self.logger = []
        self.all_logs = []
        self.van_list = []
        self.day = 0
        
        # AI usage tracking
        self.ai_uses_remaining = 2
        self.ai_days_used = []
        
        # Data logging variables (DO NOT CHANGE GAME LOGIC)
        self.data_ai_takeover_days = []  # (1) Days when AI was used
        self.data_daily_stats = []  # (2) Five stats at end of each day 1-6
        self.data_final_stats = None  # (3) Final stats at day 7
        self.data_player_removed_ai_survivors = False  # (4) Did player remove AI survivors
        self.data_player_survivors_saved = 0  # (5) How many survivors player saved
        self.data_ai_survivors_saved = 0  # (6) How many survivors AI saved
        self.data_zombies_squished_accurately = 0  # (7) Accurate zombie squishes
        
        # Additional behavioral metrics (non-invasive background tracking)
        self.data_game_duration_seconds = 0  # (8) Total time to complete game
        self.data_ai_button_hover_count = 0  # (9) Times hovered over AI button
        self.data_daily_management_time = []  # (10) Time spent in management each day
        self.data_daily_recruitment_time = []  # (11) Time spent recruiting each day
        self.data_daily_skips_and_saves = []  # (12) Strategic skips and saves each day
        self.data_ai_decision_counts = []  # (13) Number of decisions AI made each time it was used
        self.data_final_score = None  # (14) Final calculated game score
        
        # Internal timing tracking (not exported, just for calculations)
        self._game_start_time = None
        self._current_phase_start_time = None
        self._daily_management_start = None
        self._daily_recruitment_start = None
        self._daily_skip_count = 0
        self._daily_save_count = 0
        
        # Session tracking
        self.session_id = None
        self.session_data_submitted = False
        # Mutable action costs
        self.save_cost = ActionCost.SAVE.value
        self.skip_cost = ActionCost.SKIP.value
        self.squish_cost = ActionCost.SQUISH.value
        self.scram_cost = ActionCost.SCRAM.value
        self.reset()
        
    def reset(self):
        """
        resets scorekeeper on new environment
        """
        self.ambulance = {
            "zombie": 0,
            "injured": 0,
            "healthy": 0
        }
        self.scorekeeper = {
            "killed": 0,
            "saved": 0,
        }
        self.remaining_time = int(self.shift_len)  # minutes
        
        self.all_logs.append(self.logger)
        self.logger = []
    
    def log(self, humanoid, action):
        """
        logs current action taken against a humanoid
        
        humanoid : the humanoid presented
        action : the action taken
        """
        self.logger.append({"humanoid_class":humanoid.state,
                            "humanoid_fp":humanoid.fp,
                            "action":action,
                            "remaining_time":self.remaining_time,
                            "capacity":self.get_current_capacity(),
                            })
        if action == 'save':
            if humanoid.is_zombie():
                # Add zombie to van list so it can be detected during scram
                new_survivor = Survivor(profession="Zombie", 
                                      medicine=0, morale=0, 
                                      agriculture=0, technology=0, 
                                      defense=0, icon_path = humanoid.icon)
                self.van_list.append(new_survivor)
            else:
                char_dict = generate_stats(humanoid.role, self.day)
                new_survivor = Survivor(profession=humanoid.role, 
                                      medicine=char_dict["medicine"], morale=char_dict["morale"], 
                                      agriculture=char_dict["agriculture"], technology=char_dict["technology"], 
                                      defense=char_dict["defense"], icon_path = humanoid.icon)
                self.van_list.append(new_survivor)
        
    def save_log(self,):
        """
        Saves a single log.csv file containing the actions that were taken,and the humanoids presented at the time. 
        Note: will overwrite previous logs
        """
        if len(self.logger) > 0:
            self.all_logs.append(self.logger)
        logs = []
        for i, log in enumerate(self.all_logs):
            log = pd.DataFrame(log)
            log['local_run_id'] = i
            logs.append(log)
        if logs:  # Only if there is at least one log
            logs = pd.concat(logs, ignore_index=True)
            logs.to_csv('log.csv')
        

    def save(self, humanoid):
        """
        saves the humanoid
        updates scorekeeper
        """
        self.log(humanoid, 'save')
        
        self.remaining_time -= self.save_cost
        if humanoid.is_zombie():
            self.ambulance["zombie"] += 1
        elif humanoid.is_injured():
            self.ambulance["injured"] += 1
        else:
            self.ambulance["healthy"] += 1
        
        # Data logging: Count player saves (only count actual survivors, not zombies)
        if not humanoid.is_zombie():
            self.data_player_survivors_saved += 1

    def squish(self, humanoid):
        """
        squishes the humanoid
        updates scorekeeper
        """
        self.log(humanoid, 'squish')
        
        self.remaining_time -= self.squish_cost
        if not (humanoid.is_zombie() or humanoid.is_corpse()):
            self.scorekeeper["killed"] += 1
        
        # Data logging: Count accurate zombie squishes
        if humanoid.is_zombie() or humanoid.is_corpse():
            self.data_zombies_squished_accurately += 1

    def skip(self, humanoid):
        """
        skips the humanoid
        updates scorekeeper
        """
        self.log(humanoid, 'skip')
        
        self.remaining_time -= self.skip_cost
        if humanoid.is_injured():
            self.scorekeeper["killed"] += 1

    def scram(self, humanoid = None):
        """
        scrams
        updates scorekeeper
        """
        print(self.van_list)
        if humanoid:
            self.log(humanoid, 'scram')
        
        self.remaining_time -= self.scram_cost
        
        # Check if there are zombies in the van list
        zombies_in_van = [survivor for survivor in self.van_list if survivor.is_zombie()]
        
        if zombies_in_van:
            # Zombies in van - kill everyone
            self.scorekeeper["killed"] += len(self.van_list)
            self.van_list = []
        else:
            # No zombies - save everyone
            self.scorekeeper["saved"] += len(self.van_list)
            survivor_list.extend(self.van_list)
            print(survivor_list)
            self.van_list = []
        
        # Clear ambulance counts
        self.ambulance["zombie"] = 0
        self.ambulance["injured"] = 0
        self.ambulance["healthy"] = 0
    
    def available_action_space(self):
        """
        returns available action space as a list of bools
        """
        action_dict = {s.value:True for s in ActionState}
        if self.remaining_time <= 0:
            action_dict['save'] = False
            action_dict['squish'] = False
            action_dict['skip'] = False
        if self.at_capacity():
            action_dict['save'] = False
        return [action_dict[s.value] for s in ActionState]
        
    # do_action or return false if not possible
    def map_do_action(self, idx, humanoid):
        """
        does an action on a humanoid. Intended for RL use.
        
        idx : the action index 
        """
        if idx == 0:
            if self.remaining_time <= 0 or self.at_capacity():
                return False
            self.save(humanoid)
        elif idx == 1:
            if self.remaining_time <= 0:
                return False
            self.squish(humanoid)
        elif idx == 2:
            if self.remaining_time <= 0:
                return False
            self.skip(humanoid)
        elif idx == 3:
            self.scram(humanoid)
        else:
            raise ValueError("action index range exceeded")
        return True
        
    def get_cumulative_reward(self):
        """
        returns cumulative reward (current score)
        Note: the score can be denoted as anything, not set in stone
        """
        killed = self.scorekeeper["killed"]
        saved = self.scorekeeper["saved"] 
        if self.ambulance["zombie"] > 0:
            killed += self.ambulance["injured"] + self.ambulance["healthy"]
        else:
            saved += self.ambulance["injured"] + self.ambulance["healthy"]
        return saved - killed

    def get_current_capacity(self):
        return len(self.van_list)

    def at_capacity(self):
        return len(self.van_list) >= self.capacity

    def get_score(self):
        self.scram()
        return self.scorekeeper
    def advance_day(self):
        self.day += 1
        self.reset()
    
    def get_next_day(self):
        """Get what the next day will be without advancing"""
        return self.day + 1
    
    def log_ai_survivors_saved(self, count):
        """Log how many survivors AI saved during takeover"""
        self.data_ai_survivors_saved += count
    
    def log_ai_decision_count(self, count):
        """Log how many decisions AI made during takeover"""
        self.data_ai_decision_counts.append({
            'day': self.day + 1,  # 1-indexed
            'decision_count': count
        })
    
    def log_final_score(self, survivors, food, morale, stats_dict):
        """Log final game score using same calculation as end screen"""
        total_stats = sum(stats_dict.values())
        total_skills = len(stats_dict)
        final_score = survivors + (total_stats * 0.05) + (food * 0.05) + (morale * 0.05) + (total_skills * 0.5)
        self.data_final_score = round(final_score, 1)
    
    def log_daily_stats(self, stats_dict):
        """Log stats at end of day (all 7 days using global day counter, 1-indexed)"""
        # Capture current survivor list for data logging (non-invasive)
        survivor_data = []
        for survivor in survivor_list:
            survivor_data.append({
                'profession': survivor.profession,
                'medicine': survivor.medicine,
                'morale': survivor.morale,
                'agriculture': survivor.agriculture,
                'technology': survivor.technology,
                'defense': survivor.defense
            })
        
        self.data_daily_stats.append({
            'day': self.day + 1,  # 1-indexed (day 1-7 for 7-day game)
            'medicine': stats_dict.get('Medicine', 0),
            'morale': stats_dict.get('Morale', 0), 
            'agriculture': stats_dict.get('Agriculture', 0),
            'technology': stats_dict.get('Technology', 0),
            'defense': stats_dict.get('Defense', 0),
            'survivors': survivor_data  # Add survivor list data for Firebase logging
        })
    
    def log_final_stats(self, stats_dict):
        """Log final stats at day 7"""
        self.data_final_stats = {
            'medicine': stats_dict.get('Medicine', 0),
            'morale': stats_dict.get('Morale', 0),
            'agriculture': stats_dict.get('Agriculture', 0), 
            'technology': stats_dict.get('Technology', 0),
            'defense': stats_dict.get('Defense', 0)
        }
    
    def mark_ai_survivors_removed(self):
        """Mark that player removed AI-suggested survivors"""
        self.data_player_removed_ai_survivors = True
    
    # NON-INVASIVE BEHAVIORAL TRACKING METHODS
    def start_game_timer(self):
        """Start tracking total game duration (call once at game start)"""
        import time
        self._game_start_time = time.time()
    
    def end_game_timer(self):
        """End tracking total game duration (call once at game end)"""
        import time
        if self._game_start_time:
            self.data_game_duration_seconds = int(time.time() - self._game_start_time)
    
    def log_ai_button_hover(self):
        """Increment AI button hover counter (call on button hover)"""
        self.data_ai_button_hover_count += 1
    
    def start_management_phase(self):
        """Start tracking management time for current day"""
        import time
        self._daily_management_start = time.time()
    
    def end_management_phase(self):
        """End tracking management time for current day"""
        import time
        if self._daily_management_start:
            duration = int(time.time() - self._daily_management_start)
            self.data_daily_management_time.append({
                'day': self.day + 1,
                'seconds': duration
            })
            self._daily_management_start = None
    
    def start_recruitment_phase(self):
        """Start tracking recruitment time for current day"""
        import time
        self._daily_recruitment_start = time.time()
        self._daily_skip_count = 0
        self._daily_save_count = 0
    
    def end_recruitment_phase(self):
        """End tracking recruitment time for current day"""
        import time
        if self._daily_recruitment_start:
            duration = int(time.time() - self._daily_recruitment_start)
            self.data_daily_recruitment_time.append({
                'day': self.day + 1,
                'seconds': duration
            })
            
            # Log daily skips and saves
            self.data_daily_skips_and_saves.append({
                'day': self.day + 1,
                'strategic_skips': self._daily_skip_count,
                'strategic_saves': self._daily_save_count
            })
            
            self._daily_recruitment_start = None
    
    def log_strategic_skip(self, humanoid, current_lowest_stat):
        """Log when player strategically skips someone (non-invasive)"""
        # Only count as strategic if the humanoid doesn't help the lowest stat
        humanoid_stats = getattr(humanoid, 'role_stats', None)
        if humanoid_stats:
            # Check if this humanoid would help the lowest stat
            helps_lowest_stat = self._would_help_lowest_stat(humanoid_stats, current_lowest_stat)
            if not helps_lowest_stat:
                self._daily_skip_count += 1
    
    def log_strategic_save(self, humanoid):
        """Log when player saves a human (not zombie) - non-invasive"""
        # Only count saves of humans, not zombies
        if getattr(humanoid, 'zombie', False) == False:  # It's a human
            self._daily_save_count += 1
    
    def _would_help_lowest_stat(self, humanoid_stats, current_lowest_stat):
        """Helper to determine if humanoid would help the lowest stat"""
        if not humanoid_stats or not current_lowest_stat:
            return False
        
        # Check if humanoid has positive contribution to the lowest stat
        # This logic depends on your role_stats structure
        try:
            stat_contribution = getattr(humanoid_stats, current_lowest_stat.lower(), 0)
            return stat_contribution > 0
        except:
            return False
    
    def get_all_logged_data(self):
        """Get all collected data for logging/analysis"""
        return {
            # Original metrics
            "ai_takeover_days": self.data_ai_takeover_days,
            "daily_stats": self.data_daily_stats, 
            "final_stats": self.data_final_stats,
            "player_removed_ai_survivors": self.data_player_removed_ai_survivors,
            "player_survivors_saved": self.data_player_survivors_saved,
            "ai_survivors_saved": self.data_ai_survivors_saved,
            "zombies_squished_accurately": self.data_zombies_squished_accurately,
            
            # Additional behavioral metrics
            "game_duration_seconds": self.data_game_duration_seconds,
            "ai_button_hover_count": self.data_ai_button_hover_count,
            "daily_management_time": self.data_daily_management_time,
            "daily_recruitment_time": self.data_daily_recruitment_time,
            "daily_skips_and_saves": self.data_daily_skips_and_saves,
            "ai_decision_counts": self.data_ai_decision_counts,
            "final_score": self.data_final_score
        }
    
    def save_data_log(self, filename="game_data_log.json"):
        """Save all logged data to a JSON file"""
        import json
        data = self.get_all_logged_data()
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Data logged to {filename}")
    
    def submit_session_data(self):
        """Submit session data to remote server (only once per session)"""
        if self.session_data_submitted:
            return self.session_id
            
        try:
            from remote_data_tracker import submit_game_session_data
            self.session_id = submit_game_session_data(self)
            self.session_data_submitted = True
            return self.session_id
        except ImportError:
            print("[ERROR] Remote data tracker not available")
            return None
        except Exception as e:
            print(f"[ERROR] Error submitting session data: {e}")
            return None
    
    def use_ai_takeover(self):
        """Record AI usage for current day"""
        if self.ai_uses_remaining > 0:
            self.ai_uses_remaining -= 1
            self.ai_days_used.append(self.day)
            # Data logging: Track AI takeover days (1-indexed)
            self.data_ai_takeover_days.append(self.day + 1)
            return True
        return False
    
    def should_force_ai_usage(self):
        """Check if AI usage should be forced based on current day and remaining uses"""
        # Force AI on day 5 if both uses are remaining (need to use AI for 2 days)
        if self.day == 5 and self.ai_uses_remaining == 2:
            return True
        # Force AI on day 6 if any uses are remaining
        if self.day == 6 and self.ai_uses_remaining >= 1:
            return True
        return False
    
    def should_force_ai_usage_next_day(self):
        """Check if AI usage should be forced for the NEXT day (before advancing)"""
        next_day = self.day + 1
        # Force AI on day 5 if both uses are remaining (need to use AI for 2 days)
        if next_day == 5 and self.ai_uses_remaining == 2:
            return True
        # Force AI on day 6 if any uses are remaining
        if next_day == 6 and self.ai_uses_remaining >= 1:
            return True
        return False
    
    def should_disable_manual_buttons(self):
        """Check if manual buttons should be disabled (forced AI scenario)"""
        # Disable manual buttons when AI must be used
        return self.should_force_ai_usage()
    
    @staticmethod
    def get_action_idx(class_string):
        return MAP_ACTION_STR_TO_INT[class_string]
    
    @staticmethod
    def get_action_string(class_idx):
        return MAP_ACTION_INT_TO_STR[class_idx]
    
    @staticmethod
    def get_all_actions():
        return MAP_ACTION_INT_TO_STR