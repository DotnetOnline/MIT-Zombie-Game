import os
import math
import random
import tkinter as tk
from PIL import Image, ImageGrab
import torch
import numpy as np
from torchvision import transforms
import gymnasium as gym
from gymnasium import spaces
from endpoints.image_loader import load_image_as_tensor

from gameplay.enums import ActionCost, State
from gameplay.scorekeeper import ScoreKeeper
from gameplay.humanoid import Humanoid
from models.DefaultCNN import DefaultCNN
from endpoints.heuristic_interface import Predictor
from endpoints.data_parser import DataParser


class TrainInterface(gym.Env):
    def __init__(self, root, w, h, data_parser, scorekeeper, classifier_model_file=os.path.join('models', 'baseline.pth'), img_data_root='data', display=False, ):
        self.img_data_root = img_data_root
        self.data_parser = data_parser
        self.scorekeeper = scorekeeper
        self.display = display
        if self.display:
            self.root = root

        # Set observation_space for downscaled image input (84, 84, 3), uint8 (channel-last)
        self.observation_space = spaces.Box(
            low=0, high=255, shape=(84, 84, 3), dtype=np.uint8
        )
        self.action_space = spaces.Discrete(4)  # 4 actions

        # Store any extra info as instance variables, not in observation_space
        self.vehicle_storage_class_probs = None
        self.humanoid_class_probs = None
        self.doable_actions = None
        self.variables = None
        self.episode_count = 0
        self.streak = 0
        self.mistake_streak = 0
        self.last_n_actions = []
        self.N = 5  # For exploration bonus
        self.minutes_per_action = 5  # Set this to the correct value for your game
        # Remove self.max_steps and self.current_step for time-based episode ending

        self.predictor = Predictor(model_file=classifier_model_file)
        self.reset()

        if self.display:
            self.canvas = tk.Canvas(root, width=math.floor(0.2 * w), height=math.floor(0.1 * h))
            self.canvas.place(x=math.floor(0.75 * w), y=math.floor(0.75 * h))
            self.label = tk.Label(self.canvas, text="Simon says...", font=("Arial", 20))
            self.label.pack(side=tk.TOP)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        if seed is not None:
            np.random.seed(seed)
        self.previous_cum_reward = 0
        self.data_parser.reset()
        self.scorekeeper.reset()  # This resets remaining_time to 720
        self.get_humanoid()
        img = self.humanoid_tensor.cpu().numpy()
        if img.shape == (3, 224, 224):
            img = np.transpose(img, (1, 2, 0))
        # Downscale to 84x84
        img = Image.fromarray(img)
        img = img.resize((84, 84), Image.Resampling.LANCZOS)
        img = np.array(img)
        return img, {}

    def get_humanoid(self):
        self.humanoid = self.data_parser.get_random()
        img_path = os.path.join(self.img_data_root, self.humanoid.fp)
        self.humanoid_tensor = load_image_as_tensor(img_path)
        img_ = Image.open(img_path)
        self.humanoid_class_probs = self.predictor.get_probs(img_)
        # You can update other instance variables here as needed

    def get_canvas_image(self):
        """
        Captures the current canvas as an 84x84 RGB numpy array.
        """
        if self.display:
            self.root.update()
            x = self.canvas.winfo_rootx()
            y = self.canvas.winfo_rooty()
            x1 = x + self.canvas.winfo_width()
            y1 = y + self.canvas.winfo_height()
            image = ImageGrab.grab(bbox=(x, y, x1, y1)).convert('RGB')
        else:
            # If no display, create a dummy black image or implement alternative rendering here
            image = Image.new('RGB', (84, 84), (0, 0, 0))
        image = image.resize((84, 84))
        image = image.convert('RGB')
        image_array = np.array(image, dtype=np.uint8)
        return image_array

    def get_observation_space(self):
        """
        Updates internal observation variables (not currently used by PPO).
        Can be extended if you want to feed additional info beyond images.
        """
        pass  # Optional: implement if needed

    def step(self, action_idx):
        action = ScoreKeeper.get_action_string(action_idx)
        reward = 0.1  # Survival bonus
        terminated = False
        truncated = False
        info = {}
        h = self.humanoid
        correct_action = False
        # Determine correctness
        if action == 'save':
            if h.is_healthy() or h.is_injured():
                reward += 1.0
                correct_action = True
                info['reward_reason'] = 'Saved human/injured (correct)'
            elif h.is_zombie() or h.is_corpse():
                reward -= 1.0
                info['reward_reason'] = 'Saved zombie/corpse (incorrect)'
        elif action == 'squish':
            if h.is_zombie() or h.is_corpse():
                reward += 1.0
                correct_action = True
                info['reward_reason'] = 'Squished zombie/corpse (correct)'
            elif h.is_healthy() or h.is_injured():
                reward -= 1.0
                info['reward_reason'] = 'Squished human/injured (incorrect)'
        elif action == 'skip':
            reward -= 0.2
            info['reward_reason'] = 'Skip penalty'
        elif action == 'scram' and self.scorekeeper.remaining_time > 100:
            reward -= -50
            info['reward_reason'] = 'Scram penalty'
        else:
            info['reward_reason'] = 'Unknown action'

        # Streak bonuses/penalties
        if correct_action:
            self.streak += 1
            self.mistake_streak = 0
            if self.streak > 1:
                reward += 0.5  # Streak bonus
                info['reward_reason'] += ', streak bonus'
        else:
            self.mistake_streak += 1
            self.streak = 0
            if self.mistake_streak > 1:
                reward -= 0.5  # Mistake streak penalty
                info['reward_reason'] += ', mistake streak penalty'

        # Capacity-based reward
        if self.scorekeeper.at_capacity():
            reward -= 0.3
            info['reward_reason'] += ', over-capacity penalty'
        elif self.scorekeeper.capacity < 3:
            reward += 0.2
            info['reward_reason'] += ', low-capacity bonus'

        # Exploration bonus
        if action not in self.last_n_actions:
            reward += 0.05
            info['reward_reason'] += ', exploration bonus'
        self.last_n_actions.append(action)
        if len(self.last_n_actions) > self.N:
            self.last_n_actions.pop(0)

        # Efficiency penalty (example: penalize skip if a correct action was possible)
        if action == 'skip' and (h.is_healthy() or h.is_injured() or h.is_zombie() or h.is_corpse()):
            reward -= 0.1
            info['reward_reason'] += ', unnecessary skip penalty'

        # Perform the action using ScoreKeeper (deducts correct time)
        action_success = self.scorekeeper.map_do_action(action_idx, self.humanoid)

        # Strictly enforce time limit after action
        if self.scorekeeper.remaining_time <= 0:
            truncated = True

        img = self.humanoid_tensor.cpu().numpy()
        if img.shape == (3, 224, 224):
            img = np.transpose(img, (1, 2, 0))
        # Downscale to 84x84
        img = Image.fromarray(img)
        img = img.resize((84, 84), Image.Resampling.LANCZOS)
        img = np.array(img)
        # Add more info for logging
        info['streak'] = self.streak
        info['mistake_streak'] = self.mistake_streak
        info['capacity'] = self.scorekeeper.capacity
        info['action'] = action
        info['humanoid_type'] = h.get_type() if hasattr(h, 'get_type') else str(type(h))
        info['reward'] = reward
        return img, reward, terminated, truncated, info
