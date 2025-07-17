import os
import math
import random
import tkinter as tk
from PIL import Image
import torch
import numpy as np
from torchvision import transforms
import gym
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

        # Set observation_space for image input (3, 224, 224), uint8
        self.observation_space = gym.spaces.Box(
            low=0, high=255, shape=(3, 224, 224), dtype=np.uint8
        )
        self.action_space = gym.spaces.Discrete(4)  # 4 actions

        # Store any extra info as instance variables, not in observation_space
        self.vehicle_storage_class_probs = None
        self.humanoid_class_probs = None
        self.doable_actions = None
        self.variables = None
        self.episode_count = 0

        self.predictor = Predictor(model_file=classifier_model_file)
        self.reset()

        if self.display:
            self.canvas = tk.Canvas(root, width=math.floor(0.2 * w), height=math.floor(0.1 * h))
            self.canvas.place(x=math.floor(0.75 * w), y=math.floor(0.75 * h))
            self.label = tk.Label(self.canvas, text="Simon says...", font=("Arial", 20))
            self.label.pack(side=tk.TOP)

    def reset(self):
        self.previous_cum_reward = 0
        self.data_parser.reset()
        self.scorekeeper.reset()
        self.get_humanoid()
        return self.humanoid_tensor.cpu().numpy()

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

            image = Image.open(self.canvas.winfo_rootx(), self.canvas.winfo_rooty(), self.canvas.winfo_width(), self.canvas.winfo_height()).convert('RGB')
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
        print(f"Action index: {action_idx}, Action: {ScoreKeeper.get_action_string(action_idx)}")
        action = ScoreKeeper.get_action_string(action_idx)
        reward = 0
        terminated = False
        truncated = False
        action_executed = self.scorekeeper.map_do_action(action_idx, self.humanoid)
        if action_executed:
            reward = self.scorekeeper.get_cumulative_reward() - self.previous_cum_reward
            self.previous_cum_reward = self.scorekeeper.get_cumulative_reward()
            # If you need to update vehicle_storage_class_probs, do it here as an instance variable
            self.get_humanoid()
        else:
            reward -= 0.5
        if self.scorekeeper.remaining_time <= 0:
            terminated = True
            self.episode_count += 1
            print(f"[Episode {self.episode_count}] Cumulative reward: {self.scorekeeper.get_cumulative_reward()}")
            self.reset()
        done = terminated or truncated
        return self.humanoid_tensor.cpu().numpy(), reward, done, {}
