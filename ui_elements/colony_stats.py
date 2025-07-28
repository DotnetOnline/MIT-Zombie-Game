import tkinter as tk
import math
from config import BG_COLOR, FG_COLOR, BORDER_COLOR

class ColonyStats(object):
    def __init__(self, root, w, h):
        self.canvas = tk.Canvas(root, width=math.floor(0.2 * w), height=math.floor(0.4 * h), bg=BG_COLOR, bd=2, highlightbackground=BORDER_COLOR)
        self.canvas.place(x=750, y=275)
        
        self.w = math.floor(0.2 * w)
        self.h = math.floor(0.4 * h)
        self.center_x = self.w / 2
        self.center_y = self.h / 2 + 10
        self.radius = min(self.center_x, self.center_y) - 20

        self.stats = ["MED", "MOR", "AGR", "TEC", "DEF"]
        self.stat_colors = {
            "MED": "#FF0000",
            "MOR": "#0000FF",
            "AGR": "#00FF00",
            "TEC": "#FFFF00",
            "DEF": "#FF00FF"
        }
        self.num_stats = len(self.stats)
        self.angle = 360 / self.num_stats

        self.render()

    def render(self):
        tk.Label(self.canvas, text="Colony Stats", font=("Arial", 15), bg=BG_COLOR, fg=FG_COLOR).place(relx=0.5, y=15, anchor=tk.CENTER)
        self.draw_radar_background()
        self.draw_radar_chart([0.01, 0.01, 0.01, 0.01, 0.01]) # Initial stats made to look very small

    def draw_radar_background(self):
        # Draw spokes and labels
        for i in range(self.num_stats):
            angle_rad = math.radians(i * self.angle - 90)
            x1 = self.center_x
            y1 = self.center_y
            x2 = self.center_x + self.radius * math.cos(angle_rad)
            y2 = self.center_y + self.radius * math.sin(angle_rad)
            self.canvas.create_line(x1, y1, x2, y2, fill=FG_COLOR)
            
            lx = self.center_x + (self.radius + 15) * math.cos(angle_rad)
            ly = self.center_y + (self.radius + 15) * math.sin(angle_rad)

            cos_val = math.cos(angle_rad)
            if cos_val < -0.9:
                lx += 5

            stat_name = self.stats[i]
            color = self.stat_colors.get(stat_name, FG_COLOR)
            self.canvas.create_text(lx, ly, text=stat_name, fill=color)

        # Draw concentric polygons
        for i in range(1, 6):
            points = []
            for j in range(self.num_stats):
                angle_rad = math.radians(j * self.angle - 90)
                r = self.radius * (i / 5.0)
                x = self.center_x + r * math.cos(angle_rad)
                y = self.center_y + r * math.sin(angle_rad)
                points.append((x, y))
            self.canvas.create_polygon(points, outline=FG_COLOR, fill="")

    def draw_radar_chart(self, values):
        points = []
        for i in range(self.num_stats):
            angle_rad = math.radians(i * self.angle - 90)
            # Ensure value is within [0, 1]
            value = max(0, min(1, values[i]))
            r = self.radius * value
            x = self.center_x + r * math.cos(angle_rad)
            y = self.center_y + r * math.sin(angle_rad)
            points.append((x, y))
        
        if hasattr(self, 'radar_polygon'):
            self.canvas.delete(self.radar_polygon)
            
        # Make the radar chart more visible with brighter color and transparency
        self.radar_polygon = self.canvas.create_polygon(points, outline="red", fill="red", stipple="gray25", width=3)

    def update_stats(self, values):
        self.draw_radar_chart(values)
