import tkinter as tk
import os
import math
from config import BG_COLOR, FG_COLOR, BORDER_COLOR


# class
class Clock(object):
    def __init__(self, root, w, h, init_h, init_m):
        self.canvas = tk.Canvas(root, width=math.floor(0.2 * w), height=math.floor(0.3 * h), bg=BG_COLOR, bd=2, highlightbackground=BORDER_COLOR)
        self.canvas.place(x=750, y=20)
        self.sticks = None
        self.image = None
        self.x_offset = 5
        self.x = math.floor(0.2 * w) / 2 + self.x_offset # Center Point x
        self.y = math.floor(0.3*h) / 2  # Center Point
        self.length = [30, 55]  # Stick Length
        self.width = [3, 6]
        self.fill = [BORDER_COLOR, BORDER_COLOR]  # Use config border color for both hands
        self.root = root
        self.real_time_enabled = False
        self.update_callback = None

        self.render()
        self.update_time(init_h, init_m)

    def render(self):
        tk.Label(self.canvas, text="Remaining time", font=("Arial", 15), bg=BG_COLOR, fg=FG_COLOR).place(x=self.x/2 - 9 + self.x_offset, y=10)
        self.generate_bg()
        self.generate_clock_hands()
        return

    def generate_bg(self):
        # Draw red circle background instead of loading image
        radius = min(self.length[1] + 10, 70)  # Size based on longest hand + margin
        
        # Draw outer circle (border)
        self.canvas.create_oval(
            self.x - radius - 2, self.y - radius - 2,
            self.x + radius + 2, self.y + radius + 2,
            outline=BORDER_COLOR, width=3, fill=""
        )
        
        # Draw inner circle (clock face)
        self.canvas.create_oval(
            self.x - radius, self.y - radius,
            self.x + radius, self.y + radius,
            outline=FG_COLOR, width=1, fill=BG_COLOR
        )
        
        # Draw hour markers (12 tick marks)
        for i in range(12):
            angle = math.radians(i * 30 - 90)  # 30 degrees per hour, start at top
            inner_radius = radius - 8
            outer_radius = radius - 3
            
            x1 = self.x + inner_radius * math.cos(angle)
            y1 = self.y + inner_radius * math.sin(angle)
            x2 = self.x + outer_radius * math.cos(angle)
            y2 = self.y + outer_radius * math.sin(angle)
            
            # Make 12, 3, 6, 9 markers thicker
            width = 3 if i % 3 == 0 else 1
            self.canvas.create_line(x1, y1, x2, y2, fill=FG_COLOR, width=width)
        
        # Draw center dot
        self.canvas.create_oval(
            self.x - 3, self.y - 3, self.x + 3, self.y + 3,
            fill=BORDER_COLOR, outline=""
        )
        return

    def generate_clock_hands(self):
        self.sticks = []
        for i in range(2):
            store = self.canvas.create_line(self.x, self.y, self.x + self.length[i], self.y + self.length[i],
                                            width=self.width[i-1], fill=self.fill[i])
            self.sticks.append(store)
        return

    def update_time(self, h, m):
        now = (h * 5 + m / 12, m)
        # Changing Stick Coordinates
        for n, i in enumerate(now):
            x, y = self.canvas.coords(self.sticks[n])[0:2]
            cr = [x, y, self.length[n] * math.cos(math.radians(i * 6) - math.radians(90)) + self.x,
                  self.length[n] * math.sin(math.radians(i * 6) - math.radians(90)) + self.y]
            self.canvas.coords(self.sticks[n], tuple(cr))
        return

    def start_real_time_updates(self, update_callback):
        self.real_time_enabled = True
        self.update_callback = update_callback
        self._update_real_time()

    def stop_real_time_updates(self):
        self.real_time_enabled = False
        self.update_callback = None

    def _update_real_time(self):
        if self.real_time_enabled and self.update_callback:
            self.update_callback()
            self.root.after(1000, self._update_real_time)


# # Main Function Trigger
# if __name__ == '__main__':
#     root = Clock()
#
#     # Creating Main Loop
#     while True:
#         root.update()
#         root.update_idletasks()
#         root.update_class(12, 15)
