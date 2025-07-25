import math
import tkinter as tk
import tkinter.font as tkfont

from config import BG_COLOR, FG_COLOR, BORDER_COLOR

class CapacityMeter(object):
    def __init__(self, root, w, h, max_cap):
        self.canvas = tk.Canvas(root, width=math.floor(0.12 * w), height=math.floor(0.72 * h), bg=BG_COLOR, bd=2, highlightbackground=BORDER_COLOR)
        self.canvas.place(x=1050, y=20)
        self.w = math.floor(0.12 * w)
        self.h = math.floor(0.72 * h)
        self.max_cap = max_cap

        self.seats = []
        self.capacity_text = None
        self.render()

    def render(self):
        tk.Label(self.canvas, text="Capacity", font=("Arial", 15), bg=BG_COLOR, fg=FG_COLOR).place(relx=0.5, y=22, anchor=tk.CENTER)
        # Dynamically determine rows/cols based on max_cap
        cols = 2
        rows = max(5, math.ceil(self.max_cap / cols))
        # Calculate available space
        available_width = self.w - 20  # Leave 10px margin on each side
        available_height = self.h - 100  # Space for title (40px) and text (60px)
        total_spacing_width = available_width * 0.15  # 15% of width for spacing
        total_spacing_height = available_height * 0.2  # 20% of height for spacing
        seat_width = (available_width - total_spacing_width) / cols
        seat_height = (available_height - total_spacing_height) / rows
        seat_size = min(seat_width, seat_height)  # Keep squares
        spacing_x = (available_width - (cols * seat_size)) / (cols + 1)
        spacing_y = (available_height - (rows * seat_size)) / (rows + 1)
        start_x = 10 + spacing_x  # Start with margin + spacing
        start_y = 50 + spacing_y  # Start after title + spacing
        for row in range(rows):
            for col in range(cols):
                seat_idx = row * cols + col
                if seat_idx >= self.max_cap:
                    break
                x = start_x + col * (seat_size + spacing_x)
                y = start_y + row * (seat_size + spacing_y)
                glow_seat = self.canvas.create_rectangle(
                    x - 2, y - 2, x + seat_size + 2, y + seat_size + 2,
                    fill="", outline="darkred", width=1
                )
                seat = self.canvas.create_rectangle(
                    x, y, x + seat_size, y + seat_size,
                    fill="", outline=BORDER_COLOR, width=2, stipple="gray75"
                )
                self.seats.append((seat, glow_seat))
        self.capacity_text = self.canvas.create_text(self.w/2, self.h - 30, text="", font=("Arial", 12), fill=FG_COLOR)
        self.update_fill(0)

    def update_fill(self, current_cap):
        # Reset all seats to empty
        for seat, glow in self.seats:
            self.canvas.itemconfig(seat, fill="", stipple="gray75")
            self.canvas.itemconfig(glow, outline="darkred")
        # Fill seats up to current capacity with red glow
        for i in range(min(current_cap, len(self.seats))):
            seat, glow = self.seats[i]
            self.canvas.itemconfig(seat, fill=BORDER_COLOR, stipple="")
            self.canvas.itemconfig(glow, outline=BORDER_COLOR)
        if self.capacity_text is not None:
            self.canvas.itemconfig(self.capacity_text, text=f"{current_cap}/{self.max_cap}")

    def set_max_cap(self, new_max_cap):
        self.max_cap = new_max_cap
        self.canvas.delete("all")
        self.seats = []
        self.render()
