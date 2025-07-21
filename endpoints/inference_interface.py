import os
import math
import random
import tkinter as tk
from PIL import Image, ImageTk
import torch
import numpy as np
from torchvision import transforms
import gymnasium as gym
from gymnasium import spaces
from endpoints.data_parser import DataParser
from gameplay.enums import ActionCost, State
from gameplay.scorekeeper import ScoreKeeper
from gameplay.humanoid import Humanoid
from models.PPO import ActorCritic, PPO
from endpoints.heuristic_interface import Predictor
import warnings

class RLPredictor(object):
    def __init__(self,
                 actions=4,
                 model_file=os.path.join('models', 'baselineRL.pth'),
                 img_data_root='./data'):
        self.actions = actions
        self.net = None
        self.device = torch.device('cuda:0') if torch.cuda.is_available() else torch.device('cpu')
        self.transforms = transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])
        self.is_model_loaded: bool = self._load_model(model_file)
        if not self.is_model_loaded:
            warnings.warn("Model not loaded, resorting to random prediction")
    def _load_model(self, weights_path, num_classes=4):
        try:
            self.net = PPO(0,0,0,0,0,False,0.6)
            self.net.load(weights_path)
            return True
        except Exception as e:
            print(e)
            return False
    def get_action(self, observation_space):
        if self.is_model_loaded and self.net is not None:
            action = self.net.select_action(observation_space)
        else:
            action = np.random.randint(0, self.actions)
        return action

class InferInterface(gym.Env):
    def __init__(self, root, w, h, data_parser, scorekeeper, classifier_model_file=os.path.join('models', 'baseline.pth'), rl_model_file=os.path.join('models', 'baselineRL.pth'), img_data_root='data', display=False):
        self.img_data_root = img_data_root
        self.data_parser = data_parser
        self.scorekeeper = scorekeeper
        self.display = display
        self.environment_params = {
            "car_capacity": self.scorekeeper.capacity,
            "num_classes": len(Humanoid.get_all_states()),
            "num_actions": self.scorekeeper.actions,
        }
        self.observation_space = spaces.Dict({
            "variables": spaces.Box(low=0, high=1e6, shape=(3,), dtype=np.float32),
            "vehicle_storage_class_probs": spaces.Box(low=0, high=1, shape=(self.environment_params['car_capacity'], self.environment_params['num_classes']), dtype=np.float32),
            "humanoid_class_probs": spaces.Box(low=0, high=1, shape=(self.environment_params['num_classes'],), dtype=np.float32),
            "doable_actions": spaces.MultiBinary(self.environment_params['num_actions']),
        })
        self.action_space = spaces.Discrete(self.environment_params['num_actions'])
        self._obs_dict = {
            "variables": np.zeros(3, dtype=np.float32),
            "vehicle_storage_class_probs": np.zeros((self.environment_params['car_capacity'], self.environment_params['num_classes']), dtype=np.float32),
            "humanoid_class_probs": np.zeros(self.environment_params['num_classes'], dtype=np.float32),
            "doable_actions": np.ones(self.environment_params['num_actions'], dtype=np.int64),
        }
        self.prob_predictor = Predictor(classes=self.environment_params['num_classes'], model_file=classifier_model_file)
        self.action_predictor = RLPredictor(actions=self.environment_params['num_actions'], model_file=rl_model_file)
        self.reset()
        if self.display:
            root.attributes('-fullscreen', True)
            screen_w = root.winfo_screenwidth()
            screen_h = root.winfo_screenheight()
            self.canvas = tk.Canvas(root, width=screen_w, height=screen_h)
            self.canvas.place(x=0, y=0)
            self.canvas.update()
            self.photo = None
            self.humanoid_img_id = None
            self.action_text_id = None
    def reset(self):
        self._obs_dict = {
            "variables": np.zeros(3, dtype=np.float32),
            "vehicle_storage_class_probs": np.zeros((self.environment_params['car_capacity'], self.environment_params['num_classes']), dtype=np.float32),
            "humanoid_class_probs": np.zeros(self.environment_params['num_classes'], dtype=np.float32),
            "doable_actions": np.ones(self.environment_params['num_actions'], dtype=np.int64),
        }
        self.data_parser.reset()
        self.scorekeeper.reset()
        return self._obs_dict
    def get_observation_space(self):
        self._obs_dict['variables'] = np.array([
            self.scorekeeper.remaining_time,
            getattr(self, 'previous_cum_reward', 0),
            sum(self.scorekeeper.ambulance.values()),
        ], dtype=np.float32)
        self._obs_dict["doable_actions"] = self.scorekeeper.available_action_space()
        return self._obs_dict
    def draw_state(self, humanoid, action=None):
        if not self.display:
            return
        self.canvas.delete('photo')
        self.canvas.delete('action_text')
        img_path = os.path.join(self.img_data_root, humanoid.fp)
        img = Image.open(img_path)
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        # Use Image.LANCZOS or fallback to BICUBIC by integer value if not available
        try:
            resample = getattr(Image, 'LANCZOS', 1)  # 1 is the value for LANCZOS
        except Exception:
            resample = getattr(Image, 'BICUBIC', 3)  # 3 is the value for BICUBIC
        resized = img.resize((w, h), resample)
        self.photo = ImageTk.PhotoImage(resized)
        self.humanoid_img_id = self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo, tags='photo')
        if action is not None:
            self.action_text_id = self.canvas.create_text(
                20, 40, anchor=tk.NW, text=f"Action: {action}", font=("Arial", 40), tags='action_text')
    def act(self, humanoid):
        img_ = Image.open(os.path.join(self.img_data_root, humanoid.fp))
        humanoid_probs = self.prob_predictor.get_probs(img_)
        self._obs_dict["humanoid_class_probs"] = humanoid_probs
        action_idx = self.action_predictor.get_action(self.get_observation_space())
        action = ScoreKeeper.get_action_string(action_idx)
        self.scorekeeper.map_do_action(action_idx, humanoid)
        if action == "save":
            idx = self.scorekeeper.get_current_capacity() - 1
            if 0 <= idx < self.environment_params['car_capacity']:
                self._obs_dict["vehicle_storage_class_probs"][idx] = humanoid_probs
        elif action == "scram":
            self._obs_dict["vehicle_storage_class_probs"] = np.zeros((self.environment_params['car_capacity'], self.environment_params['num_classes']), dtype=np.float32)
        if self.display:
            self.draw_state(humanoid, action=action)
        return action
    def suggest(self, humanoid):
        img_ = Image.open(os.path.join(self.img_data_root, humanoid.fp))
        humanoid_probs = self.prob_predictor.get_probs(img_)
        self._obs_dict["humanoid_class_probs"] = humanoid_probs
        action_idx = self.action_predictor.get_action(self.get_observation_space())
        action = ScoreKeeper.get_action_string(action_idx)
        return action