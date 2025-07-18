import tkinter as tk
import os
import math
from config import BG_COLOR, FG_COLOR, BORDER_COLOR


# class
class Clock(object):
    def __init__(self, root, w, h, init_h, init_m):
        self.canvas = tk.Canvas(root, width=math.floor(0.2 * w), height=math.floor(0.3 * h), bg=BG_COLOR, bd=2, highlightbackground=BORDER_COLOR)
        self.canvas.place(x=math.floor(0.75 * w), y=100) # Adjusted y coordinate to align with other elements
        self.sticks = None
        self.image = None
        self.x_offset = 5
        self.x = math.floor(0.2 * w) / 2 + self.x_offset # Center Point x
        self.y = 150  # Center Point
        self.length = [30, 55]  # Stick Length
        self.width = [3, 6]
        self.fill = ['red', 'midnight blue']

        self.render()
        self.update_time(init_h, init_m)

    def render(self):
        tk.Label(self.canvas, text="Remaining time", font=("Arial", 15), bg=BG_COLOR, fg=FG_COLOR).place(x=self.x/2 - 9 + self.x_offset, y=30)
        self.generate_bg()
        self.generate_clock_hands()
        return

    def generate_bg(self):
        self.image = tk.PhotoImage(file=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'graphics', 'clock.gif'))  #'/home/ly30959/catkin_ws/SGAI_2023/data/clock.gif')
        self.canvas.create_image(self.x, self.y, image=self.image)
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


# # Main Function Trigger
# if __name__ == '__main__':
#     root = Clock()
#
#     # Creating Main Loop
#     while True:
#         root.update()
#         root.update_idletasks()
#         root.update_class(12, 15)
