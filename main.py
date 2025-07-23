import argparse
import os
from endpoints.data_parser import DataParser
from endpoints.heuristic_interface import HeuristicInterface
from endpoints.training_interface import TrainInterface
from endpoints.inference_interface import InferInterface

from gameplay.scorekeeper import ScoreKeeper
from gameplay.ui import UI
from gameplay.enums import ActionCost
from model_training.rl_training import train

class Main(object):
    """
    Base class for the SGAI 2023 game
    """
    def __init__(self, mode, log, days):
        self.data_fp = os.getenv("SGAI_DATA", default='data')
        self.data_parser = DataParser(self.data_fp)
        self.days = days
        shift_length = 720
        capacity = 10
        self.scorekeeper = ScoreKeeper(shift_length, capacity)

        if mode == 'heuristic':   # Run in background until all humanoids are processed
            simon = HeuristicInterface(None, None, None, display = False)
            while len(self.data_parser.unvisited) > 0:
                if self.scorekeeper.remaining_time <= 0:
                    print('Ran out of time')
                    break
                else:
                    humanoid = self.data_parser.get_random()
                    action = simon.get_model_suggestion(humanoid, self.scorekeeper.at_capacity())
                    if action == ActionCost.SKIP:
                        self.scorekeeper.skip(humanoid)
                    elif action == ActionCost.SQUISH:
                        self.scorekeeper.squish(humanoid)
                    elif action == ActionCost.SAVE:
                        self.scorekeeper.save(humanoid)
                    elif action == ActionCost.SCRAM:
                        self.scorekeeper.scram(humanoid)
                    else:
                        raise ValueError("Invalid action suggested")
            if log:
                self.scorekeeper.save_log()
            print("RL equiv reward:", self.scorekeeper.get_cumulative_reward())
            print(self.scorekeeper.get_score())
        elif mode == 'train':  # RL training script
            from models.CNN_PPO import CNN_PPO
            agent = CNN_PPO(test=False, total_timesteps=1000000)  # 1M steps for proper training
        elif mode == 'infer':  # RL inference script
            import tkinter as tk
            root = tk.Tk()
            w, h = 800, 600
            simon = InferInterface(root, w, h, self.data_parser, self.scorekeeper, display=True)
            def quit_app(event=None):
                root.destroy()
                exit()
            root.bind('q', quit_app)
            step_count = 0
            correct_actions = 0
            total_actions = 0
            def calculate_accuracy():
                nonlocal correct_actions, total_actions
                if total_actions > 0:
                    accuracy = (correct_actions / total_actions) * 100
                    print(f"Overall Accuracy: {correct_actions}/{total_actions} = {accuracy:.1f}%")
                    if simon.scorekeeper.logger:
                        breakdown = {}
                        for log_entry in simon.scorekeeper.logger:
                            humanoid_type = log_entry.get('humanoid_class', 'unknown')
                            action = log_entry.get('action', 'unknown')
                            correct = log_entry.get('correct_action', False)
                            if humanoid_type not in breakdown:
                                breakdown[humanoid_type] = {'correct': 0, 'total': 0, 'actions': {}}
                            breakdown[humanoid_type]['total'] += 1
                            if correct:
                                breakdown[humanoid_type]['correct'] += 1
                            if action not in breakdown[humanoid_type]['actions']:
                                breakdown[humanoid_type]['actions'][action] = 0
                            breakdown[humanoid_type]['actions'][action] += 1
                        print("Detailed Breakdown:")
                        for humanoid_type, stats in breakdown.items():
                            type_accuracy = (stats['correct'] / stats['total']) * 100 if stats['total'] > 0 else 0
                            print(f"   {humanoid_type}: {stats['correct']}/{stats['total']} = {type_accuracy:.1f}%")
                            print(f"     Actions: {dict(stats['actions'])}")
                else:
                    print("No actions taken yet")
            try:
                while True:
                    if len(simon.data_parser.unvisited) == 0 or simon.scorekeeper.remaining_time <= 0:
                        simon.data_parser.reset()
                        simon.scorekeeper.reset()
                        calculate_accuracy()
                        print("Resetting environment...")
                        correct_actions = 0
                        total_actions = 0
                    humanoid = self.data_parser.get_random()
                    simon.act(humanoid)
                    root.update()
                    step_count += 1
                    total_actions += 1
                    if simon.scorekeeper.logger and len(simon.scorekeeper.logger) > 0:
                        last_action = simon.scorekeeper.logger[-1]
                        if last_action.get('correct_action', False):
                            correct_actions += 1
                    if step_count % 10 == 0 and total_actions > 0:
                        print(f"Step {step_count} | Overall Accuracy: {correct_actions}/{total_actions} = {(correct_actions/total_actions*100):.1f}%")
                    else:
                        print(f"Inference step: {step_count}")
                    if log:
                        self.scorekeeper.save_log()
            except KeyboardInterrupt:
                print("Interrupted! Autosaving log...")
                calculate_accuracy()
                if log:
                    self.scorekeeper.save_log()
                root.destroy()
                exit()
            self.scorekeeper = simon.scorekeeper
            if log:
                self.scorekeeper.save_log()
            print("RL equiv reward:", self.scorekeeper.get_cumulative_reward())
            print(self.scorekeeper.get_score())
            root.mainloop()
        else: # Launch UI gameplay
            self.ui = UI(self.data_parser, self.scorekeeper, self.data_fp, log=log, suggest=False, days=self.days)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        prog='python3 main.py',
        description='What the program does',
        epilog='Text at the bottom of help')
    parser.add_argument('-m', '--mode', type=str, default = 'user', choices = ['user','heuristic','train','infer'],)
    parser.add_argument('-l', '--log', type=bool, default = False)
    parser.add_argument('-d', '--days', type=int, default=7)
    args = parser.parse_args()
    Main(args.mode, args.log, args.days)
