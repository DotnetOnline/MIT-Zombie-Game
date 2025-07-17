import os
import tkinter as tk
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.env_checker import check_env
from stable_baselines3.common.vec_env import DummyVecEnv, VecTransposeImage
from stable_baselines3.common.monitor import Monitor

# Import your custom environment and dependencies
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
        total_timesteps=100_000,
    ):
        self.video_path = './video'
        self.model_path = 'ppo_cnn'

        self.lr = lr
        self.gamma = gamma
        self.K_epochs = K_epochs
        self.eps_clip = eps_clip
        self.test = test
        self.total_timesteps = total_timesteps

        self.env = None
        self.model = None

        self.build_env()
        if self.env:
            self.run()

    def make_wrapped_env(self):
        def _init():
            # Create required dependencies
            root = tk.Tk()
            root.withdraw()  # hide tkinter window since display=False
            w, h = 800, 600  # Example dimensions

            data_parser = DataParser()
            scorekeeper = ScoreKeeper()

            env = TrainInterface(
                root=root,
                w=w,
                h=h,
                data_parser=data_parser,
                scorekeeper=scorekeeper,
                display=False,
            )
            # Wrap in Monitor for logging
            env = Monitor(env, filename=None)
            return env

        return _init

    def build_env(self):
        try:
            os.makedirs(self.video_path, exist_ok=True)

            # Create vectorized environment with your factory function
            self.env = DummyVecEnv([self.make_wrapped_env()])
            self.env = VecTransposeImage(self.env)

            # Check environment for compatibility (optional)
            check_env(self.env.envs[0], warn=True)

            print("Environment built and wrapped successfully.")
        except Exception as e:
            print("Failed to build environment:", e)
            self.env = None

    def run(self):
        try:
            self.model = PPO.load(self.model_path, env=self.env)
            print("Model loaded successfully.")
        except FileNotFoundError:
            print("No saved model found.")
            if self.test:
                raise RuntimeError("No pretrained model available to test!")
            print("Starting fresh training...")
            self.model = PPO(
                "CnnPolicy",
                self.env,
                learning_rate=self.lr,
                gamma=self.gamma,
                n_epochs=self.K_epochs,
                clip_range=self.eps_clip,
                verbose=1,
            )
            self.model.learn(total_timesteps=self.total_timesteps)
            self.model.save(self.model_path)
            print(f"Model saved to {self.model_path}")

        if self.test:
            self.run_episode()

    def select_action(self, state):
        if self.model is None:
            raise RuntimeError("Model not loaded or trained yet.")
        action, _ = self.model.predict(state, deterministic=True)
        return action

    def run_episode(self):
        obs = self.env.reset()
        done = False
        while not done:
            action = self.select_action(obs)
            obs, reward, done, info = self.env.step(action)
            self.env.render()
        print("Episode finished.")


if __name__ == "__main__":
    agent = CNN_PPO(test=True)
