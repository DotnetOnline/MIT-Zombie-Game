import tkinter as tk
import os
from PIL import ImageTk, Image

from gameplay.enums import ActionCost

from config import BG_COLOR, FG_COLOR, BORDER_COLOR, logo_filename

class ButtonMenu(object):
    def __init__(self, root, items):
        self.canvas = tk.Canvas(root, width=600, height=80, bg=BG_COLOR, highlightthickness=0)
        self.canvas.place(x=70, y=650)
        self.buttons = create_buttons(self.canvas, items)
        create_menu(self.buttons)

    def disable_buttons(self, remaining_time, remaining_humanoids, at_capacity):
        if remaining_humanoids == 0 or remaining_time <= 0:
            for i in range(0, len(self.buttons)):
                self.buttons[i].config(state="disabled")
        #  Not enough time left? Disable action
        if (remaining_time - ActionCost.SCRAM.value) < ActionCost.SKIP.value:
            self.buttons[0].config(state="disabled")
        if (remaining_time - ActionCost.SCRAM.value) < ActionCost.SQUISH.value:
            self.buttons[1].config(state="disabled")
        if (remaining_time - ActionCost.SCRAM.value) < ActionCost.SAVE.value:
            self.buttons[2].config(state="disabled")
        if at_capacity:
            self.buttons[0].config(state="disabled")
            self.buttons[1].config(state="disabled")
            self.buttons[2].config(state="disabled")


def create_buttons(canvas, items):
    buttons = []
    for item in items:
        # Support both (text, action) and (text, action, options) formats
        if len(item) == 3:
            text, action, options = item
        else:
            text, action = item
            options = {}
        button = tk.Button(canvas, text=text, height=2, width=15,
                           command=action, bg=BG_COLOR, fg=options.get('fg', FG_COLOR), 
                           relief="raised", borderwidth=2, highlightbackground=BORDER_COLOR,
                           activebackground=BORDER_COLOR, activeforeground=FG_COLOR)
        buttons.append(button)
    return buttons

def create_menu(buttons):
    for i, button in enumerate(buttons):
        button.pack(side=tk.LEFT, padx=10, pady=20)
