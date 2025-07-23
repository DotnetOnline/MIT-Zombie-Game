import math
import tkinter as tk
import tkinter.font as tkfont

from config import BG_COLOR, FG_COLOR, BORDER_COLOR

class CapacityMeter(object):
    def __init__(self, root, w, h, max_cap):
        self.canvas = tk.Canvas(root, width=math.floor(0.1 * w), height=math.floor(0.7 * h), bg=BG_COLOR, bd=2, highlightbackground=BORDER_COLOR)
        self.canvas.place(x=math.floor(0.8 * w) + 60, y=20)
        self.w = math.floor(0.1 * w)
        self.h = math.floor(0.7 * h)
        self.max_cap = max_cap

        self.meter = None
        self.capacity_text = None
        self.render()

    def render(self):
        tk.Label(self.canvas, text="Capacity", font=("Arial", 15), bg=BG_COLOR, fg=FG_COLOR).place(relx=0.5, y=15, anchor=tk.CENTER)
        
        meter_top = 40
        meter_bottom = self.h - 60
        meter_height = meter_bottom - meter_top

        self.meter_bg = self.canvas.create_rectangle(self.w/2 - 20, meter_top, self.w/2 + 20, meter_bottom, fill="grey", outline="")
        
        # Draw division lines
        if self.max_cap > 0:
            for i in range(1, self.max_cap):
                y = meter_bottom - (i / self.max_cap) * meter_height
                self.canvas.create_line(self.w/2 - 20, y, self.w/2 + 20, y, fill="black")

        self.meter_fill = self.canvas.create_rectangle(self.w/2 - 20, meter_bottom, self.w/2 + 20, meter_bottom, fill="green", outline="")
        
        self.capacity_text = self.canvas.create_text(self.w/2, self.h - 30, text="", font=("Arial", 12), fill=FG_COLOR)
        if self.capacity_text is None:
            self.capacity_text = 0

        self.update_fill(0)

    def update_fill(self, current_cap):
        meter_top = 40
        meter_bottom = self.h - 60
        meter_height = meter_bottom - meter_top
        
        if self.max_cap > 0:
            fill_height = (current_cap / self.max_cap) * meter_height
            self.canvas.coords(self.meter_fill, self.w/2 - 20, meter_bottom - fill_height, self.w/2 + 20, meter_bottom)
        
        if self.capacity_text is not None:
            self.canvas.itemconfig(self.capacity_text, text=f"{current_cap}/{self.max_cap}")
