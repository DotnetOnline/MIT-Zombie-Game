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
        if action == 'save' and not humanoid.is_zombie():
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

    def squish(self, humanoid):
        """
        squishes the humanoid
        updates scorekeeper
        """
        self.log(humanoid, 'squish')
        
        self.remaining_time -= self.squish_cost
        if not (humanoid.is_zombie() or humanoid.is_corpse()):
            self.scorekeeper["killed"] += 1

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
        if self.ambulance["zombie"] > 0:
            self.scorekeeper["killed"] += self.ambulance["injured"] + self.ambulance["healthy"]
            self.van_list = []
        else:
            self.scorekeeper["saved"] += self.ambulance["injured"] + self.ambulance["healthy"]
            survivor_list.extend(self.van_list)
            print(survivor_list)
            self.van_list = []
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
        return sum(self.ambulance.values())

    def at_capacity(self):
        return sum(self.ambulance.values()) >= self.capacity

    def get_score(self):
        self.scram()
        return self.scorekeeper
    def advance_day(self):
        self.day += 1
        self.reset()
    
    def get_next_day(self):
        """Get what the next day will be without advancing"""
        return self.day + 1
    
    def use_ai_takeover(self):
        """Record AI usage for current day"""
        if self.ai_uses_remaining > 0:
            self.ai_uses_remaining -= 1
            self.ai_days_used.append(self.day)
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