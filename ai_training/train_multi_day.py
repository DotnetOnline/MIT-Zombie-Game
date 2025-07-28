import os
import sys
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from stable_baselines3.common.monitor import Monitor

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from simple_multi_day_rl import SimpleMultiDayEnvironment
from endpoints.data_parser import DataParser

def train_multi_day_model():
    print("🚀 Starting Multi-Day RL Training...")
    
    # Create data parser
    data_parser = DataParser('../data')
    
    # Create environment
    env = SimpleMultiDayEnvironment(
        data_parser=data_parser,
        max_days=10,
        max_decisions_per_day=20
    )
    
    # Wrap in Monitor and VecEnv
    env = Monitor(env)
    env = DummyVecEnv([lambda: env])
    
    # Create model
    model = PPO(
        "MlpPolicy",
        env,
        learning_rate=0.0003,
        n_steps=2048,
        batch_size=64,
        n_epochs=10,
        gamma=0.99,
        gae_lambda=0.95,
        clip_range=0.2,
        verbose=1
    )
    
    # Train
    print("📚 Training for 100k timesteps...")
    model.learn(total_timesteps=100000)
    
    # Save model
    model_path = "models/multi_day_ppo_model.pth"
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    model.save(model_path)
    print(f"✅ Model saved to {model_path}")
    
    # Test the model
    print("🧪 Testing trained model...")
    obs = env.reset()
    total_reward = 0
    for _ in range(1000):
        action, _ = model.predict(obs, deterministic=True)
        obs, reward, done, info = env.step(action)
        total_reward += reward[0]
        if done[0]:
            break
    
    print(f"🎯 Test run completed! Total reward: {total_reward}")
    return model_path

if __name__ == "__main__":
    train_multi_day_model() 