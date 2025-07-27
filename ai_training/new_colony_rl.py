#!/usr/bin/env python3
"""
Colony RL - Starting from scratch
Simple RL for colony management game with automated
"""
import sys
import os
# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import headless UI first to mock messagebox
from ui_elements.headless_ui import create_headless_ui_elements, DummyMessageBox

# Basic RL imports
import numpy as np
import gymnasium as gym
from gymnasium import spaces
from stable_baselines3 import PPO  # Using PPO like the original

# Game imports
from endpoints.data_parser import DataParser
from gameplay.scorekeeper import ScoreKeeper
from gameplay.survivors import survivor_list
from gameplay.enums import ActionCost
from ui_elements.management import Managment

print("Building Colony RL from scratch!")
print("Imports ready - building environment with management...")

class ColonyEnvironment(gym.Env):
    """
    RL Environment for colony management game.
    This environment acts as an interface to the core game logic,
    primarily managed by the `Managment` class.
    """
    def __init__(self, data_parser, scorekeeper, max_days=5):
        super().__init__()
        
        self.data_parser = data_parser
        self.scorekeeper = scorekeeper
        self.max_days = max_days
        
        # Create dummy UI elements for headless operation
        # ui_elements = create_headless_ui_elements()
        
        
        # Instantiate the core game management logic
        # We pass None for UI elements as they are not needed for the simulation
        self.management = Managment(
            root=None, main_frame=None, management_frame=None, 
            show_main_callback=lambda: None, scorekeeper=self.scorekeeper
        )
        
        
        # Add all the UI elements to the management object so it can access them
        for element_name, element in ui_elements.items():
            if element_name not in ['root', 'main_frame', 'management_frame']:
                setattr(self.management, element_name, element)
        
        # Action space: 0=skip, 1=save, 2=squish, 3=scram
        self.action_space = spaces.Discrete(4)
        
        # Expanded Observation space: 
        # [0-3]: humanoid status (4)
        # [4-7]: van count, capacity, time, colony size (4)
        # [8]: avg morale (1)
        # [9]: current food storage (1)
        # [10]: max food storage (1)
        # [11-15]: total medicine, ag, tech, def, morale stats (5)
        self.observation_space = spaces.Box(
            low=0, high=10000, shape=(16,), dtype=np.float32
        )
        
        self.current_humanoid = None
        
    def reset(self, seed=None, options=None):
        """Reset environment for new multi-day episode"""
        super().reset(seed=seed)
        
        # Hard reset for a new game by re-initializing the management class
        self.scorekeeper.reset()
        self.management = Managment(
            root=None, main_frame=None, management_frame=None, 
            show_main_callback=lambda: None, scorekeeper=self.scorekeeper
        )
        self.data_parser.reset()
        survivor_list.clear()
        
        # Start the first day
        self._start_new_day()
        
        return self._get_observation(), {}

    def _start_new_day(self):
        """Resets daily state, but keeps colony intact."""
        self.scorekeeper.remaining_time = self.scorekeeper.shift_len
        self.scorekeeper.van_list.clear()
        self.scorekeeper.ambulance = {"zombie": 0, "injured": 0, "healthy": 0}
        self._get_next_humanoid()

    def _get_next_humanoid(self):
        """Get next humanoid to evaluate"""
        try:
            self.current_humanoid = self.data_parser.get_random()
        except (ValueError, IndexError): # Added IndexError for empty unvisited list
            # No more humanoids
            self.current_humanoid = None
    
    def _get_observation(self):
        """Create observation vector by reading from the management class."""
        obs = np.zeros(16, dtype=np.float32)
        
        if self.current_humanoid is not None:
            # Humanoid state (what player sees)
            obs[0] = 1.0 if self.current_humanoid.is_healthy() else 0.0
            obs[1] = 1.0 if self.current_humanoid.is_injured() else 0.0  
            obs[2] = 1.0 if self.current_humanoid.is_zombie() else 0.0
            obs[3] = 1.0 if self.current_humanoid.is_corpse() else 0.0
        
        # Game state (what player tracks)
        obs[4] = len(self.scorekeeper.van_list)
        obs[5] = self.scorekeeper.capacity
        obs[6] = self.scorekeeper.remaining_time
        obs[7] = len(self.management.get_all_survivors())
        
        # Colony management stats from the `management` object
        all_survivors = self.management.get_all_survivors()
        if all_survivors:
            total_morale = sum(getattr(s, 'morale', 10) for s in all_survivors)
            obs[8] = total_morale / len(all_survivors)
        else:
            obs[8] = 0.0
        
        obs[9] = self.management.total_food_storage
        obs[10] = self.management.max_food_storage
        
        # Accumulated stats for skill tree progression
        obs[11] = self.management.accumulated_stats["Medicine"]
        obs[12] = self.management.accumulated_stats["Agriculture"]
        obs[13] = self.management.accumulated_stats["Technology"]
        obs[14] = self.management.accumulated_stats["Defense"]
        obs[15] = self.management.accumulated_stats["Morale"]
        
        return obs

    def step(self, action):
        """Execute action and return result by interfacing with game logic."""
        reward = 0.0
        terminated = False
        info = {}
        
        if self.current_humanoid is None:
            action = 3 # Force SCRAM if no more humanoids
            info['end_reason'] = 'no_more_humanoids'

        # Force scram if van is full
        if len(self.scorekeeper.van_list) >= self.scorekeeper.capacity:
            action = 3
            info['end_reason'] = 'van_full'

        # --- Daily Mission Phase ---
        if action == 0:  # skip
            self.scorekeeper.map_do_action(2, self.current_humanoid)
            reward = self._calculate_skip_reward()
            info['action'] = 'skip'
        elif action == 1:  # save  
            self.scorekeeper.map_do_action(0, self.current_humanoid)
            reward = self._calculate_save_reward()
            info['action'] = 'save'
        elif action == 2:  # squish
            self.scorekeeper.map_do_action(1, self.current_humanoid)
            reward = self._calculate_squish_reward()
            info['action'] = 'squish'
        
        # --- End of Day Phase (SCRAM or Time Up) ---
        is_scram = action == 3
        is_time_up = not terminated and self.scorekeeper.remaining_time <= 0
        
        if is_scram or is_time_up:
            info['action'] = 'scram' if is_scram else 'time_up'
            
            # Calculate mission reward before management phase
            reward += self._calculate_scram_reward()
            if is_time_up:
                reward -= 10 # Penalty for poor time management

            # Capture state before management phase
            state_before = self.get_colony_summary()

            # Execute end-of-day logic using the real game's management class
            self.scorekeeper.scram() # Process the van
            self.management.advance_day() # Run daily updates (food, stats, etc.)
            self.management.auto_assign_idle_roles() # Assign jobs to new/idle survivors

            # Capture state after and calculate management reward
            state_after = self.get_colony_summary()
            management_reward = self._calculate_management_reward(state_before, state_after)
            reward += management_reward
            
            # Check for termination condition
            if self.management.current_day >= self.max_days:
                terminated = True
                info['end_reason'] = 'max_days_reached'
            else:
                # Not terminated, so start the next day's mission
                self._start_new_day()
        
        # Get next humanoid if the day isn't over
        if not is_scram and not is_time_up:
            self._get_next_humanoid()
        
        return self._get_observation(), reward, terminated, False, info
    
    def _calculate_skip_reward(self):
        """Calculate reward for skipping"""
        return -0.1
    
    def _calculate_save_reward(self):
        """Calculate reward for saving"""
        if self.current_humanoid.is_healthy() or self.current_humanoid.is_injured():
            return 5.0 # Increased reward for saving a non-zombie
        else:
            # Big penalty for saving a zombie/corpse
            return -7.5 # Slightly reduced penalty
    
    def _calculate_squish_reward(self):
        """Calculate reward for squishing"""
        if self.current_humanoid.is_zombie() or self.current_humanoid.is_corpse():
            return 2.0 # Increased reward for correct squish
        else:
            return -5.0 # Increased penalty for incorrect squish 
    
    def _calculate_scram_reward(self):
        """Calculate reward for scramming (ending day)"""
        # This reward is now calculated *before* the van is processed by scram
        van_survivors = [h for h in self.scorekeeper.van_list if not h.is_zombie()]
        zombies_in_van = len(self.scorekeeper.van_list) - len(van_survivors)
        
        if zombies_in_van > 0:
            return -50.0 # Heavy penalty for bringing zombies back

        # Penalize ending the day with an empty van
        if not van_survivors:
            return -10.0

        colony_bonus = len(van_survivors) * 5.0
        time_bonus = self.scorekeeper.remaining_time * 0.01
        return colony_bonus + time_bonus

    def _calculate_management_reward(self, state_before, state_after):
        """
        Calculate reward based on the change in colony state
        after the management phase.
        """
        reward = 0.0

        # Reward for increasing food
        food_change = state_after['food_storage'] - state_before['food_storage']
        reward += food_change * 0.1

        # Reward for unlocking skills
        newly_unlocked = len(state_after['unlocked_skills']) - len(state_before['unlocked_skills'])
        reward += newly_unlocked * 15.0

        # Reward for new survivors joining the colony
        new_survivors = state_after['colony_size'] - state_before['colony_size']
        reward += new_survivors * 8.0

        # Big penalty for losing survivors to starvation or other events
        survivors_lost = state_before['total_survivors'] - state_after['total_survivors']
        reward -= survivors_lost * 8.0
        
        # Bonus for surviving the day without losing anyone
        if survivors_lost == 0 and state_before['colony_size'] > 0:
            reward += 5.0

        return reward
    
    def get_colony_summary(self):
        """Get detailed colony state for debugging and reward calculation."""
        all_survivors = self.management.get_all_survivors()
        summary = {
            'day': self.management.current_day,
            'colony_size': len(survivor_list),
            'van_size': len(self.scorekeeper.van_list),
            'total_survivors': len(all_survivors),
            'food_storage': self.management.total_food_storage,
            'max_food_storage': self.management.max_food_storage,
            'accumulated_stats': self.management.accumulated_stats.copy(),
            'unlocked_skills': self.management.unlocked_skills.copy(),
            'total_saved': self.scorekeeper.scorekeeper.get('saved', 0),
            'total_killed': self.scorekeeper.scorekeeper.get('killed', 0),
            'survivors': []
        }
        
        # Get detailed survivor info
        for i, survivor in enumerate(all_survivors):
            survivor_info = {
                'id': i,
                'name': getattr(survivor, 'name', 'Unknown'),
                'profession': getattr(survivor, 'profession', 'Unknown'),
                'current_job': getattr(survivor, 'position', 'Idle'), # From management
                'medicine': getattr(survivor, 'medicine', 0),
                'agriculture': getattr(survivor, 'agriculture', 0),
                'technology': getattr(survivor, 'technology', 0),
                'defense': getattr(survivor, 'defense', 0),
                'morale': getattr(survivor, 'morale', 10),
            }
            summary['survivors'].append(survivor_info)
        
        return summary
    
    def print_colony_summary(self):
        """Print a human-readable colony summary using data from management."""
        summary = self.get_colony_summary()
        
        print("\n" + "="*50)
        print(f"COLONY STATUS REPORT - DAY {summary['day']}")
        print("="*50)
        print(f"Colony Population: {summary['colony_size']} (+{summary['van_size']} in van)")
        print(f"Time Remaining: {self.scorekeeper.remaining_time}")
        print(f"Food Storage: {summary['food_storage']} / {summary['max_food_storage']}")
        print(f"Accumulated Stats: {summary['accumulated_stats']}")
        print(f"Unlocked Skills: {len(summary['unlocked_skills'])}")
        print(f"Total Saved This Game: {summary['total_saved']}")
        print(f"Total Killed This Game: {summary['total_killed']}")
        
        if summary['survivors']:
            print("\nSURVIVOR ROSTER:")
            print("-" * 80)
            print(f"{'ID':<3} {'Name':<15} {'Job':<15} {'Med':<4} {'Agr':<4} {'Tech':<5} {'Def':<4} {'Mor':<4}")
            print("-" * 80)
            
            for surv in summary['survivors']:
                print(f"{surv['id']:<3} {surv['name'][:14]:<15} {surv['current_job'][:14]:<15} "
                      f"{surv['medicine']:<4} {surv['agriculture']:<4} {surv['technology']:<5} "
                      f"{surv['defense']:<4} {surv['morale']:<4}")
        else:
            print("\nNo survivors in colony.")
        
        print("="*50)
    
# Train the model
if __name__ == "__main__":
    # --- Setup Logging ---
    log_dir = os.path.join(os.path.dirname(__file__), "CNN-logs")
    os.makedirs(log_dir, exist_ok=True)
    log_file_path = os.path.join(log_dir, "new_colony_rl_training.log")
    
    # Redirect stdout and stderr to the log file
    sys.stdout = open(log_file_path, 'w')
    sys.stderr = sys.stdout

    print("--- Starting New Colony RL Training Session ---")
    print(f"Logging output to {log_file_path}")
    
    print("Setting up environment for training...")
    
    # Create environment
    data_parser = DataParser('data', 'metadata.csv')
    shift_length = 720
    capacity = 10
    max_days = 50 # Train over more days
    scorekeeper = ScoreKeeper(shift_length, capacity)
    env = ColonyEnvironment(data_parser, scorekeeper, max_days=max_days)
    
    # Instantiate the PPO model
    model = PPO("MlpPolicy", env, verbose=1)
    
    # Train the model
    print("Starting model training...")
    model.learn(total_timesteps=20000) # Increased timesteps for better learning
    
    # Save the trained model
    model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'new_colony_rl_model.zip')
    model.save(model_path)
    
    print(f"Training complete. Model saved to {model_path}")

    # --- Optional: Test the trained model ---
    print("\n--- Testing trained model ---")
    obs, _ = env.reset()
    for _ in range(max_days * 20): # Run for a while
        action, _states = model.predict(obs, deterministic=True)
        obs, reward, done, _, info = env.step(action)
        if info.get('action') == 'scram':
            print(f"\n--- End of Day {env.management.current_day-1} ---")
            env.print_colony_summary()
        if done:
            print("\n--- FINAL EPISODE STATE ---")
            env.print_colony_summary()
            break
    env.close()
    print("Trained model test complete.")