import tkinter as tk
from tkinter import ttk
import sys
import json
import datetime
import os

class EndScreen:
    def __init__(self, survivors, food, morale, stats_dict, scorekeeper=None):
        self.scorekeeper = scorekeeper
        self.root = tk.Tk()
        self.root.title("Game Over - Final Score")
        self.root.geometry("900x850")  # Made bigger to accommodate all content
        self.root.configure(bg="#181818")

        # Calculate total score
        total_stats = sum(stats_dict.values())
        total_skills = len(stats_dict)  # Number of skills
        total_score = survivors + (total_stats * 0.05) + (food * 0.05) + (morale * 0.05) + (total_skills * 0.5)
        
        # Log final score to scorekeeper for Firebase data
        if self.scorekeeper:
            self.scorekeeper.log_final_score(survivors, food, morale, stats_dict)

        tk.Label(self.root, text="Game Over!", font=("Segoe UI", 18, "bold"), bg="#181818", fg="#ff4444").pack(pady=(20, 8))
        
        # Display total score prominently
        tk.Label(self.root, text=f"FINAL SCORE: {total_score:.1f}", font=("Segoe UI", 20, "bold"), bg="#181818", fg="#00ff00").pack(pady=(8, 15))
        
        tk.Label(self.root, text=f"Survivors Remaining: {survivors}", font=("Segoe UI", 13), bg="#181818", fg="#ffffff").pack(pady=3)
        tk.Label(self.root, text=f"Food Remaining: {food}", font=("Segoe UI", 13), bg="#181818", fg="#ffffff").pack(pady=3)
        tk.Label(self.root, text=f"Morale: {morale}", font=("Segoe UI", 13), bg="#181818", fg="#ffffff").pack(pady=3)
        tk.Label(self.root, text="Total Stats:", font=("Segoe UI", 13, "bold"), bg="#181818", fg="#ffcc00").pack(pady=(15, 4))
        for stat, value in stats_dict.items():
            tk.Label(self.root, text=f"{stat}: {value}", font=("Segoe UI", 11), bg="#181818", fg="#cccccc").pack(pady=1)
        
        # Score breakdown
        tk.Label(self.root, text="Score Breakdown:", font=("Segoe UI", 13, "bold"), bg="#181818", fg="#ffcc00").pack(pady=(15, 4))
        tk.Label(self.root, text=f"Survivors: {survivors} points", font=("Segoe UI", 10), bg="#181818", fg="#cccccc").pack(pady=1)
        tk.Label(self.root, text=f"Total Stats ({total_stats}) × 0.05: {total_stats * 0.05:.1f} points", font=("Segoe UI", 10), bg="#181818", fg="#cccccc").pack(pady=1)
        tk.Label(self.root, text=f"Food ({food}) × 0.05: {food * 0.05:.1f} points", font=("Segoe UI", 10), bg="#181818", fg="#cccccc").pack(pady=1)
        tk.Label(self.root, text=f"Morale ({morale}) × 0.05: {morale * 0.05:.1f} points", font=("Segoe UI", 10), bg="#181818", fg="#cccccc").pack(pady=1)
        tk.Label(self.root, text=f"Skills ({total_skills}) × 0.5: {total_skills * 0.5:.1f} points", font=("Segoe UI", 10), bg="#181818", fg="#cccccc").pack(pady=1)
        
        # Data submission section
        self.status_label = tk.Label(self.root, text="", font=("Segoe UI", 10), bg="#181818", fg="#00ff00")
        self.status_label.pack(pady=(15, 4))
        
        # Submit data automatically and show status
        self.submit_session_data()
        
        # Save data to local results file
        self.save_local_results(survivors, food, morale, stats_dict, total_score)
        
        tk.Button(self.root, text="EXIT GAME", font=("Segoe UI", 12, "bold"), bg="#aa2222", fg="#ffffff", command=self.exit_game).pack(pady=15)
        self.root.protocol("WM_DELETE_WINDOW", self.exit_game)
        self.root.mainloop()
    
    def exit_game(self):
        self.root.destroy()
        sys.exit(0)
    
    def save_local_results(self, survivors, food, morale, stats_dict, total_score):
        """Save game results to local results.txt file"""
        try:
            # Get all logged data from scorekeeper
            if self.scorekeeper:
                game_data = self.scorekeeper.get_all_logged_data()
            else:
                game_data = {}
            
            # Create result entry
            result_entry = {
                "timestamp": datetime.datetime.now().isoformat(),
                "game_results": {
                    "final_score": total_score,
                    "survivors_remaining": survivors,
                    "food_remaining": food,
                    "morale": morale,
                    "stats": stats_dict
                },
                "firebase_data": game_data
            }
            
            # Check if results.txt exists and load existing data
            results_file = "results.txt"
            all_results = []
            
            if os.path.exists(results_file):
                try:
                    with open(results_file, 'r') as f:
                        content = f.read().strip()
                        if content:
                            all_results = json.loads(content)
                except (json.JSONDecodeError, FileNotFoundError):
                    all_results = []
            
            # Append new result
            all_results.append(result_entry)
            
            # Save updated results
            with open(results_file, 'w') as f:
                json.dump(all_results, f, indent=2)
            
            print(f"[LOCAL] Game results saved to {results_file}")
            
        except Exception as e:
            print(f"[ERROR] Failed to save local results: {e}")
    
    def submit_session_data(self):
        """Submit session data to remote server"""
        if self.scorekeeper is None:
            self.status_label.config(text="[WARNING] No game data available to submit", fg="#ffaa00")
            return
        
        try:
            # End non-invasive game duration tracking
            self.scorekeeper.end_game_timer()
            
            self.status_label.config(text="[UPLOADING] Submitting game data to server...", fg="#00aaff")
            self.root.update()  # Force UI update
            
            session_id = self.scorekeeper.submit_session_data()
            
            if session_id:
                self.status_label.config(
                    text=f"[SUCCESS] Game data submitted successfully!\n\nYour Session ID (for survey):", 
                    fg="#00ff00"
                )
                
                # Add selectable session ID text widget
                session_id_text = tk.Text(
                    self.root,
                    height=1,
                    width=50,
                    font=("Courier New", 12, "bold"),
                    bg="#333333",
                    fg="#00ff00",
                    relief="sunken",
                    bd=2,
                    wrap=tk.NONE
                )
                session_id_text.insert("1.0", session_id)
                session_id_text.config(state="disabled")  # Make read-only but still selectable
                session_id_text.pack(pady=(5, 10))
                
                # Show data summary
                data = self.scorekeeper.get_all_logged_data()
                summary_text = (
                    f"Data Summary:\n"
                    f"• AI used on days: {data.get('ai_takeover_days', [])}\n"
                    f"• Player saved: {data.get('player_survivors_saved', 0)} survivors\n"
                    f"• AI saved: {data.get('ai_survivors_saved', 0)} survivors\n"
                    f"• Accurate zombie squishes: {data.get('zombies_squished_accurately', 0)}"
                )
                
                summary_label = tk.Label(
                    self.root, 
                    text=summary_text, 
                    font=("Segoe UI", 10), 
                    bg="#181818", 
                    fg="#cccccc",
                    justify=tk.LEFT
                )
                summary_label.pack(pady=(5, 10))
                
            else:
                self.status_label.config(
                    text="[INFO] Data saved locally (remote storage not configured)\n\nTo enable remote storage, see README for setup instructions", 
                    fg="#ffaa00"
                )
        except Exception as e:
            self.status_label.config(
                text=f"[ERROR] Error submitting data: {str(e)[:50]}...", 
                fg="#ff6666"
            ) 