import math
import tkinter as tk

from os.path import join
from PIL import ImageTk, Image
from config import BORDER_COLOR, FG_COLOR

class GameViewer(object):
    def __init__(self, root, w, h, data_fp, humanoid):
        self.canvas = tk.Canvas(root, width=math.floor(0.5 * w), height=math.floor(0.75 * h), bg=BORDER_COLOR, highlightbackground=BORDER_COLOR, bd=2)
        self.canvas.place(x=60, y=20)
        self.canvas.update()

        self.photo = None
        self.create_photo(join(data_fp, humanoid.fp))

    def delete_photo(self, event=None):
        self.canvas.delete('photo')

    def create_photo(self, fp):
        self.canvas.delete('photo')
        self.photo = display_photo(fp, self.canvas.winfo_width(), self.canvas.winfo_height())
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo, tags='photo')

    def display_score(self, score):
        self.delete_photo()
        self.canvas.create_text(10, 10, anchor=tk.NW, text="FINAL SCORE", font=("Arial", 30), fill=FG_COLOR)
        self.canvas.create_text(10, 50, anchor=tk.NW, text=f"Killed {score['killed']}", font=("Arial", 15), fill=FG_COLOR)
        self.canvas.create_text(10, 75, anchor=tk.NW, text=f"Saved {score['saved']}", font=("Arial", 15), fill=FG_COLOR)


def display_photo(img_path, w, h):
    img = Image.open(img_path)
    resized = img.resize((w, h), Image.Resampling.LANCZOS)

    tk_img = ImageTk.PhotoImage(resized)
    return tk_img
