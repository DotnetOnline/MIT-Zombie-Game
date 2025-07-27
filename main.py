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
    def __init__(self, mode, log, days, tutorial=False):
        self.data_fp = os.getenv("SGAI_DATA", default='data')
        self.data_parser = DataParser(self.data_fp)
        self.days = days
        shift_length = 720
        capacity = 6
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
            # Start non-invasive game duration tracking
            self.scorekeeper.start_game_timer()
            self.ui = UI(self.data_parser, self.scorekeeper, self.data_fp, log=log, suggest=False, days=self.days, tutorial=tutorial)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        prog='python3 main.py',
        description='What the program does',
        epilog='Text at the bottom of help')
    parser.add_argument('-m', '--mode', type=str, default = 'user', choices = ['user','heuristic','train','infer'],)
    parser.add_argument('-l', '--log', type=bool, default = False)
    parser.add_argument('-d', '--days', type=int, default=7)
    args = parser.parse_args()
    
    if args.mode == 'user':
        from config import BG_COLOR, FG_COLOR, BUTTON_BG_COLOR, logo_filename
        from instructions_screen import show_instructions
        
        def start_game():
            start_root.destroy()
            # Ask if user wants tutorial
            tutorial_root = tk.Tk()
            tutorial_root.title('Tutorial')
            tutorial_root.geometry('600x400')
            tutorial_root.configure(bg=BG_COLOR)
            tutorial_root.resizable(False, False)
            
            # Center the window
            tutorial_root.geometry("+%d+%d" % (tutorial_root.winfo_screenwidth()//2 - 300, tutorial_root.winfo_screenheight()//2 - 200))
            
            question_label = tk.Label(tutorial_root, text='Would you like to start with the tutorial?', 
                                    font=('Arial', 16, 'bold'), fg=FG_COLOR, bg=BG_COLOR)
            question_label.pack(pady=30)
            
            button_frame = tk.Frame(tutorial_root, bg=BG_COLOR)
            button_frame.pack(pady=20)
            
            def start_with_tutorial():
                tutorial_root.destroy()
                Main(args.mode, args.log, args.days, tutorial=True)
            
            def start_without_tutorial():
                tutorial_root.destroy()
                Main(args.mode, args.log, args.days, tutorial=False)
            
            yes_button = tk.Button(button_frame, text='Yes', font=('Arial', 14), 
                                 bg=BUTTON_BG_COLOR, fg=FG_COLOR, command=start_with_tutorial, width=12, height=2)
            yes_button.pack(side=tk.LEFT, padx=10)
            
            no_button = tk.Button(button_frame, text='No', font=('Arial', 14), 
                                bg=BUTTON_BG_COLOR, fg=FG_COLOR, command=start_without_tutorial, width=12, height=2)
            no_button.pack(side=tk.LEFT, padx=10)
            
            tutorial_root.mainloop()
        
        import tkinter as tk
        import os
        from PIL import Image, ImageTk
        start_root = tk.Tk()
        start_root.title('BWSI SGAI 2025 - Colony Management Game')
        w, h = 1280, 800
        start_root.geometry(f'{w}x{h}')
        start_root.resizable(False, False)
        start_root.configure(bg=BG_COLOR)
        main_frame = tk.Frame(start_root, bg=BG_COLOR)
        main_frame.pack(fill='both', expand=True)
        # Logo at top left
        logo_path = os.path.join('ui_elements', 'graphics', logo_filename)
        if os.path.exists(logo_path):
            logo_img = Image.open(logo_path)
            logo_img = logo_img.resize((300, 60))
            logo_photo = ImageTk.PhotoImage(logo_img)
            logo_label = tk.Label(main_frame, image=logo_photo, bg=BG_COLOR, borderwidth=0, highlightthickness=0)
            logo_label.image = logo_photo
            logo_label.place(x=20, y=20)
        # Title and slogan centered vertically and horizontally
        title_label = tk.Label(main_frame, text='BWSI SGAI 2025 - Colony Management Game', font=('Arial', 32, 'bold'), fg=FG_COLOR, bg=BG_COLOR)
        title_label.place(relx=0.5, rely=0.32, anchor='center')
        slogan_label = tk.Label(main_frame, text='Lead your colony to survival and success!', font=('Arial', 20, 'italic'), fg='#FFCC00', bg=BG_COLOR)
        slogan_label.place(relx=0.5, rely=0.39, anchor='center')
        # Start and Instructions buttons centered below, same size and font
        start_button = tk.Button(main_frame, text='Start', font=('Arial', 20), bg=BUTTON_BG_COLOR, fg=FG_COLOR, command=start_game, width=18, height=2)
        start_button.place(relx=0.5, rely=0.50, anchor='center')
        instructions_button = tk.Button(main_frame, text='Instructions', font=('Arial', 20), bg=BUTTON_BG_COLOR, fg=FG_COLOR, command=show_instructions, width=18, height=2)
        instructions_button.place(relx=0.5, rely=0.67, anchor='center')
        start_root.mainloop()
    else:
        Main(args.mode, args.log, args.days)
