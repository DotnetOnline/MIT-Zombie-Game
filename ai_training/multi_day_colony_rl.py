import gymnasium as gym
import numpy as np
import random
import os
import sys
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv, SubprocVecEnv
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import VecTransposeImage

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from endpoints.data_parser import DataParser
from gameplay.scorekeeper import ScoreKeeper
from gameplay.survivors import Survivor
from gameplay.role_stats import generate_stats
from ui_elements.management import Managment
from ui_elements.headless_ui import DummyWidget, DummyFrame, DummyRoot
import tkinter as tk

class MultiDayColonyEnvironment(gym.Env):
    """
    Multi-day colony management environment that uses existing functions
    Handles recruitment, auto-assignment, daily events, and colony progression
    """
    
    def __init__(self, data_parser, max_days=10):
        super().__init__()
        self.data_parser = data_parser
        self.max_days = max_days
        
        # Action space: 0=skip, 1=save, 2=squish, 3=scram
        self.action_space = gym.spaces.Discrete(4)
        
        # Enhanced observation space for multi-day management:
        # [0-3]: humanoid status (healthy, injured, zombie, corpse)
        # [4-10]: humanoid role (doctor, scientist, fireman, officer, boxer, technician, therapist, performer, jobless)
        # [11]: van count
        # [12]: van capacity remaining
        # [13]: time remaining (normalized 0-1)
        # [14-18]: colony stats (medicine, agriculture, tech, defense, morale)
        # [19]: population count (normalized)
        # [20-24]: event probabilities (medicine, morale, agriculture, technology, defense)
        # [25]: current food storage (normalized 0-1)
        # [26]: current morale (normalized 0-1)
        # [27]: predicted food cost for next day (normalized 0-1)
        # [28]: predicted morale cost for next day (normalized 0-1)
        # [29]: current day number (normalized)
        # [30]: days remaining (normalized)
        # [31]: total colony value (normalized)
        self.observation_space = gym.spaces.Box(
            low=0, high=1000, shape=(32,), dtype=np.float32
        )
        
        # Role mapping for observation encoding
        self.role_mapping = {
            'doctor': 0, 'scientist': 1, 'fireman': 2, 'officer': 3, 
            'boxer': 4, 'technician': 5, 'therapist': 6, 'performer': 7, 'jobless': 8
        }
        
        # Initialize components
        self.scorekeeper = None
        self.management = None
        self.current_humanoid = None
        self.current_day = 1
        self.total_reward = 0.0
        
        # Track decisions for reporting
        self.ai_decisions = {
            'saved': [],
            'squished': [],
            'skipped': [],
            'total_decisions': 0
        }
        
    def reset(self, seed=None, options=None):
        """Reset environment for new multi-day episode"""
        super().reset(seed=seed)
        
        # Reset components
        self.scorekeeper = ScoreKeeper()
        self.data_parser.reset()
        
        # Create headless management system
        root = DummyRoot()
        main_frame = DummyFrame()
        management_frame = DummyFrame()
        
        self.management = Managment(
            root=root,
            main_frame=main_frame,
            management_frame=management_frame,
            show_main_callback=lambda: None,
            scorekeeper=self.scorekeeper
        )
        
        # Clear survivor list and start fresh
        from gameplay.survivors import survivor_list
        survivor_list.clear()
        
        # Reset episode state
        self.current_day = 1
        self.total_reward = 0.0
        self.current_humanoid = None
        
        # Reset AI decision tracking
        self.ai_decisions = {
            'saved': [],
            'squished': [],
            'skipped': [],
            'total_decisions': 0
        }
        
        # Get first humanoid for recruitment
        self._get_next_humanoid()
        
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
    
    def _get_observation(self):
        """Create comprehensive observation vector for multi-day management"""
        obs = np.zeros(32, dtype=np.float32)
        
        if self.current_humanoid is not None:
            # Humanoid state (what player sees)
            obs[0] = 1.0 if self.current_humanoid.is_healthy() else 0.0
            obs[1] = 1.0 if self.current_humanoid.is_injured() else 0.0  
            obs[2] = 1.0 if self.current_humanoid.is_zombie() else 0.0
            obs[3] = 1.0 if self.current_humanoid.is_corpse() else 0.0
            
            # Humanoid role (one-hot encoded)
            role = self.current_humanoid.role.lower()
            if role in self.role_mapping:
                obs[4 + self.role_mapping[role]] = 1.0
        
        # Van information
        obs[11] = len(self.scorekeeper.van_list)
        obs[12] = self.scorekeeper.capacity - len(self.scorekeeper.van_list)
        obs[13] = self.scorekeeper.remaining_time / self.scorekeeper.shift_len
        
        # Colony stats (normalized to 0-100 range)
        obs[14] = self.management.accumulated_stats.get('Medicine', 0) / 100.0
        obs[15] = self.management.accumulated_stats.get('Agriculture', 0) / 100.0
        obs[16] = self.management.accumulated_stats.get('Technology', 0) / 100.0
        obs[17] = self.management.accumulated_stats.get('Defense', 0) / 100.0
        obs[18] = self.management.accumulated_stats.get('Morale', 0) / 100.0
        obs[19] = min(len(self.management.get_all_survivors()) / 50.0, 1.0)
        
        # Event probabilities
        event_probs = self._get_real_event_probabilities()
        obs[20] = event_probs['Medicine']
        obs[21] = event_probs['Morale']
        obs[22] = event_probs['Agriculture']
        obs[23] = event_probs['Technology']
        obs[24] = event_probs['Defense']
        
        # Food and morale information
        obs[25] = self.management.total_food_storage / self.management.max_food_storage
        obs[26] = self.management.morale / 100.0
        
        # Predicted costs for next day
        survivor_count = len(self.management.get_all_survivors())
        predicted_food_cost = survivor_count * self.management.food_cost_per_survivor
        obs[27] = min(predicted_food_cost / self.management.max_food_storage, 1.0)
        
        predicted_morale_cost = 2 * survivor_count
        obs[28] = min(predicted_morale_cost / 100.0, 1.0)
        
        # Time and progression
        obs[29] = min(self.current_day / 30.0, 1.0)
        obs[30] = min((self.max_days - self.current_day) / self.max_days, 1.0)
        
        # Total colony value
        total_value = sum(self.management.accumulated_stats.values())
        obs[31] = min(total_value / 500.0, 1.0)
        
        return obs
    
    def _get_real_event_probabilities(self):
        """Get real event probabilities from management object"""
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
        event_threshold = pow(2, self.current_day + 1)
        
        event_probs = {}
        for stat in ["Medicine", "Morale", "Agriculture", "Technology", "Defense"]:
            gain = daily_gains.get(stat, 0)
            if event_threshold > 0:
                chance = max(0, 1 - (gain / event_threshold))
            else:
                chance = 1.0
            event_probs[stat] = chance
        
        return event_probs
    
    def step(self, action):
        """Execute action and return result"""
        reward = 0.0
        terminated = False
        info = {}
        
        if self.current_humanoid is None:
            action = 3  # Force SCRAM if no more humanoids
            info['end_reason'] = 'no_more_humanoids'

        # Force scram if van is full
        if len(self.scorekeeper.van_list) >= self.scorekeeper.capacity:
            action = 3
            info['end_reason'] = 'van_full'
        
        # Execute action
        if action == 0:  # skip
            self.scorekeeper.map_do_action(2, self.current_humanoid)
            reward = self._calculate_skip_reward()
            info['action'] = 'skip'
            if self.current_humanoid:
                self.ai_decisions['skipped'].append({
                    'role': self.current_humanoid.role,
                    'status': self._get_humanoid_status(self.current_humanoid)
                })
        elif action == 1:  # save  
            self.scorekeeper.map_do_action(0, self.current_humanoid)
            reward = self._calculate_save_reward()
            info['action'] = 'save'
            if self.current_humanoid:
                self.ai_decisions['saved'].append({
                    'role': self.current_humanoid.role,
                    'status': self._get_humanoid_status(self.current_humanoid)
                })
        elif action == 2:  # squish
            self.scorekeeper.map_do_action(1, self.current_humanoid)
            reward = self._calculate_squish_reward()
            info['action'] = 'squish'
            if self.current_humanoid:
                self.ai_decisions['squished'].append({
                    'role': self.current_humanoid.role,
                    'status': self._get_humanoid_status(self.current_humanoid)
                })
        elif action == 3:  # scram
            reward = self._calculate_scram_reward()
            info['action'] = 'scram'
            
            # Process the van and start management phase
            self._process_recruitment_phase()
            
            # Auto-assign survivors using existing function
            self.management.auto_assign_roles()
            
            # Handle daily events using existing function
            self.management.handle_events()
            
            # Advance to next day
            self.current_day += 1
            
            # Check if episode should end
            if self.current_day > self.max_days:
                terminated = True
                info['end_reason'] = 'max_days_reached'
            else:
                # Start next recruitment phase
                self._start_new_recruitment_phase()
        
        self.ai_decisions['total_decisions'] += 1
        self.total_reward += reward
        
        # Get next humanoid if not terminated
        if not terminated and action != 3:
            self._get_next_humanoid()
            
            # Check if we should force scram
            if self.current_humanoid is None:
                action = 3
                info['end_reason'] = 'no_more_humanoids'
        
        return self._get_observation(), reward, terminated, False, info
    
    def _process_recruitment_phase(self):
        """Process van contents and add survivors to colony"""
        van_survivors = [h for h in self.scorekeeper.van_list if not h.is_zombie()]
        
        for humanoid in van_survivors:
            # Create survivor with stats based on role
            role = humanoid.role
            stats = generate_stats(role, 1)
            
            survivor = Survivor(
                profession=role,
                medicine=stats['medicine'],
                morale=stats['morale'],
                agriculture=stats['agriculture'],
                technology=stats['technology'],
                defense=stats['defense'],
                icon_path=humanoid.icon
            )
            
            # Add to survivor list
            from gameplay.survivors import survivor_list
            survivor_list.append(survivor)
        
        # Clear van
        self.scorekeeper.van_list.clear()
    
    def _start_new_recruitment_phase(self):
        """Start a new recruitment phase for the next day"""
        # Reset scorekeeper for new recruitment session
        self.scorekeeper.reset()
        
        # Get first humanoid
        self._get_next_humanoid()
        
        # Reset AI decision tracking for new day
        self.ai_decisions = {
            'saved': [],
            'squished': [],
            'skipped': [],
            'total_decisions': 0
        }
    
    def _calculate_skip_reward(self):
        """Calculate reward for skipping"""
        return -0.1  # Small penalty for indecision
    
    def _calculate_save_reward(self):
        """Calculate reward for saving - prioritize colony needs and event risks"""
        if self.current_humanoid.is_healthy() or self.current_humanoid.is_injured():
            base_reward = 5.0
            role = self.current_humanoid.role
            
            # Get colony state
            current_medicine = self.management.accumulated_stats.get('Medicine', 0)
            current_agriculture = self.management.accumulated_stats.get('Agriculture', 0)
            current_technology = self.management.accumulated_stats.get('Technology', 0)
            current_defense = self.management.accumulated_stats.get('Defense', 0)
            current_morale = self.management.accumulated_stats.get('Morale', 0)
            current_food = self.management.total_food_storage
            max_food = self.management.max_food_storage
            survivor_count = len(self.management.get_all_survivors())
            
            # Get event probabilities
            event_probs = self._get_real_event_probabilities()
            med_event_risk = event_probs['Medicine']
            morale_event_risk = event_probs['Morale']
            agri_event_risk = event_probs['Agriculture']
            tech_event_risk = event_probs['Technology']
            defense_event_risk = event_probs['Defense']
            
            # Strategic role bonuses based on colony needs AND event risks
            if role == 'doctor':
                if current_medicine < 30 or med_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 15.0
                elif current_medicine < 60 or med_event_risk > 0.3:
                    base_reward += 10.0
                else:
                    base_reward += 3.0
                    
            elif role == 'scientist':
                if current_technology < 30 or tech_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 13.0
                elif current_technology < 60 or tech_event_risk > 0.3:
                    base_reward += 9.0
                else:
                    base_reward += 3.0
                    
            elif role == 'fireman':
                if current_defense < 30 or defense_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 12.0
                elif current_defense < 60 or defense_event_risk > 0.3:
                    base_reward += 8.0
                else:
                    base_reward += 2.0
                    
            elif role == 'officer':
                if current_defense < 30 or current_morale < 40 or defense_event_risk > 0.5 or morale_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 12.0
                elif current_defense < 60 or current_morale < 70 or defense_event_risk > 0.3 or morale_event_risk > 0.3:
                    base_reward += 8.0
                else:
                    base_reward += 2.0
                    
            elif role == 'technician':
                if current_technology < 30 or tech_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 11.0
                elif current_technology < 60 or tech_event_risk > 0.3:
                    base_reward += 7.0
                else:
                    base_reward += 2.0
                    
            elif role == 'therapist':
                if current_morale < 30 or morale_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 11.0
                elif current_morale < 60 or morale_event_risk > 0.3:
                    base_reward += 7.0
                else:
                    base_reward += 2.0
                    
            elif role == 'performer':
                if current_morale < 30 or morale_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 9.0
                elif current_morale < 60 or morale_event_risk > 0.3:
                    base_reward += 6.0
                else:
                    base_reward += 1.0
                    
            elif role == 'boxer':
                if current_defense < 30 or defense_event_risk > 0.5 or current_food < max_food * 0.3:
                    base_reward += 10.0
                elif current_defense < 60 or defense_event_risk > 0.3:
                    base_reward += 6.0
                else:
                    base_reward += 1.0
                    
            else:  # jobless or unknown
                if survivor_count < 5 or current_food < max_food * 0.2:
                    base_reward += 3.0
                else:
                    base_reward += 0.0
            
            # Colony size bonus (only for very small colonies)
            if survivor_count < 5:
                base_reward += 3.0
            elif survivor_count < 10:
                base_reward += 1.0
                
            return base_reward
        else:
            return -15.0
    
    def _calculate_squish_reward(self):
        """Calculate reward for squishing"""
        if self.current_humanoid.is_zombie() or self.current_humanoid.is_corpse():
            return 3.0
        else:
            return -8.0
    
    def _calculate_scram_reward(self):
        """Calculate reward for ending recruitment session"""
        van_survivors = [h for h in self.scorekeeper.van_list if not h.is_zombie()]
        zombies_in_van = len(self.scorekeeper.van_list) - len(van_survivors)
        
        if zombies_in_van > 0:
            return -100.0
        
        if not van_survivors:
            return -30.0
        
        # Calculate strategic value
        role_values = {
            'doctor': 8.0, 'scientist': 7.0, 'fireman': 6.0, 'officer': 6.0,
            'technician': 5.0, 'therapist': 4.0, 'performer': 3.0, 'boxer': 4.0
        }
        
        total_survival_value = 0
        for h in van_survivors:
            role_value = role_values.get(h.role, 2.0)
            total_survival_value += role_value
        
        # Reward based on strategic value
        survivor_count_bonus = len(van_survivors) * 5.0
        survival_value_bonus = total_survival_value * 1.0
        time_bonus = (self.scorekeeper.remaining_time / self.scorekeeper.shift_len) * 2.0
        capacity_bonus = (len(van_survivors) / self.scorekeeper.capacity) * 2.0
        
        total_reward = survivor_count_bonus + survival_value_bonus + time_bonus + capacity_bonus
        
        return total_reward
    
    def get_ai_summary(self):
        """Get summary of AI decisions for this episode"""
        summary = []
        
        if self.ai_decisions['saved']:
            saved_summary = []
            for decision in self.ai_decisions['saved']:
                saved_summary.append(f"{decision['status']} {decision['role']}")
            summary.append(f"Saved: {', '.join(saved_summary)}")
        
        if self.ai_decisions['squished']:
            squished_summary = []
            for decision in self.ai_decisions['squished']:
                squished_summary.append(f"{decision['status']} {decision['role']}")
            summary.append(f"Squished: {', '.join(squished_summary)}")
        
        if self.ai_decisions['skipped']:
            skipped_summary = []
            for decision in self.ai_decisions['skipped']:
                skipped_summary.append(f"{decision['status']} {decision['role']}")
            summary.append(f"Skipped: {', '.join(skipped_summary)}")
        
        return summary
    
    def get_total_ai_decisions(self):
        """Get total number of decisions made by AI"""
        return (len(self.ai_decisions['saved']) + 
                len(self.ai_decisions['squished']) + 
                len(self.ai_decisions['skipped']))

if __name__ == "__main__":
    print("Building Multi-Day Colony RL!")
    
    # Initialize data parser
    data_parser = DataParser('../data')
    
    print("--- Starting Multi-Day Colony RL Training ---")
    
    # Create environment
    env = MultiDayColonyEnvironment(data_parser, max_days=5)
    print("Environment created successfully!")
    
    # Test environment
    print("\n--- Testing Environment ---")
    obs = env.reset()
    print(f"Initial observation shape: {obs[0].shape}")
    print(f"Initial observation: {obs[0]}")
    
    # Test a few steps
    for i in range(3):
        action = random.randint(0, 3)
        obs, reward, done, truncated, info = env.step(action)
        print(f"Step {i}: Action={action}, Reward={reward:.2f}, Done={done}, Info={info}")
        if done:
            break
    
    print("\n--- Starting Model Training ---")
    
    # Create model
    model = PPO("MlpPolicy", env, verbose=1, learning_rate=0.0003, n_steps=2048, batch_size=64, n_epochs=10, gamma=0.99, gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, vf_coef=0.5, max_grad_norm=0.5)
    
    # Train model
    model.learn(total_timesteps=100000)
    
    # Save model
    model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'multi_day_colony_rl_model.zip')
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    model.save(model_path)
    print(f"Model saved to {model_path}")
    
    # Test trained model
    print("\n--- Testing Trained Model ---")
    obs = env.reset()
    total_reward = 0
    steps = 0
    
    while steps < 100:
        action, _ = model.predict(obs, deterministic=True)
        obs, reward, done, truncated, info = env.step(action)
        total_reward += reward
        steps += 1
        
        if done:
            break
    
    print(f"Episode ended after {steps} steps with total reward: {total_reward:.2f}")
    print("Training and testing complete!") 