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
from gameplay.humanoid import Humanoid

class SimpleMultiDayEnvironment(gym.Env):
    """
    Simplified multi-day colony management environment
    Uses existing functions but avoids management file issues
    """
    
    def __init__(self, data_parser, max_days=10, max_decisions_per_day=20):
        super().__init__()
        
        self.data_parser = data_parser
        self.max_days = max_days
        self.max_decisions_per_day = max_decisions_per_day
        
        # Colony state
        self.current_day = 1
        self.survivors = []
        self.accumulated_stats = {"Medicine": 0, "Agriculture": 0, "Technology": 0, "Defense": 0, "Morale": 0}
        self.total_food_storage = 100
        self.max_food_storage = 200
        self.morale = 50
        self.food_cost_per_survivor = 5
        
        # Action space: 0=skip, 1=save, 2=squish, 3=scram
        self.action_space = gym.spaces.Discrete(4)
        
        # Observation space: humanoid info + colony state + event probs
        self.observation_space = gym.spaces.Box(
            low=0, high=1, shape=(35,), dtype=np.float32
        )
        
        # Current episode state
        self.current_humanoid = None
        self.decisions_this_day = 0
        self.van_capacity = 8
        self.van_survivors = []
        self.episode_reward = 0
        self.day_rewards = []
        
        # Event probabilities (simplified)
        self.event_probs = {
            "medicine": 0.1,
            "morale": 0.1, 
            "agriculture": 0.1,
            "technology": 0.1,
            "defense": 0.1
        }
        
    def reset(self, seed=None):
        super().reset(seed=seed)
        
        # Reset colony state
        self.current_day = 1
        self.survivors = []
        self.accumulated_stats = {"Medicine": 0, "Agriculture": 0, "Technology": 0, "Defense": 0, "Morale": 0}
        self.total_food_storage = 100
        self.max_food_storage = 200
        self.morale = 50
        self.food_cost_per_survivor = 5
        
        # Reset episode state
        self.current_humanoid = None
        self.decisions_this_day = 0
        self.van_capacity = 8
        self.van_survivors = []
        self.episode_reward = 0
        self.day_rewards = []
        
        # Update event probabilities based on current stats
        self._update_event_probabilities()
        
        # Get first humanoid
        self._get_next_humanoid()
        
        return self._get_observation(), {}
    
    def step(self, action):
        reward = 0
        done = False
        info = {}
        
        if self.current_humanoid is None:
            # End of day
            reward = self._end_day()
            if self.current_day >= self.max_days:
                done = True
            else:
                self._start_new_day()
        else:
            # Process action
            reward = self._process_action(action)
            self.decisions_this_day += 1
            
            # Check if day is over
            if self.decisions_this_day >= self.max_decisions_per_day:
                reward += self._end_day()
                if self.current_day >= self.max_days:
                    done = True
                else:
                    self._start_new_day()
            else:
                self._get_next_humanoid()
        
        self.episode_reward += reward
        
        return self._get_observation(), reward, done, False, info
    
    def _get_observation(self):
        obs = np.zeros(35, dtype=np.float32)
        
        if self.current_humanoid is not None:
            # Humanoid info (0-19)
            role_values = {
                "Doctor": [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "Scientist": [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "Farmer": [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "Fireman": [0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "Officer": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "Technician": [0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "Therapist": [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "Performer": [0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "Zombie": [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "Corpse": [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "Jobless": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "Pharmacist": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
                "Engineer": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
                "Nurse": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0],
                "Chef": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
                "Guard": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0],
                "Mechanic": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
                "Teacher": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0],
                "Artist": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0],
                "Student": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1]
            }
            
            role = self.current_humanoid.role
            if role in role_values:
                obs[0:20] = role_values[role]
            
            # State: 0=normal, 1=injured, 2=zombie, 3=corpse
            state_values = [0, 0, 0, 0]
            if self.current_humanoid.state == "normal":
                state_values[0] = 1
            elif self.current_humanoid.state == "injured":
                state_values[1] = 1
            elif self.current_humanoid.state == "zombie":
                state_values[2] = 1
            elif self.current_humanoid.state == "corpse":
                state_values[3] = 1
        
        # Colony state (20-34)
        obs[20] = self.event_probs["medicine"]
        obs[21] = self.event_probs["morale"]
        obs[22] = self.event_probs["agriculture"]
        obs[23] = self.event_probs["technology"]
        obs[24] = self.event_probs["defense"]
        obs[25] = self.total_food_storage / self.max_food_storage
        obs[26] = self.morale / 100.0
        obs[27] = self.accumulated_stats["Medicine"] / 100.0
        obs[28] = self.accumulated_stats["Agriculture"] / 100.0
        obs[29] = self.accumulated_stats["Technology"] / 100.0
        obs[30] = self.accumulated_stats["Defense"] / 100.0
        obs[31] = self.accumulated_stats["Morale"] / 100.0
        obs[32] = len(self.survivors) / 20.0
        obs[33] = self.current_day / self.max_days
        obs[34] = self.decisions_this_day / self.max_decisions_per_day
        
        return obs
    
    def _process_action(self, action):
        reward = 0
        
        if action == 0:  # Skip
            reward = self._calculate_skip_reward()
        elif action == 1:  # Save
            reward = self._calculate_save_reward()
            if self.current_humanoid.state != "zombie" and self.current_humanoid.state != "corpse":
                # Generate stats for the survivor
                stats = generate_stats(self.current_humanoid.role, 1)
                survivor = Survivor(
                    profession=self.current_humanoid.role,
                    medicine=stats["medicine"],
                    morale=stats["morale"],
                    agriculture=stats["agriculture"],
                    technology=stats["technology"],
                    defense=stats["defense"]
                )
                self.survivors.append(survivor)
                self._update_colony_stats(survivor)
        elif action == 2:  # Squish
            reward = self._calculate_squish_reward()
        elif action == 3:  # Scram
            reward = self._calculate_scram_reward()
            # Add van survivors to colony
            for survivor in self.van_survivors:
                self.survivors.append(survivor)
                self._update_colony_stats(survivor)
            self.van_survivors = []
        
        return reward
    
    def _calculate_skip_reward(self):
        if self.current_humanoid.state == "zombie":
            return -5.0  # Bad to skip zombies
        elif self.current_humanoid.state == "corpse":
            return 0.0  # Neutral to skip corpses
        else:
            return -2.0  # Small penalty for skipping humans
    
    def _calculate_save_reward(self):
        if self.current_humanoid.state == "zombie":
            return -15.0  # Bad to save zombies
        elif self.current_humanoid.state == "corpse":
            return -10.0  # Bad to save corpses
        
        # Base reward for saving humans
        reward = 5.0
        
        # Role-based bonuses
        role = self.current_humanoid.role
        if role == "Doctor":
            if self.accumulated_stats["Medicine"] < 30 or self.event_probs["medicine"] > 0.5:
                reward += 15.0
            elif self.accumulated_stats["Medicine"] < 60:
                reward += 8.0
            else:
                reward += 3.0
        elif role == "Scientist":
            if self.accumulated_stats["Technology"] < 30 or self.event_probs["technology"] > 0.5:
                reward += 12.0
            elif self.accumulated_stats["Technology"] < 60:
                reward += 7.0
            else:
                reward += 3.0
        elif role == "Farmer":
            if self.total_food_storage < self.max_food_storage * 0.3 or self.event_probs["agriculture"] > 0.5:
                reward += 10.0
            elif self.total_food_storage < self.max_food_storage * 0.6:
                reward += 6.0
            else:
                reward += 2.0
        elif role == "Fireman" or role == "Officer":
            if self.accumulated_stats["Defense"] < 30 or self.event_probs["defense"] > 0.5:
                reward += 10.0
            elif self.accumulated_stats["Defense"] < 60:
                reward += 6.0
            else:
                reward += 2.0
        elif role == "Therapist" or role == "Performer":
            if self.morale < 30 or self.event_probs["morale"] > 0.5:
                reward += 8.0
            elif self.morale < 60:
                reward += 5.0
            else:
                reward += 2.0
        elif role == "Jobless":
            if len(self.survivors) < 5 or self.total_food_storage < self.max_food_storage * 0.2:
                reward += 3.0
            else:
                reward += 0.0
        else:
            reward += 3.0  # Default bonus for other roles
        
        # Colony size bonus
        if len(self.survivors) < 5:
            reward += 3.0
        elif len(self.survivors) < 10:
            reward += 1.0
        
        return reward
    
    def _calculate_squish_reward(self):
        if self.current_humanoid.state == "zombie" or self.current_humanoid.state == "corpse":
            return 3.0  # Good to squish zombies/corpses
        else:
            return -8.0  # Bad to squish humans
    
    def _calculate_scram_reward(self):
        if not self.van_survivors:
            return -30.0  # Bad to scram with empty van
        
        reward = 0.0
        
        # Count zombies in van
        zombies = sum(1 for s in self.van_survivors if s.profession == "Zombie")
        if zombies > 0:
            return -100.0  # Very bad to scram with zombies
        
        # Survivor count bonus
        reward += len(self.van_survivors) * 5.0
        
        # Survival value bonus
        role_values = {
            "Doctor": 8.0, "Scientist": 7.0, "Farmer": 6.0, "Fireman": 6.0,
            "Officer": 6.0, "Technician": 5.0, "Therapist": 5.0, "Performer": 4.0,
            "Pharmacist": 6.0, "Engineer": 6.0, "Nurse": 5.0, "Chef": 4.0,
            "Guard": 5.0, "Mechanic": 5.0, "Teacher": 4.0, "Artist": 3.0,
            "Student": 3.0, "Jobless": 2.0
        }
        
        total_value = 0
        for survivor in self.van_survivors:
            value = role_values.get(survivor.profession, 2.0)
            # Add individual stats
            value += (survivor.medicine + survivor.technology + survivor.defense + 
                     survivor.agriculture + survivor.morale) * 0.1
            total_value += value
        
        reward += total_value * 1.0
        
        # Efficiency bonuses
        reward += (self.max_decisions_per_day - self.decisions_this_day) * 2.0
        reward += (self.van_capacity - len(self.van_survivors)) * 2.0
        
        return reward
    
    def _end_day(self):
        # Calculate daily rewards
        day_reward = 0
        
        # Survivor count bonus
        day_reward += len(self.survivors) * 10.0
        
        # Stats bonus
        total_stats = sum(self.accumulated_stats.values())
        day_reward += total_stats * 0.5
        
        # Food bonus
        if self.total_food_storage > self.max_food_storage * 0.5:
            day_reward += 20.0
        
        # Morale bonus
        if self.morale > 70:
            day_reward += 15.0
        
        # Handle daily events
        day_reward += self._handle_daily_events()
        
        # Update colony
        self._update_colony_daily()
        
        self.day_rewards.append(day_reward)
        return day_reward
    
    def _start_new_day(self):
        self.current_day += 1
        self.decisions_this_day = 0
        self.van_capacity = 8
        self.van_survivors = []
        
        # Update event probabilities
        self._update_event_probabilities()
        
        # Get first humanoid of new day
        self._get_next_humanoid()
    
    def _get_next_humanoid(self):
        # Get random humanoid from data parser
        try:
            self.current_humanoid = self.data_parser.get_random()
        except ValueError:
            # No more humanoids available, reset and get new one
            self.data_parser.reset()
            try:
                self.current_humanoid = self.data_parser.get_random()
            except ValueError:
                self.current_humanoid = None
    
    def _update_colony_stats(self, survivor):
        # Add survivor's stats to colony
        self.accumulated_stats["Medicine"] += survivor.medicine
        self.accumulated_stats["Agriculture"] += survivor.agriculture
        self.accumulated_stats["Technology"] += survivor.technology
        self.accumulated_stats["Defense"] += survivor.defense
        self.accumulated_stats["Morale"] += survivor.morale
    
    def _update_event_probabilities(self):
        # Simple event probability calculation
        self.event_probs["medicine"] = max(0.05, 0.2 - self.accumulated_stats["Medicine"] / 1000.0)
        self.event_probs["morale"] = max(0.05, 0.2 - self.morale / 500.0)
        self.event_probs["agriculture"] = max(0.05, 0.2 - self.accumulated_stats["Agriculture"] / 1000.0)
        self.event_probs["technology"] = max(0.05, 0.2 - self.accumulated_stats["Technology"] / 1000.0)
        self.event_probs["defense"] = max(0.05, 0.2 - self.accumulated_stats["Defense"] / 1000.0)
    
    def _handle_daily_events(self):
        reward = 0
        
        # Simple event simulation
        for event_type, prob in self.event_probs.items():
            if random.random() < prob:
                if event_type == "medicine":
                    reward -= 20.0  # Medical event penalty
                elif event_type == "morale":
                    reward -= 15.0  # Morale event penalty
                elif event_type == "agriculture":
                    reward -= 10.0  # Agriculture event penalty
                elif event_type == "technology":
                    reward -= 15.0  # Technology event penalty
                elif event_type == "defense":
                    reward -= 25.0  # Defense event penalty
        
        return reward
    
    def _update_colony_daily(self):
        # Daily food consumption
        food_needed = len(self.survivors) * self.food_cost_per_survivor
        self.total_food_storage = max(0, self.total_food_storage - food_needed)
        
        # Daily food production
        food_production = self.accumulated_stats["Agriculture"] * 0.1
        self.total_food_storage = min(self.max_food_storage, 
                                    self.total_food_storage + food_production)
        
        # Daily morale changes
        morale_change = (self.accumulated_stats["Morale"] * 0.05) - 2.0
        self.morale = max(0, min(100, self.morale + morale_change))

def train_multi_day_model():
    """Train a multi-day RL model"""
    
    # Initialize data parser
    data_parser = DataParser('../data')
    
    # Create environment
    env = SimpleMultiDayEnvironment(data_parser, max_days=10, max_decisions_per_day=20)
    
    # Wrap in monitor
    env = Monitor(env)
    
    # Create model
    model = PPO(
        "MlpPolicy",
        env,
        learning_rate=3e-4,
        n_steps=2048,
        batch_size=64,
        n_epochs=10,
        gamma=0.99,
        gae_lambda=0.95,
        clip_range=0.2,
        verbose=1
    )
    
    # Train
    print("Training multi-day RL model...")
    model.learn(total_timesteps=100000)
    
    # Save model
    model_path = "multi_day_model.pth"
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    model.save(model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train_multi_day_model() 