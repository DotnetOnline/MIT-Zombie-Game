import tkinter as tk
from tkinter import ttk

class EndScreen:
    def __init__(self, survivors, food, morale, stats_dict):
        self.root = tk.Tk()
        self.root.title("Game Over - Final Score")
        self.root.geometry("500x400")
        self.root.configure(bg="#181818")

        tk.Label(self.root, text="Game Over!", font=("Segoe UI", 22, "bold"), bg="#181818", fg="#ff4444").pack(pady=(30, 10))
        tk.Label(self.root, text=f"Survivors Remaining: {survivors}", font=("Segoe UI", 16), bg="#181818", fg="#ffffff").pack(pady=5)
        tk.Label(self.root, text=f"Food Remaining: {food}", font=("Segoe UI", 16), bg="#181818", fg="#ffffff").pack(pady=5)
        tk.Label(self.root, text=f"Morale: {morale}", font=("Segoe UI", 16), bg="#181818", fg="#ffffff").pack(pady=5)
        tk.Label(self.root, text="Total Stats:", font=("Segoe UI", 16, "bold"), bg="#181818", fg="#ffcc00").pack(pady=(20, 5))
        for stat, value in stats_dict.items():
            tk.Label(self.root, text=f"{stat}: {value}", font=("Segoe UI", 14), bg="#181818", fg="#cccccc").pack(pady=2)
        ttk.Button(self.root, text="Exit", command=self.root.destroy).pack(pady=30)
        self.root.mainloop() 