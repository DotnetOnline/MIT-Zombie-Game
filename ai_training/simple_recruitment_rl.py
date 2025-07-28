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
    def __init__(self, data_parser, scorekeeper, max_decisions=100):
        import copy
        super().__init__()
        self.data_parser = data_parser
        # Use a deep copy so RL does not affect main game state
        self.scorekeeper = copy.deepcopy(scorekeeper)
        self.max_decisions = max_decisions
        
        # Action space: 0=skip, 1=save, 2=squish, 3=scram
        self.action_space = spaces.Discrete(4)
        
        # Enhanced observation space with actual survivor roles:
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
        obs[14] = self.colony_stats['medicine'] / 100.0
        obs[15] = self.colony_stats['agriculture'] / 100.0  
        obs[16] = self.colony_stats['technology'] / 100.0
        obs[17] = self.colony_stats['defense'] / 100.0
        obs[18] = self.colony_stats['morale'] / 100.0
        obs[19] = min(self.colony_stats['population'] / 50.0, 1.0)  # cap at 50
        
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
        """Calculate reward for saving - now considering actual roles"""
        if self.current_humanoid.is_healthy() or self.current_humanoid.is_injured():
            # Base reward for saving a human
            base_reward = 5.0
            
            # Bonus based on current colony needs and survivor role
            role = self.current_humanoid.role
            
            # Role-based bonuses
            if role == 'doctor' and self.colony_stats['medicine'] < 50:
                base_reward += 3.0  # High value for doctors when medicine is low
            elif role == 'scientist' and self.colony_stats['technology'] < 50:
                base_reward += 3.0  # High value for scientists when tech is low
            elif role == 'fireman' and self.colony_stats['defense'] < 50:
                base_reward += 2.5  # Firemen help with defense
            elif role == 'officer' and self.colony_stats['defense'] < 50:
                base_reward += 2.5  # Officers help with defense
            elif role == 'technician' and self.colony_stats['technology'] < 50:
                base_reward += 2.0  # Technicians help with tech
            elif role == 'therapist' and self.colony_stats['morale'] < 70:
                base_reward += 2.0  # Therapists help with morale
            elif role == 'performer' and self.colony_stats['morale'] < 70:
                base_reward += 1.5  # Performers help with morale
            
            # If colony is small, saving anyone is extra valuable
            if self.colony_stats['population'] < 5:
                base_reward += 2.0
                
            return base_reward
        else:
            # Big penalty for saving zombies/corpses
            return -10.0
    
    def _calculate_squish_reward(self):
        """Calculate reward for squishing"""
        if self.current_humanoid.is_zombie() or self.current_humanoid.is_corpse():
            return 3.0  # Good job eliminating threats
        else:
            return -8.0  # Very bad - killed innocent people
    
    def _calculate_scram_reward(self):
        """Calculate reward for ending the recruitment session"""
        van_survivors = [h for h in self.scorekeeper.van_list if not h.is_zombie()]
        zombies_in_van = len(self.scorekeeper.van_list) - len(van_survivors)
        
        print(f"SCRAM: Van has {len(van_survivors)} survivors, {zombies_in_van} zombies")
        
        if zombies_in_van > 0:
            return -50.0  # Huge penalty for bringing back zombies
        
        if not van_survivors:
            return -20.0  # Big penalty for coming back empty-handed
        
        # Reward based on van efficiency and timing
        survivor_bonus = len(van_survivors) * 8.0
        time_bonus = (self.scorekeeper.remaining_time / self.scorekeeper.shift_len) * 5.0
        capacity_bonus = (len(van_survivors) / self.scorekeeper.capacity) * 5.0
        
        total_reward = survivor_bonus + time_bonus + capacity_bonus
        print(f"SCRAM reward breakdown: survivors={survivor_bonus}, time={time_bonus}, capacity={capacity_bonus}, total={total_reward}")
        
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
    model.learn(total_timesteps=50000)
    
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
