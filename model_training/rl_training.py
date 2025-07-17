import os
import glob
import time
from datetime import datetime

import torch
import numpy as np
from stable_baselines3 import PPO
import tkinter as tk
from stable_baselines3.common.vec_env import SubprocVecEnv
from endpoints.training_interface import TrainInterface
from endpoints.data_parser import DataParser
from gameplay.scorekeeper import ScoreKeeper
import threading
import sys

stop_training = False

def listen_for_quit():
    global stop_training
    while True:
        if sys.stdin.read(1) == 'q':
            print('Stopping training...')
            stop_training = True
            break

def make_env(idx, w=800, h=600, data_fp='data', metadata_fn='consolidated_metadata.csv', shift_len=100, capacity=3):
    def _init():
        data_parser = DataParser(data_fp, metadata_fn)
        scorekeeper = ScoreKeeper(shift_len, capacity)
        if idx == 0:
            root = tk.Tk()
            env = TrainInterface(root, w, h, data_parser, scorekeeper, display=True)
        else:
            env = TrainInterface(None, w, h, data_parser, scorekeeper, display=False)
        return env
    return _init

def train(visualize=False):
    print("============================================================================================")

    env_name = "RL-logs"
    
    max_ep_len = 200                   # max timesteps in one episode
    max_training_timesteps = int(1e5)   # break training loop if timeteps > max_training_timesteps

    print_freq = max_ep_len * 10        # print avg reward in the interval (in num timesteps)
    log_freq = max_ep_len * 2           # log avg reward in the interval (in num timesteps)
    save_model_freq = 100000  # Save every 100,000 steps
    timesteps = 0
    step_count = 0

    ################ PPO hyperparameters ################
    K_epochs = 80               # update policy for K epochs in one PPO update
    eps_clip = 0.2          # clip parameter for PPO
    gamma = 0.99            # discount factor
    lr_actor = 0.0003       # learning rate for actor network
    random_seed = 0         # set random seed if required (0 = no random seed)

    ###################### logging ######################
    log_dir = "model_training"
    if not os.path.exists(log_dir):
          os.makedirs(log_dir)

    log_dir = log_dir + '/' + env_name + '/'
    if not os.path.exists(log_dir):
          os.makedirs(log_dir)

    run_num = 0
    current_num_files = next(os.walk(log_dir))[2]
    run_num = len(current_num_files)

    log_f_name = log_dir + '/PPO_' + env_name + "_log_" + str(run_num) + ".csv"

    print("current logging run number for " + env_name + " : ", run_num)
    print("logging at : " + log_f_name)

    run_num_pretrained = 0
    directory = "model_training"
    if not os.path.exists(directory):
          os.makedirs(directory)

    directory = directory + '/' + env_name + '/'
    if not os.path.exists(directory):
          os.makedirs(directory)

    checkpoint_path = directory + "PPO_{}_{}_{}.pth".format(env_name, random_seed, run_num_pretrained)
    print("save checkpoint path : " + checkpoint_path)

    print("--------------------------------------------------------------------------------------------")
    print("max training timesteps : ", max_training_timesteps)
    print("max timesteps per episode : ", max_ep_len)
    print("model saving frequency : " + str(save_model_freq) + " timesteps")
    print("log frequency : " + str(log_freq) + " timesteps")
    print("printing average reward over episodes in last : " + str(print_freq) + " timesteps")
    print("--------------------------------------------------------------------------------------------")
    print("PPO update frequency : " + str(max_ep_len * 4) + " timesteps")
    print("PPO K epochs : ", K_epochs)
    print("PPO epsilon clip : ", eps_clip)
    print("discount factor (gamma) : ", gamma)
    print("--------------------------------------------------------------------------------------------")
    print("optimizer learning rate actor : ", lr_actor)
    print("============================================================================================")

    if random_seed:
        print("--------------------------------------------------------------------------------------------")
        print("setting random seed to ", random_seed)
        torch.manual_seed(random_seed)
        np.random.seed(random_seed)

    print("============================================================================================")

    ################# training procedure ################

    # Start background thread to listen for 'q' key
    listener = threading.Thread(target=listen_for_quit, daemon=True)
    listener.start()

    if visualize:
        # Single environment with display=True
        import tkinter as tk
        from endpoints.data_parser import DataParser
        from gameplay.scorekeeper import ScoreKeeper
        from endpoints.training_interface import TrainInterface
        root = tk.Tk()
        data_parser = DataParser('data', 'consolidated_metadata.csv')
        scorekeeper = ScoreKeeper(100, 3)
        env = TrainInterface(root, 800, 600, data_parser, scorekeeper, display=True)
    else:
        # Parallel environments, all headless
        NUM_ENVS = 16  # Increased from 4 for faster parallel training
        env_fns = [make_env(i) for i in range(NUM_ENVS)]
        from stable_baselines3.common.vec_env import SubprocVecEnv
        env = SubprocVecEnv(env_fns)
    # Initialize PPO agent with CNN policy for image observations
    import torch
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model = PPO(
        "CnnPolicy",
        env,
        learning_rate=lr_actor,
        gamma=gamma,
        n_epochs=K_epochs,
        clip_range=eps_clip,
        verbose=1,
        device=device
    )

    # track total training time
    start_time = datetime.now().replace(microsecond=0)
    print("Started training at (GMT) : ", start_time)

    print("============================================================================================")

    # Train the model with stop flag check
    while not stop_training:
        # Add logging for action selection
        old_predict = model.policy_old.predict if hasattr(model.policy_old, 'predict') else model.predict
        def logging_predict(*args, **kwargs):
            obs = args[0]
            action, _ = old_predict(*args, **kwargs)
            # Print action index and string
            from gameplay.scorekeeper import ScoreKeeper
            print(f"Action index: {action}, Action: {ScoreKeeper.get_action_string(int(action))}")
            return action, _
        model.predict = logging_predict
        model.learn(total_timesteps=1000, reset_num_timesteps=False)
        timesteps += 1000
        step_count += 1000
        print(f"Training step: {step_count}")
        if timesteps % save_model_freq == 0:
            model.save(f"{checkpoint_path}_step{timesteps}")
            print(f"Model autosaved at {timesteps} steps.")

    # Save the model
    model.save(checkpoint_path)
    print("Model saved to:", checkpoint_path)

    # print total training time
    print("============================================================================================")
    end_time = datetime.now().replace(microsecond=0)
    print("Started training at (GMT) : ", start_time)
    print("Finished training at (GMT) : ", end_time)
    print("Total training time  : ", end_time - start_time)
    print("============================================================================================")


if __name__ == '__main__':
    train()