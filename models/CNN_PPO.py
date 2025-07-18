import os
import tkinter as tk
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import SubprocVecEnv, VecTransposeImage
from stable_baselines3.common.monitor import Monitor
import csv

from endpoints.training_interface import TrainInterface
from gameplay.scorekeeper import ScoreKeeper
from endpoints.data_parser import DataParser

class CNN_PPO:
    def __init__(
        self,
        lr=1e-4,
        gamma=0.99,
        K_epochs=10,
        eps_clip=0.2,
        test=False,
        total_timesteps=10000000,
        num_envs=50,
    ):
        self.video_path = './video'
        self.model_path = 'models/ppo_cnn'
        self.lr = lr
        self.gamma = gamma
        self.K_epochs = K_epochs
        self.eps_clip = eps_clip
        self.test = test
        self.total_timesteps = total_timesteps
        self.num_envs = num_envs

        self.env = None
        self.model = None

        self.build_env()
        if self.env is not None:
            self.run()
        else:
            raise RuntimeError("Failed to build a valid environment for PPO.")

    def make_wrapped_env(self, env_idx):
        def _init():
            root = tk.Tk()
            root.withdraw()
            w, h = 800, 600
            data_parser = DataParser(data_fp='data')
            scorekeeper = ScoreKeeper(shift_len=10, capacity=10)
            env = TrainInterface(
                root=root,
                w=w,
                h=h,
                data_parser=data_parser,
                scorekeeper=scorekeeper,
                display=False,
            )
            env = Monitor(env, filename=None)  # type: ignore
            return env
        return _init

    def build_env(self):
        try:
            os.makedirs(self.video_path, exist_ok=True)
            # Create 20 parallel environments using SubprocVecEnv
            self.env = SubprocVecEnv([self.make_wrapped_env(i) for i in range(self.num_envs)])
            self.env = VecTransposeImage(self.env)
            print(f"Environment built and wrapped successfully with {self.num_envs} parallel environments.")
        except Exception as e:
            print("Failed to build environment:", e)
            self.env = None

    def run(self):
        if self.env is None:
            raise RuntimeError("Environment is not built. Cannot run PPO.")
        try:
            self.model = PPO.load(f'{self.model_path}.zip', env=self.env)
            print("Model loaded successfully. Continuing training...")
        except FileNotFoundError:
            print("No saved model found. Starting fresh training...")
            self.model = PPO(
                "CnnPolicy",
                self.env,
                learning_rate=self.lr,
                gamma=self.gamma,
                n_epochs=self.K_epochs,
                clip_range=self.eps_clip,
                verbose=1,
            )

        step_counter = 0
        obs = self.env.reset()
        done = [False] * self.num_envs
        total_steps = self.total_timesteps
        csv_file = open('training_log.csv', 'w', newline='')
        csv_writer = csv.writer(csv_file)
        csv_writer.writerow(['step', 'env_idx', 'observation', 'action', 'reward', 'done'])

        episode_lengths = []
        episode_rewards = []

        while step_counter < total_steps:
            action, _ = self.model.predict(obs, deterministic=False)  # type: ignore
            next_obs, reward, done, info = self.env.step(action)

            # Log each environment's step
            for env_idx in range(self.num_envs):
                obs_arr = np.asarray(obs)
                obs_str = str(obs_arr[env_idx].tolist())
                act = action[env_idx] if isinstance(action, (list, np.ndarray)) else action
                rew = reward[env_idx] if isinstance(reward, (list, np.ndarray)) else reward
                dn = done[env_idx] if isinstance(done, (list, np.ndarray)) else done
                info_dict = info[env_idx] if isinstance(info, (list, np.ndarray)) else info
                # Guard against tuple info_dict
                if isinstance(info_dict, tuple):
                    info_dict = info_dict[0] if len(info_dict) > 0 and isinstance(info_dict[0], dict) else {}
                if not isinstance(info_dict, dict):
                    print(f"WARNING: info_dict is not a dict, got {type(info_dict)}: {info_dict}")
                    info_dict = {}
                csv_writer.writerow([
                    step_counter + env_idx,
                    env_idx,
                    obs_str,
                    act,
                    rew,
                    dn
                ])  # type: ignore
                # Print detailed info for each env
                print(f"[Env {env_idx}] Action: {act}, Reward: {rew:.2f}, Reason: {info_dict.get('reward_reason', '')}, Streak: {info_dict.get('streak', 0)}, Capacity: {info_dict.get('capacity', 0)}")
                # Track episode stats for averages
                if dn:
                    episode_lengths.append(info_dict.get('episode_length', 0))
                    episode_rewards.append(info_dict.get('episode_reward', rew))

            obs = next_obs
            step_counter += self.num_envs

            # Every 5,000 steps, do a learning update
            if step_counter % 5000 == 0 or step_counter >= total_steps:
                print(f"Learning at step {step_counter}")
                # Print and log running averages
                if episode_lengths and episode_rewards:
                    avg_len = sum(episode_lengths) / len(episode_lengths)
                    avg_rew = sum(episode_rewards) / len(episode_rewards)
                    print(f"-------------------------------")
                    print(f"| avg_moves_per_episode | {avg_len:.2f} | avg_score_per_episode | {avg_rew:.2f} |")
                    print(f"-------------------------------")
                    # Log to SB3 logger if available
                    if hasattr(self.model, "logger") and self.model.logger is not None:
                        self.model.logger.record("rollout/avg_moves_per_episode", avg_len)
                        self.model.logger.record("rollout/avg_score_per_episode", avg_rew)
                        self.model.logger.dump(step=step_counter)
                    episode_lengths.clear()
                    episode_rewards.clear()
                else:
                    # Log N/A if no episodes finished
                    if hasattr(self.model, "logger") and self.model.logger is not None:
                        self.model.logger.record("rollout/avg_moves_per_episode", float('nan'))
                        self.model.logger.record("rollout/avg_score_per_episode", float('nan'))
                        self.model.logger.dump(step=step_counter)
                self.model.learn(total_timesteps=5000, reset_num_timesteps=False)
                self.model.save(self.model_path)

        csv_file.close()
        print(f"Model saved to {self.model_path}")

        if self.test:
            self.run_episode()

    def select_action(self, state):
        if self.model is None:
            raise RuntimeError("Model not loaded or trained yet.")
        action, _ = self.model.predict(state, deterministic=True)
        return action

    def run_episode(self):
        if self.env is None:
            raise RuntimeError("Environment is not built. Cannot run episode.")
        obs = self.env.reset()
        done = [False] * self.num_envs
        while not all(done):
            action = self.select_action(obs)
            obs, reward, done, info = self.env.step(action)
            if hasattr(self.env, 'render'):
                self.env.render()
        print("Episode finished.")

if __name__ == "__main__":
    agent = CNN_PPO(test=True)
