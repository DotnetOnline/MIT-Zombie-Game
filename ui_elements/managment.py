import tkinter as tk
from config import BG_COLOR, FG_COLOR

class Managment(object):
    def __init__(self, management_frame, show_main_callback):
        self.management_frame = management_frame
        self.show_main_callback = show_main_callback
        tk.Button(
            self.management_frame,
            text="Back to Main",
            command=self.show_main_callback,
            bg=BG_COLOR,
            fg=FG_COLOR,
            relief="flat"
        ).pack(pady=50)
