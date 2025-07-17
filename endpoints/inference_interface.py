import os
import math
import random
import tkinter as tk
from PIL import Image, ImageTk
import torch
import numpy as np
from torchvision import transforms

from gameplay.enums import ActionCost, State
from gameplay.scorekeeper import ScoreKeeper
from gameplay.humanoid import Humanoid

from models.PPO import ActorCritic, PPO
from endpoints.heuristic_interface import Predictor

from gym import Env, spaces
from endpoints.data_parser import DataParser

import warnings

class RLPredictor(object):
    def __init__(self,
                 actions = 4, 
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
        except Exception as e:  # file not found, maybe others?
            print(e)
            return False
    def get_action(self, observation_space):
        if self.is_model_loaded:
            action = self.net.select_action(observation_space)
        else:
            action = np.random.randint(0, self.actions)
        return action
    
class InferInterface(Env):
    def __init__(self, root, w, h, data_parser, scorekeeper, classifier_model_file=os.path.join('models', 'baseline.pth'), rl_model_file=os.path.join('models', 'baselineRL.pth'), img_data_root='data', display=False, ):
        """
        initializes RL training interface
        
        dataparser : stores humanoid information needed to retreive humanoid images and rewards
        scorekeeper : keeps track of actions being done on humanoids, score, and is needed for reward calculations
        classifier_model_file : backbone model weights used in RL observation state
        """
        self.img_data_root = img_data_root
        self.data_parser = data_parser
        self.scorekeeper = scorekeeper
        self.display = display

        self.environment_params = {
            "car_capacity" : self.scorekeeper.capacity,
            "num_classes" : len(Humanoid.get_all_states()),
            "num_actions" : self.scorekeeper.actions,
        }
        self.observation_space = {"variables": np.zeros(3),
                                  "vehicle_storage_class_probs" : np.zeros((self.environment_params['car_capacity'],self.environment_params['num_classes'])),
                                    "humanoid_class_probs":np.zeros(self.environment_params['num_classes']),
                                    "doable_actions":np.ones(self.environment_params['num_actions'],np.int64),
                                    }

        self.action_space = spaces.Discrete(self.environment_params['num_actions'],)
        
        self.prob_predictor = Predictor(classifier_model_file)
        self.action_predictor = RLPredictor(rl_model_file)
        
        #helper variables
        self.reset()

        if self.display:
            # Set full screen
            root.attributes('-fullscreen', True)
            screen_w = root.winfo_screenwidth()
            screen_h = root.winfo_screenheight()
            self.canvas = tk.Canvas(root, width=screen_w, height=screen_h)
            self.canvas.place(x=0, y=0)
            self.canvas.update()
            self.photo = None
            self.humanoid_img_id = None
            self.action_text_id = None
            # Removed 'Simon says' and suggestion labels
            
    def reset(self):
        """
        resets game for a new episode to run.
        returns observation space
        """
        self.observation_space = {"variables": np.zeros(3),
                                  "vehicle_storage_class_probs" : np.zeros((self.environment_params['car_capacity'],self.environment_params['num_classes'])),
                                    "humanoid_class_probs":np.zeros(self.environment_params['num_classes']),
                                    "doable_actions":np.ones(self.environment_params['num_actions'],np.int64),
                                    }
        self.previous_cum_reward = 0
        self.data_parser.reset()
        self.scorekeeper.reset()
        return self.observation_space
    
    def get_observation_space(self):
        """
        updates the observation space
        """
        self.observation_space['variables'] = np.array([self.scorekeeper.remaining_time, 
                                                        self.previous_cum_reward,
                                                        sum(self.scorekeeper.ambulance.values()),
                                                        ])
        self.observation_space["doable_actions"] = self.scorekeeper.available_action_space()
        return self.observation_space
    
    def draw_state(self, humanoid, action=None):
        if not self.display:
            return
        # Remove previous image and action text
        self.canvas.delete('photo')
        self.canvas.delete('action_text')
        # Load and display the current humanoid image
        img_path = os.path.join(self.img_data_root, humanoid.fp)
        img = Image.open(img_path)
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        resized = img.resize((w, h), Image.LANCZOS)
        self.photo = ImageTk.PhotoImage(resized)
        self.humanoid_img_id = self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo, tags='photo')
        # Display the current action as overlay text (if provided)
        if action is not None:
            self.action_text_id = self.canvas.create_text(
                20, 40, anchor=tk.NW, text=f"Action: {action}", font=("Arial", 40), fill="yellow", tags='action_text')

    def act(self, humanoid):
        """
        Acts on the environment according the the humanoid given and its observation state
        
        humanoid : the humanoid being presented
        """
        img_ = Image.open(os.path.join(self.img_data_root, humanoid.fp))
        humanoid_probs = self.prob_predictor.get_probs(img_)
        self.observation_space["humanoid_class_probs"] = humanoid_probs
        
        action_idx = self.action_predictor.get_action(self.get_observation_space())
        action = ScoreKeeper.get_action_string(action_idx)
        
        self.scorekeeper.map_do_action(action_idx, humanoid)
        if action == "save":
            self.observation_space["vehicle_storage_class_probs"][self.scorekeeper.get_current_capacity()-1] = humanoid_probs
        elif action == "scram":
            self.observation_space["vehicle_storage_class_probs"] = np.zeros((self.environment_params['car_capacity'],self.environment_params['num_classes']))
        if self.display:
            self.draw_state(humanoid, action=action)
        return action
    
    def suggest(self, humanoid):
        """
        Suggests an action on the environment according the the humanoid given and its observation state
        
        humanoid : the humanoid being presented
        """
        img_ = Image.open(os.path.join(self.img_data_root, humanoid.fp))
        humanoid_probs = self.prob_predictor.get_probs(img_)
        self.observation_space["humanoid_class_probs"] = humanoid_probs
        
        action_idx = self.action_predictor.get_action(self.get_observation_space())
        action = ScoreKeeper.get_action_string(action_idx)
        return action