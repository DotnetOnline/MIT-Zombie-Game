import sys
import os
import numpy as np
from stable_baselines3 import PPO

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_training.new_colony_rl import ColonyEnvironment
from endpoints.data_parser import DataParser
from gameplay.scorekeeper import ScoreKeeper

def test_trained_model(model_path, test_days=5):
    """
    Loads a trained PPO model and runs a simulation for a specified number of days.

    Args:
        model_path (str): The path to the saved model .zip file.
        test_days (int): The number of days to run the simulation for.
    """
    print(f"--- Loading and Testing Model from {model_path} for {test_days} days ---")

    # 1. Create the environment
    data_parser = DataParser('data', 'metadata.csv')
    shift_length = 720
    capacity = 10
    scorekeeper = ScoreKeeper(shift_length, capacity)
    env = ColonyEnvironment(data_parser, scorekeeper, max_days=test_days)

    # 2. Load the trained model
    if not os.path.exists(model_path):
        print(f"Error: Model file not found at {model_path}")
        return
        
    model = PPO.load(model_path)
    print("Model loaded successfully.")

    # 3. Run the simulation
    obs, _ = env.reset()
    
    for day in range(1, test_days + 1):
        done = False
        while not done:
            action, _states = model.predict(obs, deterministic=True)
            obs, reward, terminated, _, info = env.step(action)

            # Check if the day ended
            if info.get('action') in ['scram', 'time_up'] or info.get('end_reason') in ['no_more_humanoids', 'van_full']:
                print(f"\n--- End of Day {day} ---")
                env.print_colony_summary()
                if terminated:
                    done = True # End inner loop if episode is terminated
                break # End inner loop to move to the next day
        
        if terminated:
            print("\n--- SIMULATION ENDED EARLY ---")
            break # End outer loop if the episode terminated

    print("\n--- FINAL SIMULATION STATE ---")
    env.print_colony_summary()
    env.close()
    print("Trained model test complete.")

if __name__ == "__main__":
    # Path to the trained model
    model_zip_path = os.path.join(os.path.dirname(__file__), 'models', 'new_colony_rl_model.zip')
    
    # Run the test
    test_trained_model(model_zip_path, test_days=5)
