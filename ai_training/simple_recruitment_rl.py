#!/usr/bin/env python3
"""
Simple Recruitment RL - Focus only on recruitment decisions
No complex UI management, just pure recruitment optimization
"""
import sys
import os
# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import gymnasium as gym
from gymnasium import spaces
from stable_baselines3 import PPO
import random

# Game imports
from endpoints.data_parser import DataParser
from gameplay.scorekeeper import ScoreKeeper
from gameplay.survivors import survivor_list

print("Building Simple Recruitment RL!")

class SimpleRecruitmentEnvironment(gym.Env):
    """
    Simplified RL Environment focused purely on recruitment decisions.
    No colony management complexity - just evaluate humanoids and make decisions.
    """
    def __init__(self, data_parser, scorekeeper, max_decisions=100, management=None):
        import copy
        super().__init__()
        self.data_parser = data_parser
        # Use a deep copy so RL does not affect main game state
        self.scorekeeper = copy.deepcopy(scorekeeper)
        self.max_decisions = max_decisions
        self.management = management  # Reference to management object for real data
        
        # Action space: 0=skip, 1=save, 2=squish, 3=scram
        self.action_space = spaces.Discrete(4)
        
        # Enhanced observation space with comprehensive colony information:
        # [0-3]: humanoid status (healthy, injured, zombie, corpse)
        # [4-10]: humanoid role (doctor, scientist, fireman, officer, boxer, technician, therapist, performer, jobless)
        # [11]: van count
        # [12]: van capacity remaining
        # [13]: time remaining (normalized 0-1)
        # [14-19]: colony stats (medicine, agriculture, tech, defense, morale, population)
        # [20-22]: van composition (zombie, injured, healthy counts)
        # [23-25]: action costs (save, squish, skip costs)
        # [26-28]: decision history (last 3 actions)
        # [29]: episode progress (decisions_made / max_decisions)
        self.observation_space = spaces.Box(
            low=0, high=1000, shape=(30,), dtype=np.float32
        )
        
        # Role mapping for observation encoding
        self.role_mapping = {
            'doctor': 0, 'scientist': 1, 'fireman': 2, 'officer': 3, 
            'boxer': 4, 'technician': 5, 'therapist': 6, 'performer': 7, 'jobless': 8
        }
        
        self.current_humanoid = None
        self.decisions_made = 0
        self.colony_stats = self._generate_random_colony_stats()
        
        # Track AI decisions for reporting
        self.ai_decisions = {
            'saved': [],
            'squished': [],
            'skipped': [],
            'total_decisions': 0
        }
        
        # Track decision history for observation space
        self.decision_history = [0, 0, 0]  # Last 3 actions (0=skip, 1=save, 2=squish, 3=scram)
    
    def _generate_random_colony_stats(self):
        """Generate reasonable random colony stats for training"""
        return {
            'medicine': random.randint(0, 50),
            'agriculture': random.randint(0, 50), 
            'technology': random.randint(0, 50),
            'defense': random.randint(0, 50),
            'morale': random.randint(50, 100),
            'population': random.randint(1, 20)
        }
    
    def reset(self, seed=None, options=None):
        """Reset environment for new episode"""
        super().reset(seed=seed)
        # Reset only the RL environment's scorekeeper and parser
        self.scorekeeper.reset()
        self.data_parser.reset()
        # DO NOT clear survivor_list here!
        # Ensure van starts empty
        self.scorekeeper.van_list.clear()
        # Generate new random colony stats
        self.colony_stats = self._generate_random_colony_stats()
        self.decisions_made = 0
        # Reset AI decision tracking
        self.ai_decisions = {
            'saved': [],
            'squished': [],
            'skipped': [],
            'total_decisions': 0
        }
        # Reset decision history
        self.decision_history = [0, 0, 0]
        # Get first humanoid
        self._get_next_humanoid()
        # Debug: Print initial state
        print(f"Reset: Van has {len(self.scorekeeper.van_list)} survivors initially")
        return self._get_observation(), {}
    
    def _get_next_humanoid(self):
        """Get next humanoid to evaluate"""
        try:
            self.current_humanoid = self.data_parser.get_random()
        except (ValueError, IndexError):
            self.current_humanoid = None
    
    def _get_humanoid_status(self, humanoid):
        """Get humanoid status as string"""
        if humanoid.is_healthy():
            return 'healthy'
        elif humanoid.is_injured():
            return 'injured'
        elif humanoid.is_zombie():
            return 'zombie'
        elif humanoid.is_corpse():
            return 'corpse'
        else:
            return 'unknown'
    
    def _get_real_event_probabilities(self):
        """Get real event probabilities from management object"""
        if not self.management:
            return {'Medicine': 0.0, 'Morale': 0.0, 'Agriculture': 0.0, 'Technology': 0.0, 'Defense': 0.0}
        
        # Calculate daily gains like management does
        daily_gains = {
            "Medicine": sum(1 for s in self.management.get_all_survivors() if s.position == "Hospital"),
            "Morale": sum(1 for s in self.management.get_all_survivors() if s.position == "Clown School"),
            "Agriculture": sum(1 for s in self.management.get_all_survivors() if s.position == "Farm"),
            "Technology": sum(1 for s in self.management.get_all_survivors() if s.position == "Engineering Lab"),
            "Defense": sum(1 for s in self.management.get_all_survivors() if s.position == "Defense")
        }
        
        # Add individual stat contributions
        for survivor in self.management.get_all_survivors():
            if survivor.position == "Hospital":
                daily_gains["Medicine"] += survivor.medicine
            elif survivor.position == "Clown School":
                daily_gains["Morale"] += survivor.morale
            elif survivor.position == "Farm":
                daily_gains["Agriculture"] += survivor.agriculture
            elif survivor.position == "Engineering Lab":
                daily_gains["Technology"] += survivor.technology
            elif survivor.position == "Defense":
                daily_gains["Defense"] += survivor.defense
        
        # Calculate event threshold and probabilities
        event_threshold = pow(2, self.management.current_day + 1)
        
        event_probs = {}
        for stat in ["Medicine", "Morale", "Agriculture", "Technology", "Defense"]:
            gain = daily_gains.get(stat, 0)
            if event_threshold > 0:
                chance = max(0, 1 - (gain / event_threshold))
            else:
                chance = 1.0
            event_probs[stat] = chance
        
        return event_probs
    
    def _get_observation(self):
        """Create observation vector focused on recruitment decision"""
        obs = np.zeros(30, dtype=np.float32)
        
        if self.current_humanoid is not None:
            # Humanoid state (what player sees)
            obs[0] = 1.0 if self.current_humanoid.is_healthy() else 0.0
            obs[1] = 1.0 if self.current_humanoid.is_injured() else 0.0  
            obs[2] = 1.0 if self.current_humanoid.is_zombie() else 0.0
            obs[3] = 1.0 if self.current_humanoid.is_corpse() else 0.0
            
            # Humanoid role (one-hot encoding)
            role = self.current_humanoid.role
            if role in self.role_mapping:
                role_idx = 4 + self.role_mapping[role]
                obs[role_idx] = 1.0
            else:
                obs[4 + self.role_mapping['jobless']] = 1.0  # Default to jobless
        
        # Van state
        obs[11] = len(self.scorekeeper.van_list)
        obs[12] = self.scorekeeper.capacity - len(self.scorekeeper.van_list)  # remaining capacity
        obs[13] = self.scorekeeper.remaining_time / self.scorekeeper.shift_len  # normalized time
        
        # Colony stats (normalized to 0-100 range)
        if self.management:
            # Use real management data
            obs[14] = self.management.accumulated_stats.get('Medicine', 0) / 100.0
            obs[15] = self.management.accumulated_stats.get('Agriculture', 0) / 100.0
            obs[16] = self.management.accumulated_stats.get('Technology', 0) / 100.0
            obs[17] = self.management.accumulated_stats.get('Defense', 0) / 100.0
            obs[18] = self.management.accumulated_stats.get('Morale', 0) / 100.0
            obs[19] = min(len(self.management.get_all_survivors()) / 50.0, 1.0)  # cap at 50
        else:
            # Fallback to random stats for training
            obs[14] = self.colony_stats['medicine'] / 100.0
            obs[15] = self.colony_stats['agriculture'] / 100.0  
            obs[16] = self.colony_stats['technology'] / 100.0
            obs[17] = self.colony_stats['defense'] / 100.0
            obs[18] = self.colony_stats['morale'] / 100.0
            obs[19] = min(self.colony_stats['population'] / 50.0, 1.0)  # cap at 50
        
        # Event probabilities (using real management calculation)
        if self.management:
            event_probs = self._get_real_event_probabilities()
            obs[20] = event_probs['Medicine']
            obs[21] = event_probs['Morale']
            obs[22] = event_probs['Agriculture']
            obs[23] = event_probs['Technology']
            obs[24] = event_probs['Defense']
        else:
            # Fallback to 0 for training
            obs[20:25] = 0.0
        
        # Food and morale information
        if self.management:
            obs[25] = self.management.total_food_storage / self.management.max_food_storage  # Current food (normalized)
            obs[26] = self.management.morale / 100.0  # Current morale (normalized)
            
            # Predicted costs for next day
            survivor_count = len(self.management.get_all_survivors())
            predicted_food_cost = survivor_count * self.management.food_cost_per_survivor
            obs[27] = min(predicted_food_cost / self.management.max_food_storage, 1.0)  # Normalized food cost
            
            predicted_morale_cost = 2 * survivor_count  # Base morale decrease
            obs[28] = min(predicted_morale_cost / 100.0, 1.0)  # Normalized morale cost
            
            # Current day (normalized)
            obs[29] = min(self.management.current_day / 30.0, 1.0)  # Cap at day 30
        else:
            # Fallback values for training
            obs[25:30] = 0.5  # Default values
        
        # Van composition (zombie, injured, healthy counts)
        zombie_count = len([h for h in self.scorekeeper.van_list if h.is_zombie()])
        injured_count = len([h for h in self.scorekeeper.van_list if h.is_injured()])
        healthy_count = len([h for h in self.scorekeeper.van_list if h.is_healthy()])
        obs[20] = zombie_count / self.scorekeeper.capacity
        obs[21] = injured_count / self.scorekeeper.capacity
        obs[22] = healthy_count / self.scorekeeper.capacity

        # Action costs (save, squish, skip costs)
        obs[23] = self.scorekeeper.save_cost
        obs[24] = self.scorekeeper.squish_cost
        obs[25] = self.scorekeeper.skip_cost

        # Decision history (last 3 actions)
        obs[26] = self.decision_history[0] # Last action (0=skip, 1=save, 2=squish, 3=scram)
        obs[27] = self.decision_history[1] # Second last action
        obs[28] = self.decision_history[2] # Third last action

        # Episode progress
        obs[29] = self.decisions_made / self.max_decisions
        
        return obs
    
    def step(self, action):
        """Execute action and return result"""
        reward = 0.0
        terminated = False
        info = {}
        
        if self.current_humanoid is None:
            action = 3  # Force SCRAM if no more humanoids
            info['end_reason'] = 'no_more_humanoids'

        # Force scram if max decisions reached
        if self.decisions_made >= self.max_decisions:
            action = 3
            info['end_reason'] = 'max_decisions_reached'

        # Execute action
        if action == 0:  # skip
            self.scorekeeper.map_do_action(2, self.current_humanoid)
            reward = self._calculate_skip_reward()
            info['action'] = 'skip'
            # Track decision
            if self.current_humanoid:
                self.ai_decisions['skipped'].append({
                    'role': self.current_humanoid.role,
                    'status': self._get_humanoid_status(self.current_humanoid)
                })
        elif action == 1:  # save
            # Check if van has capacity before saving
            if len(self.scorekeeper.van_list) >= self.scorekeeper.capacity:
                # Van is full, force skip instead of save
                action = 0
                self.scorekeeper.map_do_action(2, self.current_humanoid)
                reward = self._calculate_skip_reward()
                info['action'] = 'skip (forced due to full van)'
                # Track decision as skipped due to capacity
                if self.current_humanoid:
                    self.ai_decisions['skipped'].append({
                        'role': self.current_humanoid.role,
                        'status': self._get_humanoid_status(self.current_humanoid),
                        'reason': 'van_full'
                    })
            else:
                # Van has capacity, proceed with save
                self.scorekeeper.map_do_action(0, self.current_humanoid)
                reward = self._calculate_save_reward()
                info['action'] = 'save'
                # Track decision
                if self.current_humanoid:
                    self.ai_decisions['saved'].append({
                        'role': self.current_humanoid.role,
                        'status': self._get_humanoid_status(self.current_humanoid)
                    })
        elif action == 2:  # squish
            self.scorekeeper.map_do_action(1, self.current_humanoid)
            reward = self._calculate_squish_reward()
            info['action'] = 'squish'
            # Track decision
            if self.current_humanoid:
                self.ai_decisions['squished'].append({
                    'role': self.current_humanoid.role,
                    'status': self._get_humanoid_status(self.current_humanoid)
                })
        elif action == 3:  # scram
            reward = self._calculate_scram_reward()
            terminated = True
            info['action'] = 'scram'
            
            # Don't process the van here - let the main game handle it
            # self._process_scram()
        
        # Force scram if van is now full (after action execution)
        if len(self.scorekeeper.van_list) >= self.scorekeeper.capacity and not terminated:
            action = 3
            reward = self._calculate_scram_reward()
            terminated = True
            info['action'] = 'scram'
            info['end_reason'] = 'van_full'
            
            # Don't process the van here - let the main game handle it
            # self._process_scram()
        
        self.decisions_made += 1
        self.ai_decisions['total_decisions'] += 1
        
        # Get next humanoid if not terminated
        if not terminated:
            self._get_next_humanoid()
            
        # Update decision history
        self.decision_history = [action] + self.decision_history[:-1]
        
        return self._get_observation(), reward, terminated, False, info
    
    def _calculate_skip_reward(self):
        """Calculate reward for skipping"""
        return -0.1  # Small penalty for indecision
    
    def _calculate_save_reward(self):
        """Calculate reward for saving - prioritize colony needs over just survival"""
        if self.current_humanoid.is_healthy() or self.current_humanoid.is_injured():
            # Base reward for saving a human
            base_reward = 5.0  # Lower base - we want strategic saving, not save everyone
            
            # Get colony needs and current state
            role = self.current_humanoid.role
            
            # Dynamic bonuses based on colony needs
            if self.management:
                # Use real colony data
                current_medicine = self.management.accumulated_stats.get('Medicine', 0)
                current_agriculture = self.management.accumulated_stats.get('Agriculture', 0)
                current_technology = self.management.accumulated_stats.get('Technology', 0)
                current_defense = self.management.accumulated_stats.get('Defense', 0)
                current_morale = self.management.accumulated_stats.get('Morale', 0)
                current_food = self.management.total_food_storage
                max_food = self.management.max_food_storage
                survivor_count = len(self.management.get_all_survivors())
            else:
                # Use training data
                current_medicine = self.colony_stats['medicine']
                current_agriculture = self.colony_stats['agriculture']
                current_technology = self.colony_stats['technology']
                current_defense = self.colony_stats['defense']
                current_morale = self.colony_stats['morale']
                current_food = 50  # Default food
                max_food = 100
                survivor_count = self.colony_stats['population']
            
            # Get event probabilities for strategic decision making
            if self.management:
                event_probs = self._get_real_event_probabilities()
                med_event_risk = event_probs['Medicine']
                morale_event_risk = event_probs['Morale']
                agri_event_risk = event_probs['Agriculture']
                tech_event_risk = event_probs['Technology']
                defense_event_risk = event_probs['Defense']
            else:
                # Training fallback - assume moderate event risks
                med_event_risk = 0.3
                morale_event_risk = 0.3
                agri_event_risk = 0.3
                tech_event_risk = 0.3
                defense_event_risk = 0.3
            
            # Strategic role bonuses based on colony needs AND event risks
            if role == 'doctor':
                # Need doctors when medicine is low OR high medicine event risk OR food is low
                if current_medicine < 30 or med_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 15.0  # High need + event risk
                elif current_medicine < 60 or med_event_risk > 0.3:
                    base_reward += 10.0  # Medium need + moderate event risk
                else:
                    base_reward += 3.0   # Low need
                    
            elif role == 'scientist':
                # Need scientists when technology is low OR high tech event risk OR food is low
                if current_technology < 30 or tech_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 13.0  # High need + event risk
                elif current_technology < 60 or tech_event_risk > 0.3:
                    base_reward += 9.0   # Medium need + moderate event risk
                else:
                    base_reward += 3.0   # Low need
                    
            elif role == 'fireman':
                # Need firemen when defense is low OR high defense event risk OR food is low
                if current_defense < 30 or defense_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 12.0  # High need + event risk
                elif current_defense < 60 or defense_event_risk > 0.3:
                    base_reward += 8.0   # Medium need + moderate event risk
                else:
                    base_reward += 2.0   # Low need
                    
            elif role == 'officer':
                # Need officers when defense/morale is low OR high defense/morale event risk OR food is low
                if current_defense < 30 or current_morale < 40 or defense_event_risk > 0.5 or morale_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 12.0  # High need + event risk
                elif current_defense < 60 or current_morale < 70 or defense_event_risk > 0.3 or morale_event_risk > 0.3:
                    base_reward += 8.0   # Medium need + moderate event risk
                else:
                    base_reward += 2.0   # Low need
                    
            elif role == 'technician':
                # Need technicians when technology is low OR high tech event risk OR food is low
                if current_technology < 30 or tech_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 11.0  # High need + event risk
                elif current_technology < 60 or tech_event_risk > 0.3:
                    base_reward += 7.0   # Medium need + moderate event risk
                else:
                    base_reward += 2.0   # Low need
                    
            elif role == 'therapist':
                # Need therapists when morale is low OR high morale event risk OR food is low
                if current_morale < 30 or morale_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 11.0  # High need + event risk
                elif current_morale < 60 or morale_event_risk > 0.3:
                    base_reward += 7.0   # Medium need + moderate event risk
                else:
                    base_reward += 2.0   # Low need
                    
            elif role == 'performer':
                # Need performers when morale is low OR high morale event risk OR food is low
                if current_morale < 30 or morale_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 9.0   # High need + event risk
                elif current_morale < 60 or morale_event_risk > 0.3:
                    base_reward += 6.0   # Medium need + moderate event risk
                else:
                    base_reward += 1.0   # Low need
                    
            elif role == 'boxer':
                # Need boxers when defense is low OR high defense event risk OR food is low
                if current_defense < 30 or defense_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 10.0  # High need + event risk
                elif current_defense < 60 or defense_event_risk > 0.3:
                    base_reward += 6.0   # Medium need + moderate event risk
                else:
                    base_reward += 1.0   # Low need
                    
            else:  # jobless or unknown
                # Only save jobless if colony is very small OR food is very low
                if survivor_count < 5 or current_food < max_food * 0.2:
                    base_reward += 3.0  # Desperate need
                else:
                    base_reward += 0.0  # No need
            
            # Colony size bonus (only for very small colonies)
            if survivor_count < 5:
                base_reward += 3.0  # Desperately need anyone
            elif survivor_count < 10:
                base_reward += 1.0  # Still need some people
                
            return base_reward
        else:
            # Penalty for saving zombies
            return -15.0
    
    def _calculate_squish_reward(self):
        """Calculate reward for squishing"""
        if self.current_humanoid.is_zombie() or self.current_humanoid.is_corpse():
            return 3.0  # Good job eliminating threats
        else:
            return -8.0  # Very bad - killed innocent people
    
    def _calculate_scram_reward(self):
        """Calculate reward for ending the recruitment session - prioritize survival and stats"""
        van_survivors = [h for h in self.scorekeeper.van_list if not h.is_zombie()]
        zombies_in_van = len(self.scorekeeper.van_list) - len(van_survivors)
        
        print(f"SCRAM: Van has {len(van_survivors)} survivors, {zombies_in_van} zombies")
        
        if zombies_in_van > 0:
            return -100.0  # Massive penalty - zombies kill the colony
        
        if not van_survivors:
            return -30.0  # Big penalty for coming back empty-handed
        
        # Calculate role-based survival value (what actually helps colony survive)
        role_values = {
            'doctor': 8.0, 'scientist': 7.0, 'fireman': 6.0, 'officer': 6.0,
            'technician': 5.0, 'therapist': 4.0, 'performer': 3.0, 'boxer': 4.0
        }
        
        # Calculate total survival value considering both role and individual stats
        total_survival_value = 0
        for h in van_survivors:
            role_value = role_values.get(h.profession, 2.0)
            # Add individual stat bonuses (higher stats = better survival)
            stat_bonus = (h.medicine + h.technology + h.defense + h.agriculture + h.morale) * 0.1
            total_survival_value += role_value + stat_bonus
        
        # Reward based on strategic value, not just numbers
        survivor_count_bonus = len(van_survivors) * 5.0  # Reduced - quality over quantity
        survival_value_bonus = total_survival_value * 1.0  # Increased - strategic value matters more
        time_bonus = (self.scorekeeper.remaining_time / self.scorekeeper.shift_len) * 2.0  # Efficiency bonus
        capacity_bonus = (len(van_survivors) / self.scorekeeper.capacity) * 2.0  # Using van well
        
        total_reward = survivor_count_bonus + survival_value_bonus + time_bonus + capacity_bonus
        print(f"SCRAM reward breakdown: survivors={survivor_count_bonus}, survival_value={survival_value_bonus}, time={time_bonus}, capacity={capacity_bonus}, total={total_reward}")
        
        return total_reward
    
    def _process_scram(self):
        """Process the van contents and update colony stats"""
        van_survivors = [h for h in self.scorekeeper.van_list if not h.is_zombie()]
        
        # Simulate colony stat improvements based on rescued survivors and their actual roles
        for survivor in van_survivors:
            self.colony_stats['population'] += 1
            
            # Role-based stat contributions (realistic based on professions)
            # Note: Survivor objects use 'profession' instead of 'role'
            role = survivor.profession
            if role == 'doctor':
                self.colony_stats['medicine'] += random.randint(3, 6)
                self.colony_stats['morale'] += random.randint(1, 3)
            elif role == 'scientist':
                self.colony_stats['technology'] += random.randint(3, 6)
                self.colony_stats['medicine'] += random.randint(1, 2)
            elif role == 'fireman':
                self.colony_stats['defense'] += random.randint(2, 4)
                self.colony_stats['agriculture'] += random.randint(1, 2)
            elif role == 'officer':
                self.colony_stats['defense'] += random.randint(3, 5)
                self.colony_stats['morale'] += random.randint(1, 2)
            elif role == 'technician':
                self.colony_stats['technology'] += random.randint(2, 4)
                self.colony_stats['defense'] += random.randint(1, 2)
            elif role == 'therapist':
                self.colony_stats['morale'] += random.randint(3, 6)
                self.colony_stats['medicine'] += random.randint(1, 2)
            elif role == 'performer':
                self.colony_stats['morale'] += random.randint(2, 5)
            elif role == 'boxer':
                self.colony_stats['defense'] += random.randint(1, 3)
                self.colony_stats['morale'] += random.randint(1, 2)
            else:  # jobless or unknown
                # Still contribute something random
                self.colony_stats['agriculture'] += random.randint(1, 3)
                self.colony_stats['morale'] += random.randint(1, 2)
        
        # Apply caps
        for stat in ['medicine', 'agriculture', 'technology', 'defense']:
            self.colony_stats[stat] = min(self.colony_stats[stat], 100)
        self.colony_stats['morale'] = min(self.colony_stats['morale'], 100)
        self.colony_stats['population'] = min(self.colony_stats['population'], 50)
        
        # Clear the van list after processing
        self.scorekeeper.van_list.clear()
        # Also clear ambulance counts
        self.scorekeeper.ambulance = {"zombie": 0, "injured": 0, "healthy": 0}
    
    def get_colony_summary(self):
        """Get current colony state for debugging"""
        return {
            'decisions_made': self.decisions_made,
            'van_size': len(self.scorekeeper.van_list),
            'colony_stats': self.colony_stats.copy(),
            'time_remaining': self.scorekeeper.remaining_time,
            'total_saved': len([h for h in self.scorekeeper.van_list if not h.is_zombie()]),
            'zombies_in_van': len([h for h in self.scorekeeper.van_list if h.is_zombie()])
        }
    
    def print_summary(self):
        """Print episode summary"""
        summary = self.get_colony_summary()
        print(f"Episode Summary:")
        print(f"  Decisions Made: {summary['decisions_made']}")
        print(f"  Van Contents: {summary['total_saved']} survivors, {summary['zombies_in_van']} zombies")
        print(f"  Colony Stats: {summary['colony_stats']}")
        print(f"  Time Remaining: {summary['time_remaining']}")
    
    def get_ai_summary(self):
        """Get a formatted summary of AI decisions"""
        summary = []
        
        # Count saved by role and status
        saved_counts = {}
        for decision in self.ai_decisions['saved']:
            key = f"{decision['role']} ({decision['status']})"
            saved_counts[key] = saved_counts.get(key, 0) + 1
        
        # Count squished by role and status
        squished_counts = {}
        for decision in self.ai_decisions['squished']:
            key = f"{decision['role']} ({decision['status']})"
            squished_counts[key] = squished_counts.get(key, 0) + 1
        
        # Count skipped by role and status
        skipped_counts = {}
        for decision in self.ai_decisions['skipped']:
            key = f"{decision['role']} ({decision['status']})"
            if 'reason' in decision:
                key += f" ({decision['reason']})"
            skipped_counts[key] = skipped_counts.get(key, 0) + 1
        
        # Build summary text
        if saved_counts:
            saved_text = []
            for key, count in saved_counts.items():
                if count == 1:
                    saved_text.append(f"1 {key}")
                else:
                    saved_text.append(f"{count} {key}s")
            summary.append(f"SAVED: {', '.join(saved_text)}")
        
        if squished_counts:
            squished_text = []
            for key, count in squished_counts.items():
                if count == 1:
                    squished_text.append(f"1 {key}")
                else:
                    squished_text.append(f"{count} {key}s")
            summary.append(f"SQUISHED: {', '.join(squished_text)}")
        
        if skipped_counts:
            skipped_text = []
            for key, count in skipped_counts.items():
                if count == 1:
                    skipped_text.append(f"1 {key}")
                else:
                    skipped_text.append(f"{count} {key}s")
            summary.append(f"SKIPPED: {', '.join(skipped_text)}")
        
        summary.append(f"Total decisions: {self.ai_decisions['total_decisions']}")
        
        return summary
    
    def get_total_ai_decisions(self):
        """Get total number of decisions made by AI"""
        return (len(self.ai_decisions['saved']) + 
                len(self.ai_decisions['squished']) + 
                len(self.ai_decisions['skipped']))

# Train the model
if __name__ == "__main__":
    print("--- Starting Simple Recruitment RL Training ---")
    
    # Create environment  
    data_parser = DataParser('../data', 'metadata.csv')
    shift_length = 720
    capacity = 6  # Default van capacity
    max_decisions = 50  # Limit decisions per episode
    scorekeeper = ScoreKeeper(shift_length, capacity)
    env = SimpleRecruitmentEnvironment(data_parser, scorekeeper, max_decisions=max_decisions)
    
    print("Environment created successfully!")
    
    # Test the environment first
    print("\n--- Testing Environment ---")
    obs, _ = env.reset()
    print(f"Initial observation shape: {obs.shape}")
    print(f"Initial observation: {obs}")
    
    for step in range(5):
        action = env.action_space.sample()  # Random action
        obs, reward, done, _, info = env.step(action)
        print(f"Step {step}: Action={action}, Reward={reward:.2f}, Done={done}, Info={info}")
        if done:
            break
    
    env.print_summary()
    
    # Train the model
    print("\n--- Starting Model Training ---")
    model = PPO("MlpPolicy", env, verbose=1)
    model.learn(total_timesteps=1000000)
    
    # Save the model
    model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'simple_recruitment_rl_model.zip')
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    model.save(model_path)
    print(f"Model saved to {model_path}")
    
    # Test the trained model
    print("\n--- Testing Trained Model ---")
    obs, _ = env.reset()
    total_reward = 0
    for step in range(max_decisions):
        action, _ = model.predict(obs, deterministic=True)
        obs, reward, done, _, info = env.step(action)
        total_reward += reward
        if done:
            print(f"Episode ended after {step+1} steps with total reward: {total_reward:.2f}")
            env.print_summary()
            break
    
    print("Training and testing complete!")
