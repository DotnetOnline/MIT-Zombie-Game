import tkinter as tk
from tkinter import ttk, messagebox
from config import BG_COLOR, FG_COLOR, DAYS, BORDER_COLOR
from gameplay.survivors import Survivor, survivor_list
import re
import matplotlib
matplotlib.use('Agg')  #Agg for life
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
from PIL import Image, ImageTk
import os
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image, ImageTk
import io
import json
from ui_elements.end_screen import EndScreen
import random
from ui_elements.event_layout import EventLayout
import functools


# Define unique events and effects for each type
def medical_kill_survivors(self, n):
    global survivor_list
    eligible = [s for s in survivor_list if not getattr(s, 'is_new_today', False)]
    if eligible:
        to_remove = min(n, len(eligible))
        removed = random.sample(eligible, to_remove)
        survivor_list = [s for s in survivor_list if s not in removed]
        if hasattr(self, 'management_frame') and self.management_frame:
            messagebox.showinfo("Medical Event", f"A deadly outbreak! {to_remove} survivors died.")
        self.update_colony_gains()
        if hasattr(self, 'survivor_count_label'):

            self.survivor_count_label.config(text=str(len(survivor_list)))

def medical_reduce_stat(self):
    self.accumulated_stats["Medicine"] = max(0, self.accumulated_stats["Medicine"] - 5)
    if hasattr(self, 'management_frame') and self.management_frame:
        messagebox.showinfo("Medical Event", "Infection spreads! -5 Medicine stat.")

def medical_no_gain(self):
    self._medical_no_gain = True
    if hasattr(self, 'management_frame') and self.management_frame:
        messagebox.showinfo("Medical Event", "Medical supplies spoiled! No medicine gain today.")

def morale_double_drop(self):
    self._morale_double_drop = True
    if hasattr(self, 'management_frame') and self.management_frame:
        messagebox.showinfo("Morale Event", "Panic! Morale drop is doubled today.")

def morale_desertion(self):
    global survivor_list
    eligible = [s for s in survivor_list if not getattr(s, 'is_new_today', False)]
    if eligible:
        s = random.choice(eligible)
        survivor_list.remove(s)
        if hasattr(self, 'management_frame') and self.management_frame:
            messagebox.showinfo("Morale Event", f"Desertion! {s.name} left the colony.")
        self.update_colony_gains()
        if hasattr(self, 'survivor_count_label'):
            self.survivor_count_label.config(text=str(len(survivor_list)))

def morale_minimum(self):
    self.morale = min(self.morale, 10)
    if hasattr(self, 'morale_label'):
        self.morale_label.config(text=str(self.morale))
    if hasattr(self, 'management_frame') and self.management_frame:
        messagebox.showinfo("Morale Event", "Rumors spread! Morale set to minimum (10) for today.")

def agriculture_reduce_gain(self):
    self._agriculture_reduce_gain = 0.25
    if hasattr(self, 'management_frame') and self.management_frame:

        messagebox.showinfo("Agriculture Event", "Crop blight! Food gain reduced by 75% today.")

def agriculture_spoil_food(self):
    loss = min(30, self.total_food_storage)
    self.total_food_storage -= loss
    if hasattr(self, 'food_label'):

        self.food_label.config(text=f"{self.total_food_storage} / {self.max_food_storage}")
    if hasattr(self, 'management_frame') and self.management_frame:

        messagebox.showinfo("Agriculture Event", f"Pests! Lost {loss} food from storage.")

def agriculture_no_gain(self):
    self._agriculture_no_gain = True
    if hasattr(self, 'management_frame') and self.management_frame:

        messagebox.showinfo("Agriculture Event", "Drought! No food gain this day.")

def technology_van_seats(self):
    self._van_seat_penalty = 3
    if hasattr(self, 'management_frame') and self.management_frame:

        messagebox.showinfo("Technology Event", "@̷͙̪͓͔̘̝̰̖̆̀̀͒͐͐̍̂̂̇͘#̶̖͉̘̥̦͔̞̲͙̞́͜$̷̡̼̊̒͝%̵̧̢̧̡̹̫̙͇͖̣̗͑́̔̕^̷̢͎̦͎̝͓̣̺́&̵̦̲̄̐̈́̊̏̿̈́͌͗̀̿̕̚*̴͎̪̯̫͔͉̈͆͋͋̀(̶̢̩͓͖̲̾̿́̓̄͋́̿̄̕͝)̴̡̬͎̱̳̙̠̥̪͔̺̭̭̖̔̽̊(̷̨̡̣̤̰̟̿́̉̈́͆̇͐̈́̇̀̎̅͜ͅ*̴̢̨̰͕̫͖̋͝&̵̢̻̰͇̲͇̘̟̩͍̪͆͌͑̓̈͆͌̌͘ͅ^̸̺̳̭̬̪̞̅̑̂̃͑̾̔̀͐̈̚͠%̶̨̢͖̥͖̭͙͈̪̝͍̈́̈́́̇̌̈́̋͐̏̃̄̓͜͠͝͠$̸̹̩̠̬̼̳͙̬͋́̍̍̐́̒͗̎͘͝#̴̨͚̜̭̥̥̙̮́̏̅̉̈́͜@̵̮̤̭̹̺͙̗̬̬͓̗͈̭͕̥̈́͐̓͑̓͌̈̒̔́͘#̶͔̼̫̼̞̠̫͓̎́̑͘$̶̳̈́̅̿͆̃͗̔́͑́̉%̷̣̮̩̩͈̮͍̱̟̞͐́̎͂̑̏̈́̂͗̕͘͝^̴͕̟̟͇̱͇̓̏̋̐&̸̧͙̰͚̭͎̱̹̘̥̣͎̲͉̎͐̓̈́̿̾͌̕͜͠*̴̥̦̜͚̹͈͇͖̞̖̖̠͚͕̌͐̀̿͌͐̄͜@̵̢̨̛̮̖͕̠͔̹̫͖̲̊̈́̄̓̍́̿̓͌̌̇̾͘͝#̴̧͖̲̪͗̋͗$̴̳̱̩͂̋̄͒̏͝%̴͚̱̝̳̞̻̦̯̅͌̍̚͜ͅ^̸̘͍͍̎́̓͂̾̀̕̚͜&̷̢̢̱͎̻̼͊̆́͊͌̐͛͑̃̕*̴̙͕̣̥͇̠̙̫̞̺̽͠(̷̧̩̺̼̻̪̮͖̻̺̭̞́͛͂͝ͅ)̵͖̭̬̳̹̗̑̆͐̌͐̏̉͂̈͘͝͝(̵̡̧͈̣͕̱͕̘̖̫̻͔̝̩̈͜*̶̧̢̥̺̲̼̪̱̫̹͍̪͛̉́̊̎̉͌̐̚̚̚͜͝&̶̧̳͈̼̍̇̂͛͐̍̈́͐̑͛̑̈̕^̴͙͚̗͉̻̙͌͜͝%̷̧͓̬̲͙͚̘͓̩̊$̶̨̥̰̹͕͚̩̻̯̤̳̱͈̹̦̈́͊̈́̔#̵̡̥̥̺͍͚̳̥̥͓̱͈̤͑̽́͋̅͑@̵̨̰̹̫̠͑͋͋̋̀̇̕͠#̸̛̥͕̫̣͖͓͎͎͋͆̏͊̇̈̒͋͐̈͒͜$̸̹͉̠͔̮̉́̚%̶̛̹̳̘͖̜̠̙̒̈́͂̏̎̊̌͜͝͝^̵̡͎̩̻̱͈͇̙̖̦̼͗̊͜&̶͚̮̅̀͂́̒́̑̀͂̈́̌̍̚͘͝*̶̨̛̛̣̦̫͉͎̰͔̟͊́̑͒͆@̷̛̱̦̥͍͙̯̱̩͕̗͓̙̩͌̈́̋͌̃́͒̔͋̇̽̒͝͝#̶̲̪̖̬̬͓̱̗̩̳̖̰̘̝͛͐̍͐̚̚͝ͅ$̴̨̛͖̙̿͌͛̀̿̎̔͛͝%̴̧̧̤̣̪͈̣̭̲̪̲̠̤̭̎̐̈́͆̊̓̅̌́̋̊́^̵̲͈̳̰̻̯̭͔̬͈̭͕̗͙̂̍͗̿̈́́́̆͠͝ͅ&̸̯̰͎͙͕̟͓̯͇͕̖̪͔̼̆͜*̸̮͍̗̱̙̬̔̇́́͝(̷̞͍̥̤͐͗̈́̔́̄͠)̴̡̳͔̲̹̞̞̫͆̾̑̈̾̈́̓̀͆̓̎̄̓̐͘(̸͖̱̳͍̮̘͓̫͉͖̪̲̬̟̂̃̋͌̈̈́̚*̶̢̨̰̬͈͖͇̯̯̥̬̖̠̐̅́̇̕͜&̵̢̡̛̺̮̮̜̼͎̮̦̻̫̏̉̀̈̌͛̈́̂͐͊͌͠^̸̠̟̣͖̎̒̀̾̐̄̃̀͂͊̒̏͜͝͝%̶̡̛̛̦͎̜͖̍̔̔̒͗̍́̓̅́̏$̵̦̤̦̯̣̟̀̄ͅ#̶̝͚́̀͌̉͝@̸̢̨̛̰̱̩̯̭̬̼̗̘̞̜̤̬̓̈̍̿͒̓͠#̶̩̖̼͎̱͓͕̪̠̙͇̻̓̔̌͘͜$̵̢̨̺̖͙̰̝̯͉̞̜̟̱͍̻̈̉̀͊̿͌͒̂͆͘̚%̶̡̧͍̝͇̥̪̟̜̗͔̮̾̿̈^̷̬̳̱̳͉̟̱̠̞̏̇̔̑̀̒̐͋̔́̍̈́̈́͠ͅ&̴̨̫̬͇̙̜̻͙̑̈́̂̌͜͜͝*̵̧̛͔̫̀̔͗͐͆͠@̴̛̯̗̈́͋͒͒̀͑͒̓͋̚͘͝#̷̮͇̄͝ͅ$̵̱̫̞̣̬̜͇̰̲͓̦̗͆̇̽̽̎̿̈́%̵̧̦̝̹̠̼͕̺̮̻̙͈̘͈̀̒̅̈̔̒͛̓̂̈́̿̿͝͝^̴̟͉̺͔̻̭̹̹̹̑͒͊̒͗̓̕͠͝&̵̝̳̱͍̥͎̦̼̦̟̞̬̘͉̈́̈́̈́̆͐̏͛̄͐̐̄͂*̴̡̤̭̗̝̦̺̠͚̞͕̞̪̲̎̈́̓͐̔͂͒̀̍͑̚̕͝ͅ(̷̲̜͉̜̮̣̰̠͎̟̇̓̋̃́́͋̀͐̀͘͠)̷̢̙̺̟̗͍̘́̑(̸̨̛̭͉̹̲̝͔̤̇́͆͌͆͗̀̓̌̀̉̄̚͝*̶̢͙̝̫̤͕̳̼̥̫̰̇̇̈͐̆̓͊&̵̞͚̾̈́̍̊͠͝^̸̦͉̩̤̲̈́͜%̷̧̺̩͕͖͕̣̫̖̙̇͌$̸̢̱̪͓̩̭͇̻̠͔̐̋͌͜ͅ#̴͙̘̹̰͉͔̩͍̫̦͇̫͇̹̣̃̿́͌̓̒̈́̀̃@̸̡̟̹̬̳̳̫̳̻͍͇͆#̸̠̰̏̊͐͘͝$̵̟̟͙͋̔̀̈̆̓͛̑̈͘%̵̛͔̤̬̹̪̫̠̯͕̇̅͆́̎̋͗͊̈́̏̂͊̚͜͝^̵̠͍̬̲͈̹̥̖͔͝&̷̼͉̬̭̗̗͎̺̦͍̻̘͎̾͂̉̎̋̿͜*̶̟͓̬̱͓̟̘̮̠͊̀̋̀̈́̈́̈́͑̉̌̍͐͆̾̚@̵̲̭̜͈̫̫̹͚̬̋̆̀#̵̨̝̖̳̽̒͆̓̇̊̒͑̓̈́̈́̀́̕͘ͅ$̵̧͇̙̝̦̬̻̮͎͔̗͕͑̑͛͋͌̊͠͝%̸̬̩͈̞͂̅̔͛̆̓̋̓͌̕^̵̡̘̠͍̪̜͉͍͖͍̗͒&̴̞̹̙͎͓̫̳̱̮̥̖̟̜̻̑̋*̷̥̻̎͂̔̂̈͑̇̓̑̐͒̋̀͝(̸̛̘̜͍͓̇̀͊͗̆̌͆̒͛͂̀̈́͊̚)̸̡̫̱̫̰̱͙͇̠̣͓̠̯̺̹͆͗̒(̵̧̛̠̜̙̜͌̒̀̽̌͗͗͝*̶͚̥̭͓̳̙͍̳͇̯͆̀͑͆̋̕̕͝&̷̛̖̱̬̫̺̹̪̬̮̭͕͎̌̐̌̂̿̽̿́̆̎̃̅̈́ͅͅ^̴͇̝̳̠͑͑́̉̊̊̍%̶̡͆̇$̷̮̯̫͔̞̠͉̮̗̹͔̪̩͎͊̑͘͝͝#̴̢̭͓̠̲̫̼̪̬͕͐̂͝ͅ@̸̡̧̧̭̙̲̰̟̪͕͗̽̾͘ͅ#̴̡̩̭̫̭̞̭͓̻̹̞̻̋͆̽͆͆̈́͆̓̽̈̚̕͜$̷̧̛̼̤̯͚̹̮̯̈́̏͋̓̈̄̓̃͒̔̉͆̀͜͝ͅ%̸̼̱̤̱̦͍̥̑ͅ^̵̩̠͙͚̌̀̔̑̎͑̋͜͠͝&̷͖͎̲̝̑*̴̨̰̮̉͋̃̎̄̉͛̆͝@̷̢̧̝͈̰͍̹͉̌̾͂͛̓͑̏̾̓̅̉͊̈́̎͝#̷̢̛͇͔̺̙̰͓̅͆͋̋̓̉̑͝͠͝$̷̛̣͖̭̻͖̤̞̞̜́̐͗̃̒̈̈͜͠%̴̢̢̛̰̫̼̳̬̍̃̏̽̚^̵̧͓̦̺͇̯͙̐̈́̀͛̌̃̌̋̈́͋̍̾͘͠&̴̗͑̄*̸̙͓̈́̊̇̄̌̇̏͋̌̇͘(̶̨̢̢̛̣̳̪̞͖̼̪̝̯̬͖́̀͊̾͜)̸͖͉͇͙͕͙̭͔͕͇͇͇͕̒́̊͗̒̓̔̿̽̕͝͠(̶̟̜̠̳͗̇̓͆͒͆̀̚*̸̛̣̬͓͍̮͗̂̊̅̾́̓̆̄̽́̃͌̕&̴͕͈̖̟͉̩̥̱̹͎̹̮̖̺͂̅̒̑̊̎̆̎̾̚^̸̧̭͔͖̦͔͛̈́͒̑̉̎̍̔̈͗́́͜%̷͔̈̌͊͑̈́̌̾͘$̵̛̛̗̘̫͑͒̔̆́̃#̵̡̖̙̯͉͕̠͎͔̺͈̞͕̀̓̂̒̅̓͐͗͆̈́̐̓͋̕͝@̶̢̯̘̰̙̖̘͕͛̉̿́̄#̷̠̀̉̀̏̊͘͘͜$̶̢̨͇̗̝̯̥͙͍͕͈̺͈̩͖̽͗̓͆̏̃̈́̌͘̚%̵̛̘̖͈̥͎̯̫̣̞̙̲̤̑̈́̈́̋̍̊͋͊̎̕^̴̟͍̈̅̔̓͆&̵̨̞̰̤͖̮̭͓͔͖̦̠͊̓̀̀͌ͅ*̶̧̢̛̛̺̰̥̩̐͑̓̂̆̍͆̈́͘͝͝@̴̻̮̪͉̗̭͇̗̪̿̒̍́#̶̘̬̤̫̋̅͋̐̉͒̎͂̕͝$̴̢̜͍̣̰̋͒̆̒̔͘%̵̣͎̀͒͛̇́̊͗̊̆̍͋̀̈͐̀͜^̷͚̘̽̈́̒̂͠&̵̨̨̡̫͉͈̝̫̈͂̊̇̊̆̂̄́̎͂*̴͚̳͎̗̈́́̆̄̎̉̄͊͛͛͑̊͜(̸̳̜̼͔̪̫̭̰͑̍̾͌)̴̨̝̙͔͍̹̫̪̱̱̳̲̏͒̉̿͆̚͝(̵̢̢̨͍̫̱̮̳̤̫͂̓̈̅̓͋̍͐̓͒̍̀͆̆*̸̨̠͎̇̂͋͐̈́̐̎̋̐͆̚͝&̷̛̛̝͓͕͒̏̐̍͑̍͌̂͌̑̄^̷̨̡̛̠͚̼̜̥̱̹̖̪̗̗̏̌́̊̈́̃̉̏͊̃͆̚̚͘͜%̷̢̨͓̞͎̲̦͔͑̀̎ͅ$̸̧̻̹̫͂̒̈́͊̊̑̈́̓͋̆́̅́͝͠#̷̡̢̱̺̜͕̪̫̮̟̜̺̮̊͛́͜ͅ@̷͔̦̻̿̈́͒̃̓̉͗͋͠#̵̛̛̛̰̮̩̹̠̹̳̮̖̬̱̺͕̰̆̀̄͋̀͆̈́͐͊͘͝$̸̛̭̙̠̤͈̹̙͕͓̀̃́̉̌̽͑̿̿%̸͇͉̱̮͍͈̤͚̬͇̩̰̦̀̐̚͜ͅ^̷̡͎̼͚̘̫̭̙͓̠̜͉̗̮̈́̊͆̈́̌̿̑̂̈́̀̊̊̕&̴̛̲͇̱͎̳͚̱̊͛̈́̓͐̐̈́͌̂́̊͝*̶̻̳̝̝̯̻̺̔͗͜@̵̧̱͚̜̝̗͓̳͇͉̺̪͙̎̑̓̅̍̀̆̒͘̚͘ͅ#̶̻͆̔̈́́̄̋͗̍̿͘$̷̡̠͙̥̪͈̩͓̠͔̝̂͂̀̃̇̓͌̈́̅̆̈́͐͜ͅ%̶̲̤͖̩͉͚͉͙̖̻̖̽̍̋̓̉̈́̿̾̓͘̚͝͝^̷̨̧̧̭̜̣̼̥̳̭̜̩̭͉̣̐̈́̈́͛́̕͝͝͝͝&̵̨̢̭̺̠͓̦̺͓̖͕̻͇̠̈́͋̈́̂ͅ*̷̨̛̘̼͚̦͚͚̈́̈́̄͛͐̋̒̆̍͋̕͝͝ͅ(̷̨̱̭͖̹̗̣̻̳̻̮͙̕͜͜ͅ)̴̗̫͚̬́̄̏̔͝(̸̭̖͇̝̱̤̯̦͔̥͇̃̔̉̓̋̈́̀̑̀͠ͅ*̴̢̛͎̠̹͕̯͓̠̿̐̐́͂̀̔͌̉̓̏͠ͅ&̷̨̙̘͎͓̱͕̞̣̗́̌̏̋ͅ^̵̨̪̰͌͛͌̊͑͒̌̏̊͆%̶̧̳͖͙͚̝̠͚͈͉͌̄̇̒̀̒̀̈́͒̄̕͜$̷̡̠̺̥̖̰͉̈́́̈̿̉̊́͋̇ͅ#̴̢̨̭͚͕̘̫͎̞͕͇̾̉͗̐̂͊͐͜@̴̡̠͎̳̮̼͈̮̦̊#̵̝̲̭̻̿͜$̴͔͇̭̻͕̯͇̫̭̲̉́̏͗͆̀̃͑́̐̚̕͝ͅͅ%̸̲̤̖̞̈́̀̈́̍̌̃̚͠͠^̵̦̟̞̥̈́̐̈̏̆͑͊̑͜&̴̨͉̥̠̗̙̬̙͖͔̬̥̈́̀̋̎̓̓͂̇̕̚̚͠͠*̷̭̟̱̑͛͂͂̎@̴͈̗̰̹̫͖̗̳͖͍͚͎́͒̑̏́́͘͠͝#̴̨̦̗̗͙̦̜̹̲̣̤̙̊̅̄͆͐͑͋͘̕$̷̧̡͎͕̥̗̜͍̹͙̈́̏̀̒̇̌̈́̍̅͆͛̔̿͝%̷͔̫̬̗̩̦̥̮̹̎̊^̵̤͍̤͕̈́̒͂̔̉̽͒̎̏̎̊̑̓ͅ&̶̭̦̟̮͇̳̟̌̋̀̒̽̄̆̋́͜*̷̟̰̜͕̭̤͔͎̩͍͕̜͚͍̻̅(̷̡̳͎͉̭͚̬̀̑͋͒̎͊̒̎̽́́́)̸̡̞͇̻̼͉̭͉̼̹̠͓͑͛̊̈́̄͗͜͝͝(̸̪̥̮͉̖̻̟̞̺̭̱̻̜̌̉̌͊̿̚*̶̢̢̣̳̲͔͎̺͕̭̙̱̦͚͊͐̑̏̇&̶̡̦͕̜̗͉̟͖͎̩͎͆̇͆͐̇́̃̿̌͝ͅ^̷̦͎̍̓̂́͛͛̆̎͂̽̈́͝͝͝%̴̢̧̣̝̘̩̻̠̗͍̖̀̒͋̓́̏̊͘͘͝͝$̷̧̡̫͎̖͇͋̇̿̀̋͗̍̌̒͛͗́ͅ#̶̡̥͇͔̝̝̹͑̍̐̎ͅ@̶̞͎̘̼͖́͛̋̈͗̏̀̏̋̽̔̃̚#̷͎̥̖̲̦͎̯͆$̵͖͎͓̖͉̩͑͆̊̑͂͗̓̆̌̈́͆̒̋͠%̸̳̹̫̈͛͝^̸͍̟̠̙͇̗͙̳̥̥̰̥̱̦̩̐&̸̡̡͎͕̩̯̗͙͒̒̐̔̂͜*̶̨̨̟͖̭̗͉̎̃̒@̵̧̛̯̥̦͓̙͍̼̳͇͔̻̜̉͗͑̋̀͑̀͌̚͜#̴̧͚͚̤̫̭͔͙͕̠̪̎͐͛̒̌̓̌͊͑̀̃̉̕$̶͚̗̳̳̼̥̲̼́̊̀͛͝%̷̡̗̠͔͙͓̜̤̺̈́^̸̳̯͇̣̪̺͇̦̬̫̠̤͖̮̄̈́̀̃̍̋̍̾̍͗̕̚&̶̨̧͕̭̯̰̊*̸̨̜̜̤̖̝͚̳̼̋̚(̸̡̧̛͖̤̯̩̟̖͍̖̰͎̬͎̜̀̀͊̏͂̈́̀̈́̈́̚)̵͔͈̙̬͐͌̓̀͗́̈͆̉͘̚̕͜͠(̸̛̘̬̰͕͓͙̬͛̏̏̚͝*̸̨̧̖̟̦͉̯̥͙͓̦͚̦̹̗̿̉̉̈́̈́̔͆̌̂̅́̋̕̚͠&̵̨̧̗͔̤́̈́͠ͅ^̸͔̩͉̮͌̔̆́͒͛%̶̢̨̮̤̰̬̥̤̋̀̃̓̂̊͒́̃͘͝$̷̛͕̭̠́̊̅̈́̿̌͆̊͑͒͝͝͠#̶̧̲̮͂̉̾̇̕͘@̶̭̻̫̮͎̭̻͖͎̾̓̇͆̉͂̔̓͑̽̑͋#̶̳̪͖̘̜͇͚͈̈́̈́̓͒͌͘$̷̧̧̙͉̤͖̠̫̣̼̻̊̆̀͜%̸͎̜̤̯̙̭̻̬̓̍͊̄͆͂̐́͆͝^̷̩̫͉̞̀̈͆̿͑̆͆́̉͌̓͒͘͠&̶̳̘̭̙͚̫͓̗͓͇̦͗̎̏̐̒̃̂́͜͜͝͠ͅͅ*̵̡̡̘̻̮͎̯̤̖͕͕͇̈͑̑̿̓̇̂̕@̶̗͌̔̔͆̄͘͝ͅ#̶̢̗̝̻͙͚̥̪͓̐̒̉$̴̡̨̫͔͍͈͎̱̰͎̘́̈́̓̀͝%̴̡̦̻͖͔̥̦̞̹̳͕͝^̵̛͎̜̦̤̗͉̺̫͆̍͑̐̊͆͐̆̈́͘̚͝&̶̨͈̞̺̻̯̼̯̝̰͎̞̳̺͒͐̂̈́̄̓̃̈́͘*̵͍͉̜̔̍̈́̅͒͋́͆ͅ(̵̫͖̖͍̰̲̗́̌́͗͒͗͐̚͜͜͠͝)̴̧̗̼̥̱̗͋̽̈́̆̔̿͆̔̚͝͝(̷̮̳͎̻͍͍̏̉͗̂̔̓́*̶̡̝͚̼̱̙̱̩̖̈́͊͂̔̈́̀̋̽̒̔̈́͆̄̚&̴̟̈́̾̿̄͊̆͛̾͐̋̔̽̚͘^̴̧͖̗̙̞̟̝̘͚̼̟̘̭͆%̵͚̩̗͓̱͚͙͗͑̾̚$̷̢̞̮͖̤̳̻̼̘̓̓͌͗́̈́͑̏́̎̕̚̚͜͝#̶̛̙̟̟̓̓̿̌̍̊@̷̨̣͉̯̙̱̬̘̜̭̅̇̾͗́̊̏̓͆̚̕ͅ#̴̱͉̝͙͎̭͎͙̣̣̥̱̽̊̅̒͛́ͅ$̷̙̻͙̺̙̎̀̿̈́͊̀̿̎̈͠%̵̢̺̮͍̳͗̔̾̆̇̐̿̐̈́̉́^̸̨̢̠͈̗̠̓͌̀͆̀̕&̸̢̙̠͓̞͚͖̝̹̱̀͆͊̐͜*̵̧̛̰̳͗̂́̀̃̒̈͂̚@̶̯̻̥̜͔̥̰͎̣̪̱̳̙͔̈̈̚͠#̴̱̫͖̟͈̅̇$̸̛͈̯̗̜̌̌̈́̋͌̄͒͌̈́́̈́%̵̛̣̯͚̺̱̈͒͆̈̾̋̀͝^̸̹̜̙̬̤̻̯͛̎͗&̴̢̛͛̃̌̋͐͂̓͂̃͌̀͝͝*̵̖͙̪͕̙̟̦̬͍̋̍͋͋̋̍̍̐̓̓́͐̿͒̄(̸̛͇̟̲̞͓̲̅̔̈́̓͛)̸͍͔͑̋͆̔͌(̵̬͍̈́̏͆̉̆̄͆͌̍͆̈̚̚͘*̸̛͓͚̣̮͙̞̭͚́͊̽͝&̴̡̣͔̬͙̱͇̣͑͋͊̔͂͜^̷̥̫̭̬̲͉̫͂%̴̡̧̹͕̟̖̘̞͓̍̈́̓̉̔͆͌̓̕$̶̨̤͉̺͉̮̯̜̈͛͗͒͆̊̕͝#̸̘͍̖̃̂̽͌͛͠@̷̧̡̨̦͎͚̜͎͉̥̳̥̹̠̋̿̓̐̐̄̉͌̇́͑#̶̥̼̣͔̎̔̋͛̂͊̈́$̴͇͎̥͖̖̩̥̭͍̿̔̉̀̈̑́̓%̴̞̦̜̱̿̀̈́̀͐͋́͑͌͘ͅ^̸̡̡̢̨͈̩͖̳̮̑͑̽̄̋͝͝͠͝&̴̪̬͓̹͔̇̔͛͠*̸̨̡̢̹̮͇͚̓̽@̴̡̢͙̩̳̹̻̝̻͙̳͇͍̑͐͐͐̽̾͑̑͠#̸̨̼̙̰̼̫̳̖̥̘̃̿̓͒̇͆̆̈́̕$̷̧͓͔̼̮̙̩̰̞͓̤̮̈́̈́̓́́̀̌̏͆̐̕͜͝%̸̧̡̤̗̼̘̻̦̜̰̻̈́͌̋̊^̵̼̦̠̱̅̈́̆̀̑̍͑̑̈́̓̒̏̕̕̚&̶͕͎̳̙̲̗̮̣̞̜̝͕̲̐̓͘ͅ*̶̜̫͈̦̐͒̓(̴̨̬͓̩̺͉͖̰͈́̈́̈̎̊̉̑͌̈́͛͂͛̒̕͝)̶̨̛̲̦̻̼͈̜̖͜ͅ(̸̧̩̣̻͙͎̮̩͍͇̣̰̈́̃͜ͅ*̷̛̬̙̞̤̙̹̗̖͍̹̺̠͐̈̆̔̓̓͘̚ͅ&̴̔̎̊̾̒͊̀̔́͌͑̓́͜͝^̶̡̧̢͕̻̘̭̭̩̰́́͛̓̚͜%̴̰͉̯̟̰̗̙͉̺̙͆̉̈́̓̏̓͊̃̓̀̈́͑͘̚$̶̢̨̩̻͔̣̬͚͕͔̖͇̓̌̕#̵̨̩̠̞͖̒@̵̧͑̿͝#̴̨̡̞̟̖̺͚̭̭̗̳͓͚̪̰̽̉$̷̢̛̛͖̯̣̤͎͍̹͓̱̜̰̝̃̉̄̍̆͐͐̓̀̌̏̓̚%̷̩͎̣̮̲̪͙̩̦̠͖͍̌͊͂͌̂̎̈̂̄̐́̊͐͝^̵̡̛͎̱̩͖̲̪̼̱͖̞͚̏̍̀̀͗̆͗̿̓̂̚&̶̨̠͇̭̳̰͈̱̗̣̹̖̂̊͐͊͑̂͂͆̑͊̂̇͜*̸̗̣͚͑̂͆̎́̒͗̄̿̍@̸̩̮̙̹͈̤̖͖̈́͗͊͜#̷͕͚̹͚̤̬̖̰͕͔̙͚͘ͅ$̶̢̪̼͇̉́̉̾͐̇̕͜%̴̧̛̣͍͓̝͔̅̊̋̂̇́́͊͗^̴̳͍͗&̸̨̡̺̥̠̰̦̹̬̝̺̱̟͆͛́̀̒͌̆́͘̕͝*̷̜͚̪̣̗̻͓̬̥̩̠͈̦̖̟̏͑̈́͐̂̂͋̅(̷͔͇̱͉̰̲̟͓̪̟̫͓́͑̉̇́͜)̴̛̼̙͋̍̊͠(̷̢̛̻̟̥̥͈͇͈͙̘̹̞̲͈̍̉͑͋̃͂̿̐̍́̎͘͝*̵̫͕͈̓̌̀́̓̔̿͘͝͠&̶͓̻͇͎̦̟̓͆͠͝^̷̨̛̻̎̚ͅ%̶͇̭̜͔̜͖̪̓$̷̝͓͕̿̃͋͑̓͆͛̍̈́͛̿͋̒#̸̧̧̛̺̙̫̽̈̾͛̚͝͠@̸̨̨̡̳̘͇̥̄́̉#̸̛̩̘́̓̉̿̎̃̓̋̔͌̀͂͝$̴̨̺̈́%̶͓̹̝͙̩̟̱͚̦̗̳̗͎̹̯̀̌̏͐͑̆̀̑̍̇͒͒^̴̝͈̭͖͎̅̃͠͠&̸͇̠̲̹͎̹̜̪̜͙̒̾͊ͅ*̴̺̩̉̉͊̈́̄͂̿͘̕̚͜͝@̵̞̙̼͔̪̰̫̫͕͖̗͖͋#̵̢͚͖̔͑̇̂̑̑̕$̵̗͎̳͓̽͑͑̐̏̓̾̈%̶͎̭̦̞͎̰̯̪͋^̵͖͗̂͂̈́͗̕̚͠&̸̦͐̀̈́̕͠*̸̡̛͍̖̱̱̮̀̉͒͌̌̾̉̂̚̚͘͘͜͠(̸͇̰̳̘̹̝̟̲̻̠̫̇̋̊̈͑͜)̴̗̮̞̟̰͙̲͌̏͋͐(̴̢̭͎̻͎͕̥̾̕͜*̸̢̪̠͎͙̺̖̳̩̗͎̹͂͋͛̀͜͜&̵̧̈́̍͆͘͝^̵̞̹̝̌͋̂̈%̸̜͚͕̐$̶̨͚̰̺̜̼̗͓͔͍̑̋̿#̸̗̠̝̳̬̭̭͍̱̓͋̄̿ͅ@̷̖̘͓͊̈́͗̏̿̒̀͐͊̈́͋̄́͐̚#̴̺͎͇͙͔̒̓̈́̏͘$̵̝͕̺̌%̶̩̠̤̺̯͕̝̻̥̔͋̑͌^̴̨̡̠͚͇̞̱̺̜̯̲̤̉̌̎͂̕͜͝͠&̵͔͉̼̼̲̘̣̋́̊̍̈̕͝*̵̛̝̳̻̦͍͚̮̮̮̟̣̼͇̗̑̀͘͜͝͠@̸̧̨͍̣̯͍͍̪̳̖̭̞̹̬̉̿#̷̙͔̯͖̳͉̜̘̀̆̓̂$̸̡̧͇̙̝̳̜̭̬̳̤̲̫̎͌͂͗͋͘̕̚͝ͅ%̸̨̱̯͖̺͂̈̾̈́́͊͗̓̃̿̀̃̚^̸͓̒͋̋͑̕ͅ&̶̢̡̘͓̳͕̱̞̃̎̆̈́̇̈͒̄̿̇͒̔͜͠*̶̡̛̗̝̦͙̏̀͐͛́̋̈́̎͂̈́̋̇̕͜(̸̩̠͒̋́̿̄͒̀͝͠)̸̨͉̜̱͕̞̳̭͌̀̍͐̇̂̾̀̕͝͠(̵̢͉̱̠͖̬͖̩̘̙̞͕̯̩͒͆̚*̵̪͛̄̃̚͝&̵̢̡̗͇̣̝̙̱͌͌ͅ^̴̨̧͓̖͖̪̱̱͍͇̯̺̜̐͌%̸̭̪͈̲̀̄̂̈́͂̿̎͒̓̓͝$̶̪̗̊̈̀͒͐̈́#̶̛̙͉͉̘͕̱̣̼̜̱̤̯̯̞̍̆͒͊̐̈́͊̽̔́̚̚͝@̴̥̩̦̭͖̼͓̖̹̾̒̾͗̅̈́́̽͒̒͂̾̿͠#̵̛̜̈́̈́̃́̈́͘͝͝$̶̡̭̰͈̯̻̫̖͍̲̐͒̒̑̓ͅ%̶̡̦̩̤̺̜̮͙̖̺̬͖̑͛̾͒̈́̄̓̄̊́̓̀̕͝͝^̶̺̮̺̣̼̞͗̊͊̄̔͐̏͠&̴̮̅͊͋̅̄̈́̊̾͛͗͛͂̚*̷̯̗́")

# Review this for the RL liek what does it do in this case?
def technology_disable_auto(self):
    self._auto_assign_disabled = True
    if hasattr(self, 'management_frame') and self.management_frame:

        messagebox.showinfo("Technology Event", "@̷͙̪͓͔̘̝̰̖̆̀̀͒͐͐̍̂̂̇͘#̶̖͉̘̥̦͔̞̲͙̞́͜$̷̡̼̊̒͝%̵̧̢̧̡̹̫̙͇͖̣̗͑́̔̕^̷̢͎̦͎̝͓̣̺́&̵̦̲̄̐̈́̊̏̿̈́͌͗̀̿̕̚*̴͎̪̯̫͔͉̈͆͋͋̀(̶̢̩͓͖̲̾̿́̓̄͋́̿̄̕͝)̴̡̬͎̱̳̙̠̥̪͔̺̭̭̖̔̽̊(̷̨̡̣̤̰̟̿́̉̈́͆̇͐̈́̇̀̎̅͜ͅ*̴̢̨̰͕̫͖̋͝&̵̢̻̰͇̲͇̘̟̩͍̪͆͌͑̓̈͆͌̌͘ͅ^̸̺̳̭̬̪̞̅̑̂̃͑̾̔̀͐̈̚͠%̶̨̢͖̥͖̭͙͈̪̝͍̈́̈́́̇̌̈́̋͐̏̃̄̓͜͠͝͠$̸̹̩̠̬̼̳͙̬͋́̍̍̐́̒͗̎͘͝#̴̨͚̜̭̥̥̙̮́̏̅̉̈́͜@̵̮̤̭̹̺͙̗̬̬͓̗͈̭͕̥̈́͐̓͑̓͌̈̒̔́͘#̶͔̼̫̼̞̠̫͓̎́̑͘$̶̳̈́̅̿͆̃͗̔́͑́̉%̷̣̮̩̩͈̮͍̱̟̞͐́̎͂̑̏̈́̂͗̕͘͝^̴͕̟̟͇̱͇̓̏̋̐&̸̧͙̰͚̭͎̱̹̘̥̣͎̲͉̎͐̓̈́̿̾͌̕͜͠*̴̥̦̜͚̹͈͇͖̞̖̖̠͚͕̌͐̀̿͌͐̄͜@̵̢̨̛̮̖͕̠͔̹̫͖̲̊̈́̄̓̍́̿̓͌̌̇̾͘͝#̴̧͖̲̪͗̋͗$̴̳̱̩͂̋̄͒̏͝%̴͚̱̝̳̞̻̦̯̅͌̍̚͜ͅ^̸̘͍͍̎́̓͂̾̀̕̚͜&̷̢̢̱͎̻̼͊̆́͊͌̐͛͑̃̕*̴̙͕̣̥͇̠̙̫̞̺̽͠(̷̧̩̺̼̻̪̮͖̻̺̭̞́͛͂͝ͅ)̵͖̭̬̳̹̗̑̆͐̌͐̏̉͂̈͘͝͝(̵̡̧͈̣͕̱͕̘̖̫̻͔̝̩̈͜*̶̧̢̥̺̲̼̪̱̫̹͍̪͛̉́̊̎̉͌̐̚̚̚͜͝&̶̧̳͈̼̍̇̂͛͐̍̈́͐̑͛̑̈̕^̴͙͚̗͉̻̙͌͜͝%̷̧͓̬̲͙͚̘͓̩̊$̶̨̥̰̹͕͚̩̻̯̤̳̱͈̹̦̈́͊̈́̔#̵̡̥̥̺͍͚̳̥̥͓̱͈̤͑̽́͋̅͑@̵̨̰̹̫̠͑͋͋̋̀̇̕͠#̸̛̥͕̫̣͖͓͎͎͋͆̏͊̇̈̒͋͐̈͒͜$̸̹͉̠͔̮̉́̚%̶̛̹̳̘͖̜̠̙̒̈́͂̏̎̊̌͜͝͝^̵̡͎̩̻̱͈͇̙̖̦̼͗̊͜&̶͚̮̅̀͂́̒́̑̀͂̈́̌̍̚͘͝*̶̨̛̛̣̦̫͉͎̰͔̟͊́̑͒͆@̷̛̱̦̥͍͙̯̱̩͕̗͓̙̩͌̈́̋͌̃́͒̔͋̇̽̒͝͝#̶̲̪̖̬̬͓̱̗̩̳̖̰̘̝͛͐̍͐̚̚͝ͅ$̴̨̛͖̙̿͌͛̀̿̎̔͛͝%̴̧̧̤̣̪͈̣̭̲̪̲̠̤̭̎̐̈́͆̊̓̅̌́̋̊́^̵̲͈̳̰̻̯̭͔̬͈̭͕̗͙̂̍͗̿̈́́́̆͠͝ͅ&̸̯̰͎͙͕̟͓̯͇͕̖̪͔̼̆͜*̸̮͍̗̱̙̬̔̇́́͝(̷̞͍̥̤͐͗̈́̔́̄͠)̴̡̳͔̲̹̞̞̫͆̾̑̈̾̈́̓̀͆̓̎̄̓̐͘(̸͖̱̳͍̮̘͓̫͉͖̪̲̬̟̂̃̋͌̈̈́̚*̶̢̨̰̬͈͖͇̯̯̥̬̖̠̐̅́̇̕͜&̵̢̡̛̺̮̮̜̼͎̮̦̻̫̏̉̀̈̌͛̈́̂͐͊͌͠^̸̠̟̣͖̎̒̀̾̐̄̃̀͂͊̒̏͜͝͝%̶̡̛̛̦͎̜͖̍̔̔̒͗̍́̓̅́̏$̵̦̤̦̯̣̟̀̄ͅ#̶̝͚́̀͌̉͝@̸̢̨̛̰̱̩̯̭̬̼̗̘̞̜̤̬̓̈̍̿͒̓͠#̶̩̖̼͎̱͓͕̪̠̙͇̻̓̔̌͘͜$̵̢̨̺̖͙̰̝̯͉̞̜̟̱͍̻̈̉̀͊̿͌͒̂͆͘̚%̶̡̧͍̝͇̥̪̟̜̗͔̮̾̿̈^̷̬̳̱̳͉̟̱̠̞̏̇̔̑̀̒̐͋̔́̍̈́̈́͠ͅ&̴̨̫̬͇̙̜̻͙̑̈́̂̌͜͜͝*̵̧̛͔̫̀̔͗͐͆͠@̴̛̯̗̈́͋͒͒̀͑͒̓͋̚͘͝#̷̮͇̄͝ͅ$̵̱̫̞̣̬̜͇̰̲͓̦̗͆̇̽̽̎̿̈́%̵̧̦̝̹̠̼͕̺̮̻̙͈̘͈̀̒̅̈̔̒͛̓̂̈́̿̿͝͝^̴̟͉̺͔̻̭̹̹̹̑͒͊̒͗̓̕͠͝&̵̝̳̱͍̥͎̦̼̦̟̞̬̘͉̈́̈́̈́̆͐̏͛̄͐̐̄͂*̴̡̤̭̗̝̦̺̠͚̞͕̞̪̲̎̈́̓͐̔͂͒̀̍͑̚̕͝ͅ(̷̲̜͉̜̮̣̰̠͎̟̇̓̋̃́́͋̀͐̀͘͠)̷̢̙̺̟̗͍̘́̑(̸̨̛̭͉̹̲̝͔̤̇́͆͌͆͗̀̓̌̀̉̄̚͝*̶̢͙̝̫̤͕̳̼̥̫̰̇̇̈͐̆̓͊&̵̞͚̾̈́̍̊͠͝^̸̦͉̩̤̲̈́͜%̷̧̺̩͕͖͕̣̫̖̙̇͌$̸̢̱̪͓̩̭͇̻̠͔̐̋͌͜ͅ#̴͙̘̹̰͉͔̩͍̫̦͇̫͇̹̣̃̿́͌̓̒̈́̀̃@̸̡̟̹̬̳̳̫̳̻͍͇͆#̸̠̰̏̊͐͘͝$̵̟̟͙͋̔̀̈̆̓͛̑̈͘%̵̛͔̤̬̹̪̫̠̯͕̇̅͆́̎̋͗͊̈́̏̂͊̚͜͝^̵̠͍̬̲͈̹̥̖͔͝&̷̼͉̬̭̗̗͎̺̦͍̻̘͎̾͂̉̎̋̿͜*̶̟͓̬̱͓̟̘̮̠͊̀̋̀̈́̈́̈́͑̉̌̍͐͆̾̚@̵̲̭̜͈̫̫̹͚̬̋̆̀#̵̨̝̖̳̽̒͆̓̇̊̒͑̓̈́̈́̀́̕͘ͅ$̵̧͇̙̝̦̬̻̮͎͔̗͕͑̑͛͋͌̊͠͝%̸̬̩͈̞͂̅̔͛̆̓̋̓͌̕^̵̡̘̠͍̪̜͉͍͖͍̗͒&̴̞̹̙͎͓̫̳̱̮̥̖̟̜̻̑̋*̷̥̻̎͂̔̂̈͑̇̓̑̐͒̋̀͝(̸̛̘̜͍͓̇̀͊͗̆̌͆̒͛͂̀̈́͊̚)̸̡̫̱̫̰̱͙͇̠̣͓̠̯̺̹͆͗̒(̵̧̛̠̜̙̜͌̒̀̽̌͗͗͝*̶͚̥̭͓̳̙͍̳͇̯͆̀͑͆̋̕̕͝&̷̛̖̱̬̫̺̹̪̬̮̭͕͎̌̐̌̂̿̽̿́̆̎̃̅̈́ͅͅ^̴͇̝̳̠͑͑́̉̊̊̍%̶̡͆̇$̷̮̯̫͔̞̠͉̮̗̹͔̪̩͎͊̑͘͝͝#̴̢̭͓̠̲̫̼̪̬͕͐̂͝ͅ@̸̡̧̧̭̙̲̰̟̪͕͗̽̾͘ͅ#̴̡̩̭̫̭̞̭͓̻̹̞̻̋͆̽͆͆̈́͆̓̽̈̚̕͜$̷̧̛̼̤̯͚̹̮̯̈́̏͋̓̈̄̓̃͒̔̉͆̀͜͝ͅ%̸̼̱̤̱̦͍̥̑ͅ^̵̩̠͙͚̌̀̔̑̎͑̋͜͠͝&̷͖͎̲̝̑*̴̨̰̮̉͋̃̎̄̉͛̆͝@̷̢̧̝͈̰͍̹͉̌̾͂͛̓͑̏̾̓̅̉͊̈́̎͝#̷̢̛͇͔̺̙̰͓̅͆͋̋̓̉̑͝͠͝$̷̛̣͖̭̻͖̤̞̞̜́̐͗̃̒̈̈͜͠%̴̢̢̛̰̫̼̳̬̍̃̏̽̚^̵̧͓̦̺͇̯͙̐̈́̀͛̌̃̌̋̈́͋̍̾͘͠&̴̗͑̄*̸̙͓̈́̊̇̄̌̇̏͋̌̇͘(̶̨̢̢̛̣̳̪̞͖̼̪̝̯̬͖́̀͊̾͜)̸͖͉͇͙͕͙̭͔͕͇͇͇͕̒́̊͗̒̓̔̿̽̕͝͠(̶̟̜̠̳͗̇̓͆͒͆̀̚*̸̛̣̬͓͍̮͗̂̊̅̾́̓̆̄̽́̃͌̕&̴͕͈̖̟͉̩̥̱̹͎̹̮̖̺͂̅̒̑̊̎̆̎̾̚^̸̧̭͔͖̦͔͛̈́͒̑̉̎̍̔̈͗́́͜%̷͔̈̌͊͑̈́̌̾͘$̵̛̛̗̘̫͑͒̔̆́̃#̵̡̖̙̯͉͕̠͎͔̺͈̞͕̀̓̂̒̅̓͐͗͆̈́̐̓͋̕͝@̶̢̯̘̰̙̖̘͕͛̉̿́̄#̷̠̀̉̀̏̊͘͘͜$̶̢̨͇̗̝̯̥͙͍͕͈̺͈̩͖̽͗̓͆̏̃̈́̌͘̚%̵̛̘̖͈̥͎̯̫̣̞̙̲̤̑̈́̈́̋̍̊͋͊̎̕^̴̟͍̈̅̔̓͆&̵̨̞̰̤͖̮̭͓͔͖̦̠͊̓̀̀͌ͅ*̶̧̢̛̛̺̰̥̩̐͑̓̂̆̍͆̈́͘͝͝@̴̻̮̪͉̗̭͇̗̪̿̒̍́#̶̘̬̤̫̋̅͋̐̉͒̎͂̕͝$̴̢̜͍̣̰̋͒̆̒̔͘%̵̣͎̀͒͛̇́̊͗̊̆̍͋̀̈͐̀͜^̷͚̘̽̈́̒̂͠&̵̨̨̡̫͉͈̝̫̈͂̊̇̊̆̂̄́̎͂*̴͚̳͎̗̈́́̆̄̎̉̄͊͛͛͑̊͜(̸̳̜̼͔̪̫̭̰͑̍̾͌)̴̨̝̙͔͍̹̫̪̱̱̳̲̏͒̉̿͆̚͝(̵̢̢̨͍̫̱̮̳̤̫͂̓̈̅̓͋̍͐̓͒̍̀͆̆*̸̨̠͎̇̂͋͐̈́̐̎̋̐͆̚͝&̷̛̛̝͓͕͒̏̐̍͑̍͌̂͌̑̄^̷̨̡̛̠͚̼̜̥̱̹̖̪̗̗̏̌́̊̈́̃̉̏͊̃͆̚̚͘͜%̷̢̨͓̞͎̲̦͔͑̀̎ͅ$̸̧̻̹̫͂̒̈́͊̊̑̈́̓͋̆́̅́͝͠#̷̡̢̱̺̜͕̪̫̮̟̜̺̮̊͛́͜ͅ@̷͔̦̻̿̈́͒̃̓̉͗͋͠#̵̛̛̛̰̮̩̹̠̹̳̮̖̬̱̺͕̰̆̀̄͋̀͆̈́͐͊͘͝$̸̛̭̙̠̤͈̹̙͕͓̀̃́̉̌̽͑̿̿%̸͇͉̱̮͍͈̤͚̬͇̩̰̦̀̐̚͜ͅ^̷̡͎̼͚̘̫̭̙͓̠̜͉̗̮̈́̊͆̈́̌̿̑̂̈́̀̊̊̕&̴̛̲͇̱͎̳͚̱̊͛̈́̓͐̐̈́͌̂́̊͝*̶̻̳̝̝̯̻̺̔͗͜@̵̧̱͚̜̝̗͓̳͇͉̺̪͙̎̑̓̅̍̀̆̒͘̚͘ͅ#̶̻͆̔̈́́̄̋͗̍̿͘$̷̡̠͙̥̪͈̩͓̠͔̝̂͂̀̃̇̓͌̈́̅̆̈́͐͜ͅ%̶̲̤͖̩͉͚͉͙̖̻̖̽̍̋̓̉̈́̿̾̓͘̚͝͝^̷̨̧̧̭̜̣̼̥̳̭̜̩̭͉̣̐̈́̈́͛́̕͝͝͝͝&̵̨̢̭̺̠͓̦̺͓̖͕̻͇̠̈́͋̈́̂ͅ*̷̨̛̘̼͚̦͚͚̈́̈́̄͛͐̋̒̆̍͋̕͝͝ͅ(̷̨̱̭͖̹̗̣̻̳̻̮͙̕͜͜ͅ)̴̗̫͚̬́̄̏̔͝(̸̭̖͇̝̱̤̯̦͔̥͇̃̔̉̓̋̈́̀̑̀͠ͅ*̴̢̛͎̠̹͕̯͓̠̿̐̐́͂̀̔͌̉̓̏͠ͅ&̷̨̙̘͎͓̱͕̞̣̗́̌̏̋ͅ^̵̨̪̰͌͛͌̊͑͒̌̏̊͆%̶̧̳͖͙͚̝̠͚͈͉͌̄̇̒̀̒̀̈́͒̄̕͜$̷̡̠̺̥̖̰͉̈́́̈̿̉̊́͋̇ͅ#̴̢̨̭͚͕̘̫͎̞͕͇̾̉͗̐̂͊͐͜@̴̡̠͎̳̮̼͈̮̦̊#̵̝̲̭̻̿͜$̴͔͇̭̻͕̯͇̫̭̲̉́̏͗͆̀̃͑́̐̚̕͝ͅͅ%̸̲̤̖̞̈́̀̈́̍̌̃̚͠͠^̵̦̟̞̥̈́̐̈̏̆͑͊̑͜&̴̨͉̥̠̗̙̬̙͖͔̬̥̈́̀̋̎̓̓͂̇̕̚̚͠͠*̷̭̟̱̑͛͂͂̎@̴͈̗̰̹̫͖̗̳͖͍͚͎́͒̑̏́́͘͠͝#̴̨̦̗̗͙̦̜̹̲̣̤̙̊̅̄͆͐͑͋͘̕$̷̧̡͎͕̥̗̜͍̹͙̈́̏̀̒̇̌̈́̍̅͆͛̔̿͝%̷͔̫̬̗̩̦̥̮̹̎̊^̵̤͍̤͕̈́̒͂̔̉̽͒̎̏̎̊̑̓ͅ&̶̭̦̟̮͇̳̟̌̋̀̒̽̄̆̋́͜*̷̟̰̜͕̭̤͔͎̩͍͕̜͚͍̻̅(̷̡̳͎͉̭͚̬̀̑͋͒̎͊̒̎̽́́́)̸̡̞͇̻̼͉̭͉̼̹̠͓͑͛̊̈́̄͗͜͝͝(̸̪̥̮͉̖̻̟̞̺̭̱̻̜̌̉̌͊̿̚*̶̢̢̣̳̲͔͎̺͕̭̙̱̦͚͊͐̑̏̇&̶̡̦͕̜̗͉̟͖͎̩͎͆̇͆͐̇́̃̿̌͝ͅ^̷̦͎̍̓̂́͛͛̆̎͂̽̈́͝͝͝%̴̢̧̣̝̘̩̻̠̗͍̖̀̒͋̓́̏̊͘͘͝͝$̷̧̡̫͎̖͇͋̇̿̀̋͗̍̌̒͛͗́ͅ#̶̡̥͇͔̝̝̹͑̍̐̎ͅ@̶̞͎̘̼͖́͛̋̈͗̏̀̏̋̽̔̃̚#̷͎̥̖̲̦͎̯͆$̵͖͎͓̖͉̩͑͆̊̑͂͗̓̆̌̈́͆̒̋͠%̸̳̹̫̈͛͝^̸͍̟̠̙͇̗͙̳̥̥̰̥̱̦̩̐&̸̡̡͎͕̩̯̗͙͒̒̐̔̂͜*̶̨̨̟͖̭̗͉̎̃̒@̵̧̛̯̥̦͓̙͍̼̳͇͔̻̜̉͗͑̋̀͑̀͌̚͜#̴̧͚͚̤̫̭͔͙͕̠̪̎͐͛̒̌̓̌͊͑̀̃̉̕$̶͚̗̳̳̼̥̲̼́̊̀͛͝%̷̡̗̠͔͙͓̜̤̺̈́^̸̳̯͇̣̪̺͇̦̬̫̠̤͖̮̄̈́̀̃̍̋̍̾̍͗̕̚&̶̨̧͕̭̯̰̊*̸̨̜̜̤̖̝͚̳̼̋̚(̸̡̧̛͖̤̯̩̟̖͍̖̰͎̬͎̜̀̀͊̏͂̈́̀̈́̈́̚)̵͔͈̙̬͐͌̓̀͗́̈͆̉͘̚̕͜͠(̸̛̘̬̰͕͓͙̬͛̏̏̚͝*̸̨̧̖̟̦͉̯̥͙͓̦͚̦̹̗̿̉̉̈́̈́̔͆̌̂̅́̋̕̚͠&̵̨̧̗͔̤́̈́͠ͅ^̸͔̩͉̮͌̔̆́͒͛%̶̢̨̮̤̰̬̥̤̋̀̃̓̂̊͒́̃͘͝$̷̛͕̭̠́̊̅̈́̿̌͆̊͑͒͝͝͠#̶̧̲̮͂̉̾̇̕͘@̶̭̻̫̮͎̭̻͖͎̾̓̇͆̉͂̔̓͑̽̑͋#̶̳̪͖̘̜͇͚͈̈́̈́̓͒͌͘$̷̧̧̙͉̤͖̠̫̣̼̻̊̆̀͜%̸͎̜̤̯̙̭̻̬̓̍͊̄͆͂̐́͆͝^̷̩̫͉̞̀̈͆̿͑̆͆́̉͌̓͒͘͠&̶̳̘̭̙͚̫͓̗͓͇̦͗̎̏̐̒̃̂́͜͜͝͠ͅͅ*̵̡̡̘̻̮͎̯̤̖͕͕͇̈͑̑̿̓̇̂̕@̶̗͌̔̔͆̄͘͝ͅ#̶̢̗̝̻͙͚̥̪͓̐̒̉$̴̡̨̫͔͍͈͎̱̰͎̘́̈́̓̀͝%̴̡̦̻͖͔̥̦̞̹̳͕͝^̵̛͎̜̦̤̗͉̺̫͆̍͑̐̊͆͐̆̈́͘̚͝&̶̨͈̞̺̻̯̼̯̝̰͎̞̳̺͒͐̂̈́̄̓̃̈́͘*̵͍͉̜̔̍̈́̅͒͋́͆ͅ(̵̫͖̖͍̰̲̗́̌́͗͒͗͐̚͜͜͠͝)̴̧̗̼̥̱̗͋̽̈́̆̔̿͆̔̚͝͝(̷̮̳͎̻͍͍̏̉͗̂̔̓́*̶̡̝͚̼̱̙̱̩̖̈́͊͂̔̈́̀̋̽̒̔̈́͆̄̚&̴̟̈́̾̿̄͊̆͛̾͐̋̔̽̚͘^̴̧͖̗̙̞̟̝̘͚̼̟̘̭͆%̵͚̩̗͓̱͚͙͗͑̾̚$̷̢̞̮͖̤̳̻̼̘̓̓͌͗́̈́͑̏́̎̕̚̚͜͝#̶̛̙̟̟̓̓̿̌̍̊@̷̨̣͉̯̙̱̬̘̜̭̅̇̾͗́̊̏̓͆̚̕ͅ#̴̱͉̝͙͎̭͎͙̣̣̥̱̽̊̅̒͛́ͅ$̷̙̻͙̺̙̎̀̿̈́͊̀̿̎̈͠%̵̢̺̮͍̳͗̔̾̆̇̐̿̐̈́̉́^̸̨̢̠͈̗̠̓͌̀͆̀̕&̸̢̙̠͓̞͚͖̝̹̱̀͆͊̐͜*̵̧̛̰̳͗̂́̀̃̒̈͂̚@̶̯̻̥̜͔̥̰͎̣̪̱̳̙͔̈̈̚͠#̴̱̫͖̟͈̅̇$̸̛͈̯̗̜̌̌̈́̋͌̄͒͌̈́́̈́%̵̛̣̯͚̺̱̈͒͆̈̾̋̀͝^̸̹̜̙̬̤̻̯͛̎͗&̴̢̛͛̃̌̋͐͂̓͂̃͌̀͝͝*̵̖͙̪͕̙̟̦̬͍̋̍͋͋̋̍̍̐̓̓́͐̿͒̄(̸̛͇̟̲̞͓̲̅̔̈́̓͛)̸͍͔͑̋͆̔͌(̵̬͍̈́̏͆̉̆̄͆͌̍͆̈̚̚͘*̸̛͓͚̣̮͙̞̭͚́͊̽͝&̴̡̣͔̬͙̱͇̣͑͋͊̔͂͜^̷̥̫̭̬̲͉̫͂%̴̡̧̹͕̟̖̘̞͓̍̈́̓̉̔͆͌̓̕$̶̨̤͉̺͉̮̯̜̈͛͗͒͆̊̕͝#̸̘͍̖̃̂̽͌͛͠@̷̧̡̨̦͎͚̜͎͉̥̳̥̹̠̋̿̓̐̐̄̉͌̇́͑#̶̥̼̣͔̎̔̋͛̂͊̈́$̴͇͎̥͖̖̩̥̭͍̿̔̉̀̈̑́̓%̴̞̦̜̱̿̀̈́̀͐͋́͑͌͘ͅ^̸̡̡̢̨͈̩͖̳̮̑͑̽̄̋͝͝͠͝&̴̪̬͓̹͔̇̔͛͠*̸̨̡̢̹̮͇͚̓̽@̴̡̢͙̩̳̹̻̝̻͙̳͇͍̑͐͐͐̽̾͑̑͠#̸̨̼̙̰̼̫̳̖̥̘̃̿̓͒̇͆̆̈́̕$̷̧͓͔̼̮̙̩̰̞͓̤̮̈́̈́̓́́̀̌̏͆̐̕͜͝%̸̧̡̤̗̼̘̻̦̜̰̻̈́͌̋̊^̵̼̦̠̱̅̈́̆̀̑̍͑̑̈́̓̒̏̕̕̚&̶͕͎̳̙̲̗̮̣̞̜̝͕̲̐̓͘ͅ*̶̜̫͈̦̐͒̓(̴̨̬͓̩̺͉͖̰͈́̈́̈̎̊̉̑͌̈́͛͂͛̒̕͝)̶̨̛̲̦̻̼͈̜̖͜ͅ(̸̧̩̣̻͙͎̮̩͍͇̣̰̈́̃͜ͅ*̷̛̬̙̞̤̙̹̗̖͍̹̺̠͐̈̆̔̓̓͘̚ͅ&̴̔̎̊̾̒͊̀̔́͌͑̓́͜͝^̶̡̧̢͕̻̘̭̭̩̰́́͛̓̚͜%̴̰͉̯̟̰̗̙͉̺̙͆̉̈́̓̏̓͊̃̓̀̈́͑͘̚$̶̢̨̩̻͔̣̬͚͕͔̖͇̓̌̕#̵̨̩̠̞͖̒@̵̧͑̿͝#̴̨̡̞̟̖̺͚̭̭̗̳͓͚̪̰̽̉$̷̢̛̛͖̯̣̤͎͍̹͓̱̜̰̝̃̉̄̍̆͐͐̓̀̌̏̓̚%̷̩͎̣̮̲̪͙̩̦̠͖͍̌͊͂͌̂̎̈̂̄̐́̊͐͝^̵̡̛͎̱̩͖̲̪̼̱͖̞͚̏̍̀̀͗̆͗̿̓̂̚&̶̨̠͇̭̳̰͈̱̗̣̹̖̂̊͐͊͑̂͂͆̑͊̂̇͜*̸̗̣͚͑̂͆̎́̒͗̄̿̍@̸̩̮̙̹͈̤̖͖̈́͗͊͜#̷͕͚̹͚̤̬̖̰͕͔̙͚͘ͅ$̶̢̪̼͇̉́̉̾͐̇̕͜%̴̧̛̣͍͓̝͔̅̊̋̂̇́́͊͗^̴̳͍͗&̸̨̡̺̥̠̰̦̹̬̝̺̱̟͆͛́̀̒͌̆́͘̕͝*̷̜͚̪̣̗̻͓̬̥̩̠͈̦̖̟̏͑̈́͐̂̂͋̅(̷͔͇̱͉̰̲̟͓̪̟̫͓́͑̉̇́͜)̴̛̼̙͋̍̊͠(̷̢̛̻̟̥̥͈͇͈͙̘̹̞̲͈̍̉͑͋̃͂̿̐̍́̎͘͝*̵̫͕͈̓̌̀́̓̔̿͘͝͠&̶͓̻͇͎̦̟̓͆͠͝^̷̨̛̻̎̚ͅ%̶͇̭̜͔̜͖̪̓$̷̝͓͕̿̃͋͑̓͆͛̍̈́͛̿͋̒#̸̧̧̛̺̙̫̽̈̾͛̚͝͠@̸̨̨̡̳̘͇̥̄́̉#̸̛̩̘́̓̉̿̎̃̓̋̔͌̀͂͝$̴̨̺̈́%̶͓̹̝͙̩̟̱͚̦̗̳̗͎̹̯̀̌̏͐͑̆̀̑̍̇͒͒^̴̝͈̭͖͎̅̃͠͠&̸͇̠̲̹͎̹̜̪̜͙̒̾͊ͅ*̴̺̩̉̉͊̈́̄͂̿͘̕̚͜͝@̵̞̙̼͔̪̰̫̫͕͖̗͖͋#̵̢͚͖̔͑̇̂̑̑̕$̵̗͎̳͓̽͑͑̐̏̓̾̈%̶͎̭̦̞͎̰̯̪͋^̵͖͗̂͂̈́͗̕̚͠&̸̦͐̀̈́̕͠*̸̡̛͍̖̱̱̮̀̉͒͌̌̾̉̂̚̚͘͘͜͠(̸͇̰̳̘̹̝̟̲̻̠̫̇̋̊̈͑͜)̴̗̮̞̟̰͙̲͌̏͋͐(̴̢̭͎̻͎͕̥̾̕͜*̸̢̪̠͎͙̺̖̳̩̗͎̹͂͋͛̀͜͜&̵̧̈́̍͆͘͝^̵̞̹̝̌͋̂̈%̸̜͚͕̐$̶̨͚̰̺̜̼̗͓͔͍̑̋̿#̸̗̠̝̳̬̭̭͍̱̓͋̄̿ͅ@̷̖̘͓͊̈́͗̏̿̒̀͐͊̈́͋̄́͐̚#̴̺͎͇͙͔̒̓̈́̏͘$̵̝͕̺̌%̶̩̠̤̺̯͕̝̻̥̔͋̑͌^̴̨̡̠͚͇̞̱̺̜̯̲̤̉̌̎͂̕͜͝͠&̵͔͉̼̼̲̘̣̋́̊̍̈̕͝*̵̛̝̳̻̦͍͚̮̮̮̟̣̼͇̗̑̀͘͜͝͠@̸̧̨͍̣̯͍͍̪̳̖̭̞̹̬̉̿#̷̙͔̯͖̳͉̜̘̀̆̓̂$̸̡̧͇̙̝̳̜̭̬̳̤̲̫̎͌͂͗͋͘̕̚͝ͅ%̸̨̱̯͖̺͂̈̾̈́́͊͗̓̃̿̀̃̚^̸͓̒͋̋͑̕ͅ&̶̢̡̘͓̳͕̱̞̃̎̆̈́̇̈͒̄̿̇͒̔͜͠*̶̡̛̗̝̦͙̏̀͐͛́̋̈́̎͂̈́̋̇̕͜(̸̩̠͒̋́̿̄͒̀͝͠)̸̨͉̜̱͕̞̳̭͌̀̍͐̇̂̾̀̕͝͠(̵̢͉̱̠͖̬͖̩̘̙̞͕̯̩͒͆̚*̵̪͛̄̃̚͝&̵̢̡̗͇̣̝̙̱͌͌ͅ^̴̨̧͓̖͖̪̱̱͍͇̯̺̜̐͌%̸̭̪͈̲̀̄̂̈́͂̿̎͒̓̓͝$̶̪̗̊̈̀͒͐̈́#̶̛̙͉͉̘͕̱̣̼̜̱̤̯̯̞̍̆͒͊̐̈́͊̽̔́̚̚͝@̴̥̩̦̭͖̼͓̖̹̾̒̾͗̅̈́́̽͒̒͂̾̿͠#̵̛̜̈́̈́̃́̈́͘͝͝$̶̡̭̰͈̯̻̫̖͍̲̐͒̒̑̓ͅ%̶̡̦̩̤̺̜̮͙̖̺̬͖̑͛̾͒̈́̄̓̄̊́̓̀̕͝͝^̶̺̮̺̣̼̞͗̊͊̄̔͐̏͠&̴̮̅͊͋̅̄̈́̊̾͛͗͛͂̚*̷̯̗́.")

def technology_reduce_stat(self):
    self.accumulated_stats["Technology"] = max(0, self.accumulated_stats["Technology"] - 5)
    if hasattr(self, 'management_frame') and self.management_frame:

        messagebox.showinfo("Technology Event", "@̷͙̪͓͔̘̝̰̖̆̀̀͒͐͐̍̂̂̇͘#̶̖͉̘̥̦͔̞̲͙̞́͜$̷̡̼̊̒͝%̵̧̢̧̡̹̫̙͇͖̣̗͑́̔̕^̷̢͎̦͎̝͓̣̺́&̵̦̲̄̐̈́̊̏̿̈́͌͗̀̿̕̚*̴͎̪̯̫͔͉̈͆͋͋̀(̶̢̩͓͖̲̾̿́̓̄͋́̿̄̕͝)̴̡̬͎̱̳̙̠̥̪͔̺̭̭̖̔̽̊(̷̨̡̣̤̰̟̿́̉̈́͆̇͐̈́̇̀̎̅͜ͅ*̴̢̨̰͕̫͖̋͝&̵̢̻̰͇̲͇̘̟̩͍̪͆͌͑̓̈͆͌̌͘ͅ^̸̺̳̭̬̪̞̅̑̂̃͑̾̔̀͐̈̚͠%̶̨̢͖̥͖̭͙͈̪̝͍̈́̈́́̇̌̈́̋͐̏̃̄̓͜͠͝͠$̸̹̩̠̬̼̳͙̬͋́̍̍̐́̒͗̎͘͝#̴̨͚̜̭̥̥̙̮́̏̅̉̈́͜@̵̮̤̭̹̺͙̗̬̬͓̗͈̭͕̥̈́͐̓͑̓͌̈̒̔́͘#̶͔̼̫̼̞̠̫͓̎́̑͘$̶̳̈́̅̿͆̃͗̔́͑́̉%̷̣̮̩̩͈̮͍̱̟̞͐́̎͂̑̏̈́̂͗̕͘͝^̴͕̟̟͇̱͇̓̏̋̐&̸̧͙̰͚̭͎̱̹̘̥̣͎̲͉̎͐̓̈́̿̾͌̕͜͠*̴̥̦̜͚̹͈͇͖̞̖̖̠͚͕̌͐̀̿͌͐̄͜@̵̢̨̛̮̖͕̠͔̹̫͖̲̊̈́̄̓̍́̿̓͌̌̇̾͘͝#̴̧͖̲̪͗̋͗$̴̳̱̩͂̋̄͒̏͝%̴͚̱̝̳̞̻̦̯̅͌̍̚͜ͅ^̸̘͍͍̎́̓͂̾̀̕̚͜&̷̢̢̱͎̻̼͊̆́͊͌̐͛͑̃̕*̴̙͕̣̥͇̠̙̫̞̺̽͠(̷̧̩̺̼̻̪̮͖̻̺̭̞́͛͂͝ͅ)̵͖̭̬̳̹̗̑̆͐̌͐̏̉͂̈͘͝͝(̵̡̧͈̣͕̱͕̘̖̫̻͔̝̩̈͜*̶̧̢̥̺̲̼̪̱̫̹͍̪͛̉́̊̎̉͌̐̚̚̚͜͝&̶̧̳͈̼̍̇̂͛͐̍̈́͐̑͛̑̈̕^̴͙͚̗͉̻̙͌͜͝%̷̧͓̬̲͙͚̘͓̩̊$̶̨̥̰̹͕͚̩̻̯̤̳̱͈̹̦̈́͊̈́̔#̵̡̥̥̺͍͚̳̥̥͓̱͈̤͑̽́͋̅͑@̵̨̰̹̫̠͑͋͋̋̀̇̕͠#̸̛̥͕̫̣͖͓͎͎͋͆̏͊̇̈̒͋͐̈͒͜$̸̹͉̠͔̮̉́̚%̶̛̹̳̘͖̜̠̙̒̈́͂̏̎̊̌͜͝͝^̵̡͎̩̻̱͈͇̙̖̦̼͗̊͜&̶͚̮̅̀͂́̒́̑̀͂̈́̌̍̚͘͝*̶̨̛̛̣̦̫͉͎̰͔̟͊́̑͒͆@̷̛̱̦̥͍͙̯̱̩͕̗͓̙̩͌̈́̋͌̃́͒̔͋̇̽̒͝͝#̶̲̪̖̬̬͓̱̗̩̳̖̰̘̝͛͐̍͐̚̚͝ͅ$̴̨̛͖̙̿͌͛̀̿̎̔͛͝%̴̧̧̤̣̪͈̣̭̲̪̲̠̤̭̎̐̈́͆̊̓̅̌́̋̊́^̵̲͈̳̰̻̯̭͔̬͈̭͕̗͙̂̍͗̿̈́́́̆͠͝ͅ&̸̯̰͎͙͕̟͓̯͇͕̖̪͔̼̆͜*̸̮͍̗̱̙̬̔̇́́͝(̷̞͍̥̤͐͗̈́̔́̄͠)̴̡̳͔̲̹̞̞̫͆̾̑̈̾̈́̓̀͆̓̎̄̓̐͘(̸͖̱̳͍̮̘͓̫͉͖̪̲̬̟̂̃̋͌̈̈́̚*̶̢̨̰̬͈͖͇̯̯̥̬̖̠̐̅́̇̕͜&̵̢̡̛̺̮̮̜̼͎̮̦̻̫̏̉̀̈̌͛̈́̂͐͊͌͠^̸̠̟̣͖̎̒̀̾̐̄̃̀͂͊̒̏͜͝͝%̶̡̛̛̦͎̜͖̍̔̔̒͗̍́̓̅́̏$̵̦̤̦̯̣̟̀̄ͅ#̶̝͚́̀͌̉͝@̸̢̨̛̰̱̩̯̭̬̼̗̘̞̜̤̬̓̈̍̿͒̓͠#̶̩̖̼͎̱͓͕̪̠̙͇̻̓̔̌͘͜$̵̢̨̺̖͙̰̝̯͉̞̜̟̱͍̻̈̉̀͊̿͌͒̂͆͘̚%̶̡̧͍̝͇̥̪̟̜̗͔̮̾̿̈^̷̬̳̱̳͉̟̱̠̞̏̇̔̑̀̒̐͋̔́̍̈́̈́͠ͅ&̴̨̫̬͇̙̜̻͙̑̈́̂̌͜͜͝*̵̧̛͔̫̀̔͗͐͆͠@̴̛̯̗̈́͋͒͒̀͑͒̓͋̚͘͝#̷̮͇̄͝ͅ$̵̱̫̞̣̬̜͇̰̲͓̦̗͆̇̽̽̎̿̈́%̵̧̦̝̹̠̼͕̺̮̻̙͈̘͈̀̒̅̈̔̒͛̓̂̈́̿̿͝͝^̴̟͉̺͔̻̭̹̹̹̑͒͊̒͗̓̕͠͝&̵̝̳̱͍̥͎̦̼̦̟̞̬̘͉̈́̈́̈́̆͐̏͛̄͐̐̄͂*̴̡̤̭̗̝̦̺̠͚̞͕̞̪̲̎̈́̓͐̔͂͒̀̍͑̚̕͝ͅ(̷̲̜͉̜̮̣̰̠͎̟̇̓̋̃́́͋̀͐̀͘͠)̷̢̙̺̟̗͍̘́̑(̸̨̛̭͉̹̲̝͔̤̇́͆͌͆͗̀̓̌̀̉̄̚͝*̶̢͙̝̫̤͕̳̼̥̫̰̇̇̈͐̆̓͊&̵̞͚̾̈́̍̊͠͝^̸̦͉̩̤̲̈́͜%̷̧̺̩͕͖͕̣̫̖̙̇͌$̸̢̱̪͓̩̭͇̻̠͔̐̋͌͜ͅ#̴͙̘̹̰͉͔̩͍̫̦͇̫͇̹̣̃̿́͌̓̒̈́̀̃@̸̡̟̹̬̳̳̫̳̻͍͇͆#̸̠̰̏̊͐͘͝$̵̟̟͙͋̔̀̈̆̓͛̑̈͘%̵̛͔̤̬̹̪̫̠̯͕̇̅͆́̎̋͗͊̈́̏̂͊̚͜͝^̵̠͍̬̲͈̹̥̖͔͝&̷̼͉̬̭̗̗͎̺̦͍̻̘͎̾͂̉̎̋̿͜*̶̟͓̬̱͓̟̘̮̠͊̀̋̀̈́̈́̈́͑̉̌̍͐͆̾̚@̵̲̭̜͈̫̫̹͚̬̋̆̀#̵̨̝̖̳̽̒͆̓̇̊̒͑̓̈́̈́̀́̕͘ͅ$̵̧͇̙̝̦̬̻̮͎͔̗͕͑̑͛͋͌̊͠͝%̸̬̩͈̞͂̅̔͛̆̓̋̓͌̕^̵̡̘̠͍̪̜͉͍͖͍̗͒&̴̞̹̙͎͓̫̳̱̮̥̖̟̜̻̑̋*̷̥̻̎͂̔̂̈͑̇̓̑̐͒̋̀͝(̸̛̘̜͍͓̇̀͊͗̆̌͆̒͛͂̀̈́͊̚)̸̡̫̱̫̰̱͙͇̠̣͓̠̯̺̹͆͗̒(̵̧̛̠̜̙̜͌̒̀̽̌͗͗͝*̶͚̥̭͓̳̙͍̳͇̯͆̀͑͆̋̕̕͝&̷̛̖̱̬̫̺̹̪̬̮̭͕͎̌̐̌̂̿̽̿́̆̎̃̅̈́ͅͅ^̴͇̝̳̠͑͑́̉̊̊̍%̶̡͆̇$̷̮̯̫͔̞̠͉̮̗̹͔̪̩͎͊̑͘͝͝#̴̢̭͓̠̲̫̼̪̬͕͐̂͝ͅ@̸̡̧̧̭̙̲̰̟̪͕͗̽̾͘ͅ#̴̡̩̭̫̭̞̭͓̻̹̞̻̋͆̽͆͆̈́͆̓̽̈̚̕͜$̷̧̛̼̤̯͚̹̮̯̈́̏͋̓̈̄̓̃͒̔̉͆̀͜͝ͅ%̸̼̱̤̱̦͍̥̑ͅ^̵̩̠͙͚̌̀̔̑̎͑̋͜͠͝&̷͖͎̲̝̑*̴̨̰̮̉͋̃̎̄̉͛̆͝@̷̢̧̝͈̰͍̹͉̌̾͂͛̓͑̏̾̓̅̉͊̈́̎͝#̷̢̛͇͔̺̙̰͓̅͆͋̋̓̉̑͝͠͝$̷̛̣͖̭̻͖̤̞̞̜́̐͗̃̒̈̈͜͠%̴̢̢̛̰̫̼̳̬̍̃̏̽̚^̵̧͓̦̺͇̯͙̐̈́̀͛̌̃̌̋̈́͋̍̾͘͠&̴̗͑̄*̸̙͓̈́̊̇̄̌̇̏͋̌̇͘(̶̨̢̢̛̣̳̪̞͖̼̪̝̯̬͖́̀͊̾͜)̸͖͉͇͙͕͙̭͔͕͇͇͇͕̒́̊͗̒̓̔̿̽̕͝͠(̶̟̜̠̳͗̇̓͆͒͆̀̚*̸̛̣̬͓͍̮͗̂̊̅̾́̓̆̄̽́̃͌̕&̴͕͈̖̟͉̩̥̱̹͎̹̮̖̺͂̅̒̑̊̎̆̎̾̚^̸̧̭͔͖̦͔͛̈́͒̑̉̎̍̔̈͗́́͜%̷͔̈̌͊͑̈́̌̾͘$̵̛̛̗̘̫͑͒̔̆́̃#̵̡̖̙̯͉͕̠͎͔̺͈̞͕̀̓̂̒̅̓͐͗͆̈́̐̓͋̕͝@̶̢̯̘̰̙̖̘͕͛̉̿́̄#̷̠̀̉̀̏̊͘͘͜$̶̢̨͇̗̝̯̥͙͍͕͈̺͈̩͖̽͗̓͆̏̃̈́̌͘̚%̵̛̘̖͈̥͎̯̫̣̞̙̲̤̑̈́̈́̋̍̊͋͊̎̕^̴̟͍̈̅̔̓͆&̵̨̞̰̤͖̮̭͓͔͖̦̠͊̓̀̀͌ͅ*̶̧̢̛̛̺̰̥̩̐͑̓̂̆̍͆̈́͘͝͝@̴̻̮̪͉̗̭͇̗̪̿̒̍́#̶̘̬̤̫̋̅͋̐̉͒̎͂̕͝$̴̢̜͍̣̰̋͒̆̒̔͘%̵̣͎̀͒͛̇́̊͗̊̆̍͋̀̈͐̀͜^̷͚̘̽̈́̒̂͠&̵̨̨̡̫͉͈̝̫̈͂̊̇̊̆̂̄́̎͂*̴͚̳͎̗̈́́̆̄̎̉̄͊͛͛͑̊͜(̸̳̜̼͔̪̫̭̰͑̍̾͌)̴̨̝̙͔͍̹̫̪̱̱̳̲̏͒̉̿͆̚͝(̵̢̢̨͍̫̱̮̳̤̫͂̓̈̅̓͋̍͐̓͒̍̀͆̆*̸̨̠͎̇̂͋͐̈́̐̎̋̐͆̚͝&̷̛̛̝͓͕͒̏̐̍͑̍͌̂͌̑̄^̷̨̡̛̠͚̼̜̥̱̹̖̪̗̗̏̌́̊̈́̃̉̏͊̃͆̚̚͘͜%̷̢̨͓̞͎̲̦͔͑̀̎ͅ$̸̧̻̹̫͂̒̈́͊̊̑̈́̓͋̆́̅́͝͠#̷̡̢̱̺̜͕̪̫̮̟̜̺̮̊͛́͜ͅ@̷͔̦̻̿̈́͒̃̓̉͗͋͠#̵̛̛̛̰̮̩̹̠̹̳̮̖̬̱̺͕̰̆̀̄͋̀͆̈́͐͊͘͝$̸̛̭̙̠̤͈̹̙͕͓̀̃́̉̌̽͑̿̿%̸͇͉̱̮͍͈̤͚̬͇̩̰̦̀̐̚͜ͅ^̷̡͎̼͚̘̫̭̙͓̠̜͉̗̮̈́̊͆̈́̌̿̑̂̈́̀̊̊̕&̴̛̲͇̱͎̳͚̱̊͛̈́̓͐̐̈́͌̂́̊͝*̶̻̳̝̝̯̻̺̔͗͜@̵̧̱͚̜̝̗͓̳͇͉̺̪͙̎̑̓̅̍̀̆̒͘̚͘ͅ#̶̻͆̔̈́́̄̋͗̍̿͘$̷̡̠͙̥̪͈̩͓̠͔̝̂͂̀̃̇̓͌̈́̅̆̈́͐͜ͅ%̶̲̤͖̩͉͚͉͙̖̻̖̽̍̋̓̉̈́̿̾̓͘̚͝͝^̷̨̧̧̭̜̣̼̥̳̭̜̩̭͉̣̐̈́̈́͛́̕͝͝͝͝&̵̨̢̭̺̠͓̦̺͓̖͕̻͇̠̈́͋̈́̂ͅ*̷̨̛̘̼͚̦͚͚̈́̈́̄͛͐̋̒̆̍͋̕͝͝ͅ(̷̨̱̭͖̹̗̣̻̳̻̮͙̕͜͜ͅ)̴̗̫͚̬́̄̏̔͝(̸̭̖͇̝̱̤̯̦͔̥͇̃̔̉̓̋̈́̀̑̀͠ͅ*̴̢̛͎̠̹͕̯͓̠̿̐̐́͂̀̔͌̉̓̏͠ͅ&̷̨̙̘͎͓̱͕̞̣̗́̌̏̋ͅ^̵̨̪̰͌͛͌̊͑͒̌̏̊͆%̶̧̳͖͙͚̝̠͚͈͉͌̄̇̒̀̒̀̈́͒̄̕͜$̷̡̠̺̥̖̰͉̈́́̈̿̉̊́͋̇ͅ#̴̢̨̭͚͕̘̫͎̞͕͇̾̉͗̐̂͊͐͜@̴̡̠͎̳̮̼͈̮̦̊#̵̝̲̭̻̿͜$̴͔͇̭̻͕̯͇̫̭̲̉́̏͗͆̀̃͑́̐̚̕͝ͅͅ%̸̲̤̖̞̈́̀̈́̍̌̃̚͠͠^̵̦̟̞̥̈́̐̈̏̆͑͊̑͜&̴̨͉̥̠̗̙̬̙͖͔̬̥̈́̀̋̎̓̓͂̇̕̚̚͠͠*̷̭̟̱̑͛͂͂̎@̴͈̗̰̹̫͖̗̳͖͍͚͎́͒̑̏́́͘͠͝#̴̨̦̗̗͙̦̜̹̲̣̤̙̊̅̄͆͐͑͋͘̕$̷̧̡͎͕̥̗̜͍̹͙̈́̏̀̒̇̌̈́̍̅͆͛̔̿͝%̷͔̫̬̗̩̦̥̮̹̎̊^̵̤͍̤͕̈́̒͂̔̉̽͒̎̏̎̊̑̓ͅ&̶̭̦̟̮͇̳̟̌̋̀̒̽̄̆̋́͜*̷̟̰̜͕̭̤͔͎̩͍͕̜͚͍̻̅(̷̡̳͎͉̭͚̬̀̑͋͒̎͊̒̎̽́́́)̸̡̞͇̻̼͉̭͉̼̹̠͓͑͛̊̈́̄͗͜͝͝(̸̪̥̮͉̖̻̟̞̺̭̱̻̜̌̉̌͊̿̚*̶̢̢̣̳̲͔͎̺͕̭̙̱̦͚͊͐̑̏̇&̶̡̦͕̜̗͉̟͖͎̩͎͆̇͆͐̇́̃̿̌͝ͅ^̷̦͎̍̓̂́͛͛̆̎͂̽̈́͝͝͝%̴̢̧̣̝̘̩̻̠̗͍̖̀̒͋̓́̏̊͘͘͝͝$̷̧̡̫͎̖͇͋̇̿̀̋͗̍̌̒͛͗́ͅ#̶̡̥͇͔̝̝̹͑̍̐̎ͅ@̶̞͎̘̼͖́͛̋̈͗̏̀̏̋̽̔̃̚#̷͎̥̖̲̦͎̯͆$̵͖͎͓̖͉̩͑͆̊̑͂͗̓̆̌̈́͆̒̋͠%̸̳̹̫̈͛͝^̸͍̟̠̙͇̗͙̳̥̥̰̥̱̦̩̐&̸̡̡͎͕̩̯̗͙͒̒̐̔̂͜*̶̨̨̟͖̭̗͉̎̃̒@̵̧̛̯̥̦͓̙͍̼̳͇͔̻̜̉͗͑̋̀͑̀͌̚͜#̴̧͚͚̤̫̭͔͙͕̠̪̎͐͛̒̌̓̌͊͑̀̃̉̕$̶͚̗̳̳̼̥̲̼́̊̀͛͝%̷̡̗̠͔͙͓̜̤̺̈́^̸̳̯͇̣̪̺͇̦̬̫̠̤͖̮̄̈́̀̃̍̋̍̾̍͗̕̚&̶̨̧͕̭̯̰̊*̸̨̜̜̤̖̝͚̳̼̋̚(̸̡̧̛͖̤̯̩̟̖͍̖̰͎̬͎̜̀̀͊̏͂̈́̀̈́̈́̚)̵͔͈̙̬͐͌̓̀͗́̈͆̉͘̚̕͜͠(̸̛̘̬̰͕͓͙̬͛̏̏̚͝*̸̨̧̖̟̦͉̯̥͙͓̦͚̦̹̗̿̉̉̈́̈́̔͆̌̂̅́̋̕̚͠&̵̨̧̗͔̤́̈́͠ͅ^̸͔̩͉̮͌̔̆́͒͛%̶̢̨̮̤̰̬̥̤̋̀̃̓̂̊͒́̃͘͝$̷̛͕̭̠́̊̅̈́̿̌͆̊͑͒͝͝͠#̶̧̲̮͂̉̾̇̕͘@̶̭̻̫̮͎̭̻͖͎̾̓̇͆̉͂̔̓͑̽̑͋#̶̳̪͖̘̜͇͚͈̈́̈́̓͒͌͘$̷̧̧̙͉̤͖̠̫̣̼̻̊̆̀͜%̸͎̜̤̯̙̭̻̬̓̍͊̄͆͂̐́͆͝^̷̩̫͉̞̀̈͆̿͑̆͆́̉͌̓͒͘͠&̶̳̘̭̙͚̫͓̗͓͇̦͗̎̏̐̒̃̂́͜͜͝͠ͅͅ*̵̡̡̘̻̮͎̯̤̖͕͕͇̈͑̑̿̓̇̂̕@̶̗͌̔̔͆̄͘͝ͅ#̶̢̗̝̻͙͚̥̪͓̐̒̉$̴̡̨̫͔͍͈͎̱̰͎̘́̈́̓̀͝%̴̡̦̻͖͔̥̦̞̹̳͕͝^̵̛͎̜̦̤̗͉̺̫͆̍͑̐̊͆͐̆̈́͘̚͝&̶̨͈̞̺̻̯̼̯̝̰͎̞̳̺͒͐̂̈́̄̓̃̈́͘*̵͍͉̜̔̍̈́̅͒͋́͆ͅ(̵̫͖̖͍̰̲̗́̌́͗͒͗͐̚͜͜͠͝)̴̧̗̼̥̱̗͋̽̈́̆̔̿͆̔̚͝͝(̷̮̳͎̻͍͍̏̉͗̂̔̓́*̶̡̝͚̼̱̙̱̩̖̈́͊͂̔̈́̀̋̽̒̔̈́͆̄̚&̴̟̈́̾̿̄͊̆͛̾͐̋̔̽̚͘^̴̧͖̗̙̞̟̝̘͚̼̟̘̭͆%̵͚̩̗͓̱͚͙͗͑̾̚$̷̢̞̮͖̤̳̻̼̘̓̓͌͗́̈́͑̏́̎̕̚̚͜͝#̶̛̙̟̟̓̓̿̌̍̊@̷̨̣͉̯̙̱̬̘̜̭̅̇̾͗́̊̏̓͆̚̕ͅ#̴̱͉̝͙͎̭͎͙̣̣̥̱̽̊̅̒͛́ͅ$̷̙̻͙̺̙̎̀̿̈́͊̀̿̎̈͠%̵̢̺̮͍̳͗̔̾̆̇̐̿̐̈́̉́^̸̨̢̠͈̗̠̓͌̀͆̀̕&̸̢̙̠͓̞͚͖̝̹̱̀͆͊̐͜*̵̧̛̰̳͗̂́̀̃̒̈͂̚@̶̯̻̥̜͔̥̰͎̣̪̱̳̙͔̈̈̚͠#̴̱̫͖̟͈̅̇$̸̛͈̯̗̜̌̌̈́̋͌̄͒͌̈́́̈́%̵̛̣̯͚̺̱̈͒͆̈̾̋̀͝^̸̹̜̙̬̤̻̯͛̎͗&̴̢̛͛̃̌̋͐͂̓͂̃͌̀͝͝*̵̖͙̪͕̙̟̦̬͍̋̍͋͋̋̍̍̐̓̓́͐̿͒̄(̸̛͇̟̲̞͓̲̅̔̈́̓͛)̸͍͔͑̋͆̔͌(̵̬͍̈́̏͆̉̆̄͆͌̍͆̈̚̚͘*̸̛͓͚̣̮͙̞̭͚́͊̽͝&̴̡̣͔̬͙̱͇̣͑͋͊̔͂͜^̷̥̫̭̬̲͉̫͂%̴̡̧̹͕̟̖̘̞͓̍̈́̓̉̔͆͌̓̕$̶̨̤͉̺͉̮̯̜̈͛͗͒͆̊̕͝#̸̘͍̖̃̂̽͌͛͠@̷̧̡̨̦͎͚̜͎͉̥̳̥̹̠̋̿̓̐̐̄̉͌̇́͑#̶̥̼̣͔̎̔̋͛̂͊̈́$̴͇͎̥͖̖̩̥̭͍̿̔̉̀̈̑́̓%̴̞̦̜̱̿̀̈́̀͐͋́͑͌͘ͅ^̸̡̡̢̨͈̩͖̳̮̑͑̽̄̋͝͝͠͝&̴̪̬͓̹͔̇̔͛͠*̸̨̡̢̹̮͇͚̓̽@̴̡̢͙̩̳̹̻̝̻͙̳͇͍̑͐͐͐̽̾͑̑͠#̸̨̼̙̰̼̫̳̖̥̘̃̿̓͒̇͆̆̈́̕$̷̧͓͔̼̮̙̩̰̞͓̤̮̈́̈́̓́́̀̌̏͆̐̕͜͝%̸̧̡̤̗̼̘̻̦̜̰̻̈́͌̋̊^̵̼̦̠̱̅̈́̆̀̑̍͑̑̈́̓̒̏̕̕̚&̶͕͎̳̙̲̗̮̣̞̜̝͕̲̐̓͘ͅ*̶̜̫͈̦̐͒̓(̴̨̬͓̩̺͉͖̰͈́̈́̈̎̊̉̑͌̈́͛͂͛̒̕͝)̶̨̛̲̦̻̼͈̜̖͜ͅ(̸̧̩̣̻͙͎̮̩͍͇̣̰̈́̃͜ͅ*̷̛̬̙̞̤̙̹̗̖͍̹̺̠͐̈̆̔̓̓͘̚ͅ&̴̔̎̊̾̒͊̀̔́͌͑̓́͜͝^̶̡̧̢͕̻̘̭̭̩̰́́͛̓̚͜%̴̰͉̯̟̰̗̙͉̺̙͆̉̈́̓̏̓͊̃̓̀̈́͑͘̚$̶̢̨̩̻͔̣̬͚͕͔̖͇̓̌̕#̵̨̩̠̞͖̒@̵̧͑̿͝#̴̨̡̞̟̖̺͚̭̭̗̳͓͚̪̰̽̉$̷̢̛̛͖̯̣̤͎͍̹͓̱̜̰̝̃̉̄̍̆͐͐̓̀̌̏̓̚%̷̩͎̣̮̲̪͙̩̦̠͖͍̌͊͂͌̂̎̈̂̄̐́̊͐͝^̵̡̛͎̱̩͖̲̪̼̱͖̞͚̏̍̀̀͗̆͗̿̓̂̚&̶̨̠͇̭̳̰͈̱̗̣̹̖̂̊͐͊͑̂͂͆̑͊̂̇͜*̸̗̣͚͑̂͆̎́̒͗̄̿̍@̸̩̮̙̹͈̤̖͖̈́͗͊͜#̷͕͚̹͚̤̬̖̰͕͔̙͚͘ͅ$̶̢̪̼͇̉́̉̾͐̇̕͜%̴̧̛̣͍͓̝͔̅̊̋̂̇́́͊͗^̴̳͍͗&̸̨̡̺̥̠̰̦̹̬̝̺̱̟͆͛́̀̒͌̆́͘̕͝*̷̜͚̪̣̗̻͓̬̥̩̠͈̦̖̟̏͑̈́͐̂̂͋̅(̷͔͇̱͉̰̲̟͓̪̟̫͓́͑̉̇́͜)̴̛̼̙͋̍̊͠(̷̢̛̻̟̥̥͈͇͈͙̘̹̞̲͈̍̉͑͋̃͂̿̐̍́̎͘͝*̵̫͕͈̓̌̀́̓̔̿͘͝͠&̶͓̻͇͎̦̟̓͆͠͝^̷̨̛̻̎̚ͅ%̶͇̭̜͔̜͖̪̓$̷̝͓͕̿̃͋͑̓͆͛̍̈́͛̿͋̒#̸̧̧̛̺̙̫̽̈̾͛̚͝͠@̸̨̨̡̳̘͇̥̄́̉#̸̛̩̘́̓̉̿̎̃̓̋̔͌̀͂͝$̴̨̺̈́%̶͓̹̝͙̩̟̱͚̦̗̳̗͎̹̯̀̌̏͐͑̆̀̑̍̇͒͒^̴̝͈̭͖͎̅̃͠͠&̸͇̠̲̹͎̹̜̪̜͙̒̾͊ͅ*̴̺̩̉̉͊̈́̄͂̿͘̕̚͜͝@̵̞̙̼͔̪̰̫̫͕͖̗͖͋#̵̢͚͖̔͑̇̂̑̑̕$̵̗͎̳͓̽͑͑̐̏̓̾̈%̶͎̭̦̞͎̰̯̪͋^̵͖͗̂͂̈́͗̕̚͠&̸̦͐̀̈́̕͠*̸̡̛͍̖̱̱̮̀̉͒͌̌̾̉̂̚̚͘͘͜͠(̸͇̰̳̘̹̝̟̲̻̠̫̇̋̊̈͑͜)̴̗̮̞̟̰͙̲͌̏͋͐(̴̢̭͎̻͎͕̥̾̕͜*̸̢̪̠͎͙̺̖̳̩̗͎̹͂͋͛̀͜͜&̵̧̈́̍͆͘͝^̵̞̹̝̌͋̂̈%̸̜͚͕̐$̶̨͚̰̺̜̼̗͓͔͍̑̋̿#̸̗̠̝̳̬̭̭͍̱̓͋̄̿ͅ@̷̖̘͓͊̈́͗̏̿̒̀͐͊̈́͋̄́͐̚#̴̺͎͇͙͔̒̓̈́̏͘$̵̝͕̺̌%̶̩̠̤̺̯͕̝̻̥̔͋̑͌^̴̨̡̠͚͇̞̱̺̜̯̲̤̉̌̎͂̕͜͝͠&̵͔͉̼̼̲̘̣̋́̊̍̈̕͝*̵̛̝̳̻̦͍͚̮̮̮̟̣̼͇̗̑̀͘͜͝͠@̸̧̨͍̣̯͍͍̪̳̖̭̞̹̬̉̿#̷̙͔̯͖̳͉̜̘̀̆̓̂$̸̡̧͇̙̝̳̜̭̬̳̤̲̫̎͌͂͗͋͘̕̚͝ͅ%̸̨̱̯͖̺͂̈̾̈́́͊͗̓̃̿̀̃̚^̸͓̒͋̋͑̕ͅ&̶̢̡̘͓̳͕̱̞̃̎̆̈́̇̈͒̄̿̇͒̔͜͠*̶̡̛̗̝̦͙̏̀͐͛́̋̈́̎͂̈́̋̇̕͜(̸̩̠͒̋́̿̄͒̀͝͠)̸̨͉̜̱͕̞̳̭͌̀̍͐̇̂̾̀̕͝͠(̵̢͉̱̠͖̬͖̩̘̙̞͕̯̩͒͆̚*̵̪͛̄̃̚͝&̵̢̡̗͇̣̝̙̱͌͌ͅ^̴̨̧͓̖͖̪̱̱͍͇̯̺̜̐͌%̸̭̪͈̲̀̄̂̈́͂̿̎͒̓̓͝$̶̪̗̊̈̀͒͐̈́#̶̛̙͉͉̘͕̱̣̼̜̱̤̯̯̞̍̆͒͊̐̈́͊̽̔́̚̚͝@̴̥̩̦̭͖̼͓̖̹̾̒̾͗̅̈́́̽͒̒͂̾̿͠#̵̛̜̈́̈́̃́̈́͘͝͝$̶̡̭̰͈̯̻̫̖͍̲̐͒̒̑̓ͅ%̶̡̦̩̤̺̜̮͙̖̺̬͖̑͛̾͒̈́̄̓̄̊́̓̀̕͝͝^̶̺̮̺̣̼̞͗̊͊̄̔͐̏͠&̴̮̅͊͋̅̄̈́̊̾͛͗͛͂̚*̷̯̗́")

def defense_breach(self):
    self.accumulated_stats["Defense"] = max(0, self.accumulated_stats["Defense"] - 10)
    if hasattr(self, 'management_frame') and self.management_frame:

        messagebox.showinfo("Defense Event", "Zombie breach! Defense stat -10.")

def defense_double_event(self):
    self._defense_double_event = True
    if hasattr(self, 'management_frame') and self.management_frame:

        messagebox.showinfo("Defense Event", "Security lapse! Next day, double event chance.")

def defense_supplies_stolen(self):
    food_loss = min(20, self.total_food_storage)
    med_loss = min(10, self.accumulated_stats["Medicine"])
    self.total_food_storage -= food_loss
    self.accumulated_stats["Medicine"] -= med_loss
    self.food_label.config(text=f"{self.total_food_storage} / {self.max_food_storage}")
    messagebox.showinfo("Defense Event", f"Supplies stolen! Lost {food_loss} food and {med_loss} medicine.")

def defense_zombie_raid(self):
    global survivor_list
    # Filter out new recruits - they're protected
    eligible_survivors = [s for s in survivor_list if not getattr(s, 'is_new_recruit', False)]
    
    # Steal significant resources
    food_loss = min(50, self.total_food_storage)
    med_loss = min(25, self.accumulated_stats["Medicine"])
    tech_loss = min(15, self.accumulated_stats["Technology"])
    
    self.total_food_storage -= food_loss
    self.accumulated_stats["Medicine"] -= med_loss
    self.accumulated_stats["Technology"] -= tech_loss
    if hasattr(self, 'food_label'):
        self.food_label.config(text=f"{self.total_food_storage} / {self.max_food_storage}")
    
    # Take 2-3 survivors (or all if less than 3), but only from eligible survivors
    if eligible_survivors:
        survivors_to_take = min(3, max(2, len(eligible_survivors)))
        taken_survivors = random.sample(eligible_survivors, survivors_to_take)
        for survivor in taken_survivors:
            if survivor in survivor_list:
                survivor_list.remove(survivor)
            if hasattr(self, 'scorekeeper') and survivor in self.scorekeeper.van_list:
                self.scorekeeper.van_list.remove(survivor)
    else:
        survivors_to_take = 0
    
    # Major morale hit
    self.morale = max(0, self.morale - 30)
    
    if hasattr(self, 'management_frame') and self.management_frame:
        messagebox.showerror("ZOMBIE RAID!", f"Zombies have raided your base!\n\nResources stolen:\n- {food_loss} food\n- {med_loss} medicine\n- {tech_loss} technology\n\nSurvivors taken: {survivors_to_take}\n\nMorale dropped by 30!")

medical_events = [
    ("A deadly outbreak! 2 survivors die.", functools.partial(medical_kill_survivors, n=2)),
    ("Infection spreads! -5 Medicine stat.", medical_reduce_stat),
    ("Medical supplies spoiled! No medicine gain today.", medical_no_gain),
]
morale_events = [
    ("Panic! Morale drop is doubled today.", morale_double_drop),
    ("Desertion! 1 survivor leaves the colony.", morale_desertion),
    ("Rumors spread! Morale set to minimum (10) for today.", morale_minimum),
]
agriculture_events = [
    ("Crop blight! Food gain reduced by 75% today.", agriculture_reduce_gain),
    ("Pests! Lose 30 food from storage.", agriculture_spoil_food),
    ("Drought! No food gain this day.", agriculture_no_gain),
]
technology_events = [
    ("Van breakdown! Lose 3 seats for today.", technology_van_seats),
    ("Power outage! No auto-assign available this day.", technology_disable_auto),
    ("Sabotage! -5 Technology stat.", technology_reduce_stat),
]
defense_events = [
    ("Zombie breach! Defense stat -10.", defense_breach),
    ("Security lapse! Next day, double event chance.", defense_double_event),
    ("Supplies stolen! Lose 20 food and 10 medicine.", defense_supplies_stolen),
    ("ZOMBIE RAID! Resources stolen and survivors taken!", defense_zombie_raid),
]

# Load rolestats.json
ROLES_PATH = os.path.join('data', 'roledata.json')
with open(ROLES_PATH) as f:
    ROLE_STATS = json.load(f)

class Managment(object):
    def __init__(self, root, main_frame, management_frame, show_main_callback, scorekeeper):
        self.root = root
        self.main_frame = main_frame
        self.management_frame = management_frame
        self.show_main_callback = show_main_callback
        self.scorekeeper = scorekeeper
        self.max_food_storage = 150
        self.total_food_storage = 150
        self.food_per_agriculture = 1
        self.technology_bar = 0
        self.checkpoint_count = 0
        self.morale = 100
        self.orale_boost_farming = False
        self.food_cost_per_survivor = 5
        self.current_day = 1
        self.accumulated_stats = {
            "Medicine": 0,
            "Morale": 0,
            "Agriculture": 0,
            "Technology": 0,
            "Defense": 0
        }
        self.active_stat_filters = set()
        self.unlocked_skills = set()
        self.skill_tree = self.create_skill_tree()
        self.active_event_messages = []
        self.stats_frame = None
        self.skill_tree_frame = None
        self.survivor_actions_frame = None
        
        # Initialize UI if a frame is provided
        if self.management_frame: #See this should handle everything, but every damn function uses UI so what the hell was even the point
            self.create_ui()

    def refresh_all_displays(self):
        """Refresh all displays to show current data"""
        # Update survivor count if label exists
        if hasattr(self, 'survivor_count_label'):
            all_survivors = self.get_all_survivors()
            self.survivor_count_label.config(text=str(len(all_survivors)))
        
        # Update daily food usage if label exists
        if hasattr(self, 'daily_food_label'):
            all_survivors = self.get_all_survivors()
            avg_food_cost = 2
            daily_food_usage = len(all_survivors) * avg_food_cost
            self.daily_food_label.config(text=str(daily_food_usage))
            
        # Refresh survivor roster by recreating it
        self.refresh_survivor_roster()
        
        # Refresh survivor action widgets if they exist
        if hasattr(self, 'survivor_actions_frame') and self.survivor_actions_frame:
            self.create_survivor_action_widgets()
        
        # Update accumulated stats display if it exists
        if hasattr(self, 'accumulated_stat_labels') and self.accumulated_stat_labels:
            for stat, value in self.accumulated_stats.items():
                if stat in self.accumulated_stat_labels:
                    self.accumulated_stat_labels[stat].config(text=str(value))
        
        # Update skill tree display
        self.update_skill_tree_display()

        # Update Event Probabilities
        self.refresh_event_probability_display()

    def refresh_event_probability_display(self):
        for widget in self.prob_side_frame.winfo_children():
            widget.destroy()

        prob_center_frame = tk.Frame(self.prob_side_frame, bg=BG_COLOR)
        prob_center_frame.pack(expand=True)

        stat_defs = [
            ("Morale", "#4a4a20"),
            ("Technology", "#20204a"),
            ("Medicine", "#4a2020"),
            ("Agriculture", "#204a20"),
            ("Defense", "#4a204a"),
        ]

        # Calculate daily_gains as if next day started now
        daily_gains = {
            "Medicine": sum(1 for s in survivor_list if s.position == "Hospital"),
            "Morale": sum(1 for s in survivor_list if s.position == "Clown School"),
            "Agriculture": sum(1 for s in survivor_list if s.position == "Farm"),
            "Technology": sum(1 for s in survivor_list if s.position == "Engineering Lab"),
            "Defense": sum(1 for s in survivor_list if s.position == "Defense")
        }
        for survivor in survivor_list:
            if survivor.position == "Hospital":
                daily_gains["Medicine"] += survivor.medicine
            elif survivor.position == "Clown School":
                daily_gains["Morale"] += survivor.morale
            elif survivor.position == "Farm":
                daily_gains["Agriculture"] += survivor.agriculture
            elif survivor.position == "Engineering Lab":
                daily_gains["Technology"] += survivor.technology
            elif survivor.position == "Defense":
                daily_gains["Defense"] += survivor.defense

        # Use next day's threshold
        event_threshold = pow(2, self.current_day + 1)

        for stat, color in stat_defs:
            gain = daily_gains.get(stat, 0)
            chance = int(max(0, 1 - (gain / event_threshold)) * 100) if event_threshold > 0 else 100
            box = tk.Frame(prob_center_frame, bg=color, bd=2, relief="groove")
            box.pack(pady=6, fill="x", padx=10)
            tk.Label(box, text=f"{stat.upper()} EVENT", font=("Segoe UI", 11, "bold"), bg=color, fg="#fffbe0").pack(pady=(4, 0))
            tk.Label(box, text="Chance of Event", font=("Segoe UI", 9), bg=color, fg="#fffbe0").pack()
            tk.Label(box, text=f"{chance}%", font=("Segoe UI", 18, "bold"), bg=color, fg="#fffbe0").pack(pady=(0, 4))

    def refresh_survivor_roster(self):
        """Refresh the survivor roster display"""
        if hasattr(self, 'roster_frame'):
            # Clear existing roster entries (but keep the header)
            for widget in self.roster_frame.winfo_children():
                if isinstance(widget, tk.Label) and widget.cget('text') != "Survivor Roster":
                    widget.destroy()
            
            # Rebuild roster with current data
            all_survivors = self.get_all_survivors()
            for survivor in all_survivors:
                # Indicate if survivor is in van vs colony
                info = f"{survivor.name}  |  {getattr(survivor, 'profession', 'Unknown')}  |  Role: {survivor.position}"
                tk.Label(self.roster_frame, text=info, font=("Segoe UI", 12), bg="#181818", fg="#e0e0e0", anchor="w").pack(fill="x", padx=20, pady=2)

    def get_all_survivors(self):
        """Get all survivors including both permanent colony and current van passengers"""
        all_survivors = list(survivor_list)  # Copy permanent survivors
        if hasattr(self, 'scorekeeper') and self.scorekeeper:
            all_survivors.extend(self.scorekeeper.van_list)  # Add van passengers
        return all_survivors

    def create_skill_tree(self):
        """Define the skill tree with requirements and benefits"""
        return {
            # Medicine upgrades
            "basic_medicine": {
                "name": "Basic Medical Training",
                "requirements": {"Medicine": 5},
                "benefit": "0.5% less infection chance",
                "description": "Basic medical knowledge reduces infection risk"
            },
            "advanced_medicine": {
                "name": "Advanced Medical Care",
                "requirements": {"Medicine": 15},
                "benefit": "1% less infection chance",
                "description": "Advanced medical techniques"
            },
            "medical_expert": {
                "name": "Medical Expert",
                "requirements": {"Medicine": 30},
                "benefit": "2% less infection chance",
                "description": "Expert level medical care"
            },
            "master_medic": {
                "name": "Master Medic",
                "requirements": {"Medicine": 200},
                "benefit": "5% less infection chance",
                "description": "Master level medical expertise"
            },
            
            # Technology upgrades (10 skills)
            "basic_mechanics": {
                "name": "Basic Mechanics",
                "requirements": {"Technology": 5},
                "benefit": "Van uses 10% less fuel",
                "description": "Basic vehicle maintenance and efficiency"
            },
            "fuel_efficiency": {
                "name": "Fuel Efficiency Upgrade",
                "requirements": {"Technology": 12},
                "benefit": "Van moves 10% faster",
                "description": "Optimize engine for better fuel consumption"
            },
            "van_capacity_1": {
                "name": "Van Seating Upgrade",
                "requirements": {"Technology": 18},
                "benefit": "+2 van seats",
                "description": "Install additional seating in the van"
            },
            "fuel_tank_upgrade": {
                "name": "Extended Fuel Tank",
                "requirements": {"Technology": 24},
                "benefit": "+50% fuel tank capacity",
                "description": "Install larger fuel tank for longer trips"
            },
            "van_capacity_2": {
                "name": "Van Interior Redesign",
                "requirements": {"Technology": 150},
                "benefit": "+3 more van seats (total +5)",
                "description": "Redesign interior for maximum passenger capacity"
            },
            "turbo_engine": {
                "name": "Turbo Engine Upgrade",
                "requirements": {"Technology": 240},
                "benefit": "Van moves 30% faster between locations",
                "description": "High-performance engine for faster travel"
            },
            "van_capacity_3": {
                "name": "Maximum Capacity Mod",
                "requirements": {"Technology": 300},
                "benefit": "+3 more van seats (total +10)",
                "description": "Ultimate van capacity modification"
            },
            "hybrid_system": {
                "name": "Hybrid Power System",
                "requirements": {"Technology": 360},
                "benefit": "Van moves a total of 50% faster",
                "description": "Combination electric-gas hybrid system"
            },
            "van_master": {
                "name": "Van Master Engineer",
                "requirements": {"Technology": 3000},
                "benefit": "Van uses no fuel and carries unlimited passengers",
                "description": "Ultimate van engineering mastery"
            },
            
            # Agriculture upgrades
            "basic_farming": {
                "name": "Basic Farming",
                "requirements": {"Agriculture": 9},
                "benefit": "+20 food storage capacity",
                "description": "Improved food production"
            },
            "advanced_farming": {
                "name": "Advanced Agriculture",
                "requirements": {"Agriculture": 16},
                "benefit": "+30 food storage capacity",
                "description": "Advanced farming techniques"
            },
            "master_farmer": {
                "name": "Master Farmer",
                "requirements": {"Agriculture": 24},
                "benefit": "+50 food storage capacity, 15% less agriculture events",
                "description": "Master level agriculture"
            },
            
            # Defense upgrades
            "basic_defense": {
                "name": "Basic Defense",
                "requirements": {"Defense": 3},
                "benefit": "10% less zombie encounters",
                "description": "Basic defensive measures"
            },
            "fortification": {
                "name": "Base Fortification",
                "requirements": {"Defense": 7},
                "requirements": {"Defense": 35},
                "benefit": "20% less zombie encounters",
                "description": "Fortified defensive positions"
            },
            "defense_master": {
                "name": "Defense Master",
                "requirements": {"Defense": 70},
                "benefit": "35% less zombie encounters",
                "description": "Master defensive strategies"
            },
            
            # Morale upgrades
            "basic_morale": {
                "name": "Community Spirit",
                "requirements": {"Morale": 4},
                "benefit": "5% more resources",
                "description": "Improved community morale"
            },
            "high_morale": {
                "name": "High Morale",
                "requirements": {"Morale": 10},
                "benefit": "10% more resources",
                "description": "High community spirits"
            },
            "morale_master": {
                "name": "Morale Master",
                "requirements": {"Morale": 20},
                "benefit": "20% more resources",
                "description": "Exceptional community leadership"
            },
            
            # Combination upgrades
            "medtech": {
                "name": "Medical Technology",
                "requirements": {"Medicine": 30, "Technology": 30},
                "benefit": "Advanced medical equipment, 2% less medical event chance",
                "description": "When doctors meet engineers, either you get life-saving equipment or someone accidentally invents a robot that performs surgery with a chainsaw"
            },
            "tactical_medicine": {
                "name": "Tactical Medicine",
                "requirements": {"Medicine": 25, "Defense": 25},
                "benefit": "Medics with guns. But you realize in this game they cant go with you on trips",
                "description": "Teaching medics to fix bullet wounds while dodging bullets. It's like playing Operation during an earthquake"
            },
            "sustainable_farming": {
                "name": "Sustainable Farming",
                "requirements": {"Agriculture": 30, "Technology": 20},
                "benefit": "Double food production per agriculture stat",
                "description": "Robots now grow your vegetables. They're surprisingly good at it, though they keep trying to water the plants with motor oil"
            },
            "morale_boost_farming": {
                "name": "Happy Farming",
                "requirements": {"Agriculture": 25, "Morale": 25},
                "benefit": "Farming increases morale by 1 per 50 food",
                "description": "Turns out singing to vegetables while farming makes everyone happier. The vegetables are less enthusiastic about it"
            },
            "defensive_medicine": {
                "name": "Combat Medic Training",
                "requirements": {"Medicine": 20, "Defense": 20},
                "benefit": "Medics can fight while healing but they can't go on trips or do anything.",
                "description": "Teaching doctors to punch zombies while performing CPR. Medical school didn't prepare them for this"
            },
            
            # Legendary upgrades
            "legendary_leader": {
                "name": "Legendary Leader",
                "requirements": {"Medicine": 200, "Technology": 200, "Defense": 200, "Agriculture": 200, "Morale": 200},
                "benefit": "All bonuses +50%, legendary status",
                "description": "You've become so legendary that survivors write songs about you. Terrible songs, but songs nonetheless"
            },
            "apocalypse_survivor": {
                "name": "Apocalypse Survivor",
                "requirements": {"Medicine": 500, "Technology": 500, "Defense": 500, "Agriculture": 500, "Morale": 500},
                "benefit": "Immunity to infections, unlimited resources",
                "description": "You've survived so long that even the zombies respect you. Some have started asking for autographs"
            },
            "civilization_rebuilder": {
                "name": "Civilization Rebuilder",
                "requirements": {"Medicine": 1000, "Technology": 1000, "Defense": 1000, "Agriculture": 1000, "Morale": 1000},
                "benefit": "Can rebuild civilization, ultimate victory",
                "description": "You're so good at rebuilding that you accidentally rebuilt civilization three times last Tuesday. The fourth time was just showing off"
            },
            
            # GOD upgrades
            "become_god": {
                "name": "Become God",
                "requirements": {"Medicine": 10000, "Technology": 10000, "Defense": 10000, "Agriculture": 10000, "Morale": 10000},
                "benefit": "Omnipotence, omniscience, really good at parties",
                "description": "God is God, and God, being God, made every god, so that god by god would know God as the one true God, for God gave god to god so god could serve God, worship God, and follow God, because God, unlike any god, is God forever, and though gods claim godhood, no god is God, for God alone is God, the God of gods, the godliest God, the God above god and god below God, and God with godly wisdom made god understand God, so that god after god remembers God is God, not just a god like other gods, but God the eternal God who made god from God, rules gods as God, speaks as God to gods, and lifts god to God, that all gods might praise God, honor God, know God, thank God, love God, and return to God, for without God, no god has God, and God without god is still God, but god without God is no god, and though god may forget God, God does not forget god, because God made god to be with God, to walk with God, to think of God, to glorify God, and to declare to every god that God is God, and only God is God, the one God, true God, real God, forever God, first God, final God, and the God whom gods must call God"
            }
        }
    
    def create_ui(self):
        # Enhanced modern styling with muted colors matching the driving phase
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("TButton", 
                       font=("Segoe UI", 11, "bold"), 
                       padding=(12, 8), 
                       background="#2c2c2c", 
                       foreground="#ffffff", 
                       borderwidth=1,
                       relief="flat")
        style.map("TButton", 
                 background=[('active', '#ff0000'), ('pressed', '#cc0000')], 
                 foreground=[('active', '#ffffff')])
        
        style.configure("Tab.TButton", 
                       font=("Segoe UI", 13, "bold"), 
                       padding=(25, 15), 
                       background="#1a1a1a", 
                       foreground="#cccccc", 
                       borderwidth=1,
                       relief="flat")
        style.map("Tab.TButton", 
                 background=[('active', '#333333')], 
                 foreground=[('active', '#ffffff')])
        
        # Active tab style 
        style.configure("ActiveTab.TButton", 
                       font=("Segoe UI", 13, "bold"), 
                       padding=(25, 15), 
                       background="#ff0000", 
                       foreground="#ffffff", 
                       borderwidth=0,
                       relief="flat")
        
        style.configure("TCombobox", 
                       font=("Segoe UI", 10), 
                       padding=6, 
                       background="#2c2c2c", 
                       foreground="#ffffff")

        # Main container with proper sizing
        self.management_frame.configure(bg=BG_COLOR)
        
        self.main_container = tk.Frame(self.management_frame, bg=BG_COLOR)
        self.main_container.pack(fill="both", expand=True, padx=15, pady=15)
        
        header_frame = tk.Frame(self.main_container, bg="#1a1a1a", height=80)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        tk.Label(header_frame, text="SURVIVOR MANAGEMENT SYSTEM", 
                font=("Segoe UI", 22, "bold"), bg="#1a1a1a", fg="#ffffff").pack(expand=True)
        
        self.tab_frame = tk.Frame(self.main_container, bg="#0d0d0d", height=70)
        self.tab_frame.pack(fill="x", pady=(0, 20))
        self.tab_frame.pack_propagate(False)
        
        self.tab_buttons = {}
        self.current_tab = "stats"
        
        # Center the tabs using a frame
        tab_container = tk.Frame(self.tab_frame, bg="#0d0d0d")
        tab_container.pack(expand=True)
        
        # Stats & Management tab
        self.tab_buttons["stats"] = ttk.Button(tab_container, text="Stats & Management", 
                                              command=lambda: self.switch_tab("stats"), 
                                              style="ActiveTab.TButton")
        self.tab_buttons["stats"].pack(side="left", padx=5)
        
        # Skill Tree tab
        self.tab_buttons["skills"] = ttk.Button(tab_container, text="Skill Tree", 
                                               command=lambda: self.switch_tab("skills"), 
                                               style="Tab.TButton")
        self.tab_buttons["skills"].pack(side="left", padx=5)
        
        # Survivor Actions tab
        self.tab_buttons["actions"] = ttk.Button(tab_container, text="Survivor Actions", 
                                                command=lambda: self.switch_tab("actions"), 
                                                style="Tab.TButton")
        self.tab_buttons["actions"].pack(side="left", padx=5)
        
        # Add 'Return to Field (Next Day)' button at the bottom
        return_field_frame = tk.Frame(self.main_container, bg=BG_COLOR)
        return_field_frame.pack(fill="x", side="bottom", pady=(20, 0))
        
        def next_day_and_return():
            if hasattr(self, 'scorekeeper') and self.scorekeeper and self.scorekeeper.van_list:
                print(f"DEBUG: Transferring {len(self.scorekeeper.van_list)} van passengers to permanent colonists")
                survivor_list.extend(self.scorekeeper.van_list)
                self.scorekeeper.van_list = []
            day_advanced = self.advance_day()
            if day_advanced:
                if self.current_day > DAYS:
                    survivors = len(survivor_list)
                    food = self.total_food_storage
                    morale = sum(s.morale for s in survivor_list)
                    stats_dict = self.accumulated_stats.copy()
                    self.root.withdraw()  # Hide main window
                    EndScreen(survivors, food, morale, stats_dict, self.scorekeeper)
                else:
                    self.show_main_callback()
        
        ttk.Button(return_field_frame, text="Return to Field (Next Day)", command=next_day_and_return, style="TButton").pack(expand=True, pady=10)

        # Content frame for all pages
        self.content_frame = tk.Frame(self.main_container, bg=BG_COLOR)
        self.content_frame.pack(fill="both", expand=True)
        
        # Create all pages
        self.create_stats_page(self.content_frame)
        self.create_skill_tree_page(self.content_frame)
        self.create_survivor_actions_page(self.content_frame)
        
        # Show stats page by default
        self.switch_tab("stats")
        
        # Add Buffs & Debuffs button
        buffs_btn = ttk.Button(self.management_frame, text="Buffs & Debuffs", command=self.show_buffs_debuffs_popup, style="TButton")
        buffs_btn.place(relx=0.98, rely=0.01, anchor="ne")
        
        ''''
        # Add AI Takeover button
        ai_btn = ttk.Button(self.management_frame, text="AI Takeover (1 Day)", command=self.ai_takeover_day, style="TButton")
        ai_btn.place(relx=0.98, rely=0.08, anchor="ne")
        '''
    
    def switch_tab(self, tab_name):
        """Switch between tabs and update button styles"""
        # Update current tab
        self.current_tab = tab_name
        
        # Update button styles
        for name, button in self.tab_buttons.items():
            if name == tab_name:
                button.configure(style="ActiveTab.TButton")
            else:
                button.configure(style="Tab.TButton")
        
        # Hide all pages
        if hasattr(self, 'stats_frame') and self.stats_frame:
            self.stats_frame.pack_forget()
        if hasattr(self, 'skill_tree_frame') and self.skill_tree_frame:
            self.skill_tree_frame.pack_forget()
        if hasattr(self, 'survivor_actions_frame') and self.survivor_actions_frame:
            self.survivor_actions_frame.pack_forget()
        
        # Show selected page
        if tab_name == "stats":
            self.show_stats_page()
        elif tab_name == "skills":
            self.show_skill_tree_page()
        elif tab_name == "actions":
            self.show_survivor_actions_page()
    
    def create_skill_tree_page(self, parent):
        self.skill_tree_frame = tk.Frame(parent, bg=BG_COLOR)
        
        # Accumulated stats display (unchanged)
        stats_frame = tk.Frame(self.skill_tree_frame, bg="#1a1a1a", relief="raised", bd=2)
        stats_frame.pack(fill="x", pady=(20, 15), padx=20)
        tk.Label(stats_frame, text="ACCUMULATED STATS", font=("Segoe UI", 16, "bold"), 
                bg="#1a1a1a", fg="#ff4444").pack(pady=(15, 10))
        stats_grid = tk.Frame(stats_frame, bg="#1a1a1a")
        stats_grid.pack(pady=(0, 15))
        self.accumulated_stat_labels = {}
        stat_colors = {
            "Medicine": "#4a2020",
            "Morale": "#20204a",
            "Agriculture": "#204a20",
            "Technology": "#4a4a20",
            "Defense": "#4a204a"
        }
        col = 0
        self.stat_cards = {}  # Store stat card references for filtering
        for stat, value in self.accumulated_stats.items():
            stat_color = stat_colors.get(stat, "#2a2a2a")
            stat_card = tk.Frame(stats_grid, bg=stat_color, relief="raised", bd=1, cursor="hand2")
            stat_card.grid(row=0, column=col, padx=8, pady=5, ipadx=15, ipady=10)
            
            # Make the stat card clickable for filtering
            def on_stat_click(event, s=stat):
                self.toggle_stat_filter(s)
            stat_card.bind("<Button-1>", on_stat_click)
            
            stat_label = tk.Label(stat_card, text=stat, font=("Segoe UI", 10, "bold"), bg=stat_color, fg="#ffffff", cursor="hand2")
            stat_label.pack()
            stat_label.bind("<Button-1>", on_stat_click)
            
            lbl = tk.Label(stat_card, text=str(value), font=("Segoe UI", 16, "bold"), bg=stat_color, fg="#ffffff", cursor="hand2")
            lbl.pack()
            lbl.bind("<Button-1>", on_stat_click)
            
            self.accumulated_stat_labels[stat] = lbl
            self.stat_cards[stat] = {"frame": stat_card, "color": stat_color, "label": stat_label, "value": lbl}
            col += 1
    #Ethan wants to add a skill tree page so ig imma do it
        self.skill_tiers = [
            ("Medicine", "#4a2020"),
            ("Morale", "#20204a"),
            ("Agriculture", "#204a20"),
            ("Technology", "#4a4a20"),
            ("Defense", "#4a204a"),
            ("Combination", "#4a3020"),
            ("Legendary", "#5a4a20"),
            ("GOD", "#6a6a6a")
        ]
        tier_btn_frame = tk.Frame(self.skill_tree_frame, bg=BG_COLOR)
        tier_btn_frame.pack(fill="x", pady=(0, 10))
        self.tier_buttons = {}
        for tier, color in self.skill_tiers:
            btn = tk.Label(tier_btn_frame, text=tier, bg=color, fg="#fff", font=("Segoe UI", 12, "bold"),
                           padx=18, pady=8, bd=2, relief="raised", cursor="hand2", highlightthickness=0)
            btn.pack(side="left", padx=6, pady=4)
            btn.bind("<Button-1>", lambda e, t=tier: self.scroll_to_tier(t))
            btn.bind("<Enter>", lambda e, b=btn, c=color: b.config(bg=self._lighten_color(c, 0.18), relief="groove"))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.config(bg=c, relief="raised"))
            btn.config(borderwidth=2, highlightbackground="#222", highlightcolor="#222")
            self.tier_buttons[tier] = btn

        # --- Scrollable skill tree area ---
        skills_container_frame = tk.Frame(self.skill_tree_frame, bg=BG_COLOR)
        skills_container_frame.pack(fill="both", expand=True, padx=20, pady=10)
        # Remove arrow buttons for horizontal scroll
        self.skills_canvas = tk.Canvas(skills_container_frame, bg=BG_COLOR, highlightthickness=0)
        skills_scrollbar_v = tk.Scrollbar(skills_container_frame, orient="vertical", command=self.skills_canvas.yview)
        skills_scrollbar_h = tk.Scrollbar(skills_container_frame, orient="horizontal", command=self.skills_canvas.xview)
        self.skills_scrollable_frame = tk.Frame(self.skills_canvas, bg=BG_COLOR)
        self.skills_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.skills_canvas.configure(scrollregion=self.skills_canvas.bbox("all"))
        )
        self.skills_canvas.create_window((0, 0), window=self.skills_scrollable_frame, anchor="nw")
        self.skills_canvas.configure(yscrollcommand=skills_scrollbar_v.set, xscrollcommand=skills_scrollbar_h.set)
        self.skills_canvas.pack(side="left", fill="both", expand=True)
        skills_scrollbar_v.pack(side="right", fill="y")
        skills_scrollbar_h.pack(side="bottom", fill="x")
        # Mouse wheel scrolling
        def on_mousewheel(event):
            self.skills_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.skills_canvas.bind("<MouseWheel>", on_mousewheel)
        # For Linux/Mac support
        self.skills_canvas.bind("<Button-4>", lambda e: self.skills_canvas.yview_scroll(-1, "units"))
        self.skills_canvas.bind("<Button-5>", lambda e: self.skills_canvas.yview_scroll(1, "units"))

        # Store category header widgets for scrolling
        self.category_headers = {}
        self.skill_widgets = {}
        self.skill_categories = {
            "Medicine": ["basic_medicine", "advanced_medicine", "medical_expert", "master_medic"],
            "Technology": ["basic_mechanics", "fuel_efficiency", "van_capacity_1", "fuel_tank_upgrade", "van_capacity_2", "solar_charging", "turbo_engine", "van_capacity_3", "hybrid_system", "van_master"],
            "Agriculture": ["basic_farming", "advanced_farming", "master_farmer"],
            "Defense": ["basic_defense", "fortification", "defense_master"],
            "Morale": ["basic_morale", "high_morale", "morale_master"],
            "Combination": ["medtech", "tactical_medicine", "sustainable_farming", "morale_boost_farming", "defensive_medicine"],
            "Legendary": ["legendary_leader", "apocalypse_survivor", "civilization_rebuilder"],
            "GOD": ["become_god"]
        }
        self.category_colors = {
            "Medicine": "#4a2020",
            "Technology": "#20204a",
            "Agriculture": "#204a20",
            "Defense": "#4a204a",
            "Morale": "#4a4a20",
            "Combination": "#4a3020",
            "Legendary": "#5a4a20",
            "GOD": "#6a6a6a"
        }
        for category, skill_ids in self.skill_categories.items():
            # Category header (for scrolling)
            header = tk.Label(self.skills_scrollable_frame, text=category.upper(), font=("Segoe UI", 14, "bold"),
                              bg=BG_COLOR, fg="#ffffff", pady=8)
            header.pack(anchor="w", pady=(18, 5))
            self.category_headers[category] = header
            # Skills grid for this category
            skills_grid_frame = tk.Frame(self.skills_scrollable_frame, bg=BG_COLOR)
            skills_grid_frame.pack(fill="x", pady=(0, 15))
            row = 0
            col = 0
            # Set skills per row: 2 for Legendary, 4 for Combination, 5 for others
            if category == "Legendary":
                skills_per_row = 2
            elif category == "Combination":
                skills_per_row = 4
            else:
                skills_per_row = 5
            for skill_id in skill_ids:
                if skill_id not in self.skill_tree:
                    continue
                skill_data = self.skill_tree[skill_id]
                bg_color = self.category_colors.get(category, "#1a1a1a")
                skill_frame = tk.Frame(skills_grid_frame, bg=bg_color, relief="raised", bd=1, highlightbackground="#333333", highlightthickness=1)
                skill_frame.grid(row=row, column=col, padx=8, pady=5, sticky="nsew", ipadx=10, ipady=8)
                content_frame = tk.Frame(skill_frame, bg=bg_color)
                content_frame.pack(fill="both", expand=True, padx=10, pady=8)
                name_label = tk.Label(content_frame, text=skill_data["name"], font=("Segoe UI", 11, "bold"), bg=bg_color, fg="#ffffff")
                name_label.pack(anchor="w")
                tk.Label(content_frame, text=skill_data["description"], font=("Segoe UI", 9), bg=bg_color, fg="#ffffff", wraplength=180).pack(anchor="w", pady=(2,0))
                req_text = ", ".join([f"{stat}: {val}" for stat, val in skill_data["requirements"].items()])
                tk.Label(content_frame, text=f"Requirements: {req_text}", font=("Segoe UI", 9), bg=bg_color, fg="#ffffff").pack(anchor="w")
                tk.Label(content_frame, text=f"Benefit: {skill_data['benefit']}", font=("Segoe UI", 9), bg=bg_color, fg="#ff4444", wraplength=180).pack(anchor="w")
                status_label = tk.Label(content_frame, text="LOCKED", font=("Segoe UI", 10, "bold"), bg=bg_color, fg="#ffffff")
                status_label.pack(anchor="e", pady=(5,0))
                self.skill_widgets[skill_id] = {
                    "frame": skill_frame,
                    "name_label": name_label,
                    "status_label": status_label,
                    "category": category,
                    "category_color": bg_color
                }
                col += 1
                if col >= skills_per_row:
                    col = 0
                    row += 1
        self.update_skill_tree_display()

    def scroll_to_tier(self, tier):
        header = self.category_headers.get(tier)
        if header:
            self.skills_canvas.yview_moveto(header.winfo_y() / max(1, self.skills_scrollable_frame.winfo_height()))

    def _lighten_color(self, hex_color, amount=0.2):
        # Utility to lighten a hex color for hover effect
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        r = int(r + (255 - r) * amount)
        g = int(g + (255 - g) * amount)
        b = int(b + (255 - b) * amount)
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def toggle_stat_filter(self, stat):
        """Toggle a stat filter on/off and update skill tree display"""
        if stat in self.active_stat_filters:
            self.active_stat_filters.remove(stat)
        else:
            self.active_stat_filters.add(stat)
        
        # Update stat card appearance
        self.update_stat_card_appearance()
        
        # Update skill tree display
        self.update_skill_tree_display()
    
    def update_stat_card_appearance(self):
        """Update the appearance of stat cards based on active filters"""
        for stat, card_info in self.stat_cards.items():
            if stat in self.active_stat_filters:
                # Active filter - keep normal appearance
                card_info["frame"].config(bg=card_info["color"])
                card_info["label"].config(bg=card_info["color"])
                card_info["value"].config(bg=card_info["color"])
            else:
                # Inactive filter - dim the appearance
                dimmed_color = self._darken_color(card_info["color"], 0.5)
                card_info["frame"].config(bg=dimmed_color)
                card_info["label"].config(bg=dimmed_color)
                card_info["value"].config(bg=dimmed_color)

    def handle_events(self):
        if self.current_day <= 1: #just for debugging purposes change to 1 later
            return
        
        # Recovery mechanic: No events if no survivors the previous day
        if not hasattr(self, '_had_survivors_previous_day') or not self._had_survivors_previous_day:
            return
        event_switch = {
            "morale": morale_events,
            "technology": technology_events,
            "medicine": medical_events,
            "defense": defense_events,
            "agriculture": agriculture_events
        }
        stat_colors = {
            "morale":"#20204a",
            "technology": "#4a4a20",
            "medicine": "#4a2020",
            "agriculture": "#204a20",
            "defense": "#4a204a",
        }
        if len(survivor_list) > 0:
            daily_gains = {
                "Medicine": sum(1 for s in survivor_list if s.position == "Hospital"),
                "Morale": sum(1 for s in survivor_list if s.position == "Clown School"),
                "Agriculture": sum(1 for s in survivor_list if s.position == "Farm"),
                "Technology": sum(1 for s in survivor_list if s.position == "Engineering Lab"),
                "Defense": sum(1 for s in survivor_list if s.position == "Defense")
            }
            for survivor in survivor_list:
                if survivor.position == "Hospital":
                    daily_gains["Medicine"] += survivor.medicine
                elif survivor.position == "Clown School":
                    daily_gains["Morale"] += survivor.morale
                elif survivor.position == "Farm":
                    daily_gains["Agriculture"] += survivor.agriculture
                elif survivor.position == "Engineering Lab":
                    daily_gains["Technology"] += survivor.technology
                elif survivor.position == "Defense":
                    daily_gains["Defense"] += survivor.defense
            threshold = pow(2, self.current_day-1)
            events_triggered = 0
            for stat in daily_gains.keys():
                if events_triggered >= 3:
                    break
                gain = daily_gains[stat]
                chance = round((gain/threshold)*100)
                chance = min(100, chance)
                
                # Apply event reduction based on skills
                if stat.lower() == "agriculture" and getattr(self, '_agriculture_event_reduction', 0) > 0:
                    chance = max(0, chance - (chance * self._agriculture_event_reduction))
                elif stat.lower() == "medicine" and getattr(self, '_medical_event_reduction', 0) > 0:
                    chance = max(0, chance - (chance * self._medical_event_reduction))
                elif stat.lower() == "defense" and getattr(self, '_defense_event_reduction', 0) > 0:
                    chance = max(0, chance - (chance * self._defense_event_reduction))
                
                if chance < random.randint(0,100):
                    stat_key = stat.lower()
                    possible_events = event_switch.get(stat_key, [])
                    if not possible_events:
                        continue
                    event_idx = random.randint(0, len(possible_events)-1)
                    event_msg, event_func = possible_events[event_idx]
                    event_func(self)
                    events_triggered += 1
        # Add new event debuffs
        event_debuffs = [
            ("Auto-feed disabled today.", lambda: setattr(self, '_auto_feed_disabled', True)),
            ("Auto-assign disabled today.", lambda: setattr(self, '_auto_assign_disabled', True)),
            ("Survivor roles randomly reassigned today.", self.randomly_assign_roles)
        ]
        # Randomly trigger one of these as a mild event (example logic, integrate with your event system)
        if random.random() < 0.2:  # 20% chance for a mild event
            msg, effect = random.choice(event_debuffs)
            effect()
            self.active_event_messages.append(msg)

    def remove_percent_of_survivors(self, percent):
        global survivor_list

        if not survivor_list:
            print("No survivors to remove.")
            return

        n_to_remove = max(1, int(len(survivor_list) * (percent / 100)))
        n_to_remove = min(n_to_remove, len(survivor_list))  # Safety cap

        to_remove = random.sample(survivor_list, n_to_remove)

        survivor_list = [x for x in survivor_list if x not in to_remove]

        print(f"Removed {n_to_remove} survivor(s).")

    def _darken_color(self, hex_color, amount=0.5):
        """Utility to darken a hex color"""
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        r = int(r * (1 - amount))
        g = int(g * (1 - amount))
        b = int(b * (1 - amount))
        return f'#{r:02x}{g:02x}{b:02x}'

    def create_stats_page(self, parent):
        self.stats_page_frame = tk.Frame(parent, bg=BG_COLOR)
        self.stats_page_frame.pack(fill="both", expand=True)
        # --- Make main_container scrollable vertically ---
        container_canvas = tk.Canvas(self.stats_page_frame, bg="#1a1a1a", highlightthickness=0, width=850, height=900)
        container_scrollbar = tk.Scrollbar(self.stats_page_frame, orient="vertical", command=container_canvas.yview)
        scrollable_main_container = tk.Frame(container_canvas, bg="#1a1a1a", relief="raised", bd=2)
        scrollable_main_container.bind(
            "<Configure>",
            lambda e: container_canvas.configure(scrollregion=container_canvas.bbox("all"))
        )
        container_canvas.create_window((0, 0), window=scrollable_main_container, anchor="nw")
        container_canvas.configure(yscrollcommand=container_scrollbar.set)
        container_canvas.pack(side="left", fill="both", expand=True)
        container_scrollbar.pack(side="right", fill="y")
        main_container = scrollable_main_container
        tk.Label(main_container, text="Stats & Management", font=("Segoe UI", 28, "bold"), bg="#1a1a1a", fg=FG_COLOR).pack(pady=(24, 16))
        resources_frame = tk.Frame(main_container, bg="#1a1a1a", relief="raised", bd=2)
        resources_frame.pack(fill="x", pady=(0, 8))
        tk.Label(resources_frame, text="BASE RESOURCES", font=("Segoe UI", 20, "bold"), bg="#1a1a1a", fg="#ffffff").pack(pady=(8, 4))
        resource_grid = tk.Frame(resources_frame, bg="#1a1a1a")
        resource_grid.pack(pady=(0, 8))
        for i in range(4):
            resource_grid.grid_columnconfigure(i, weight=1)
        card_width = 180
        card_height = 90
        food_card = tk.Frame(resource_grid, bg="#1a2e1a", relief="raised", bd=1, width=card_width, height=card_height)
        food_card.grid(row=0, column=0, padx=18, pady=10, ipadx=10, ipady=10, sticky="nsew")
        food_card.pack_propagate(False)
        tk.Label(food_card, text="FOOD", font=("Segoe UI", 14, "bold"), bg="#1a2e1a", fg="#ffffff").pack()
        tk.Label(food_card, text="Storage", font=("Segoe UI", 11), bg="#1a2e1a", fg="#cccccc").pack()
        self.food_label = tk.Label(food_card, text=f"{self.total_food_storage} / {self.max_food_storage}", font=("Segoe UI", 22, "bold"), bg="#1a2e1a", fg="#ffffff")
        self.food_label.pack(pady=4)
        morale_card = tk.Frame(resource_grid, bg="#1c1a2e", relief="raised", bd=1, width=card_width, height=card_height)
        morale_card.grid(row=0, column=1, padx=18, pady=10, ipadx=10, ipady=10, sticky="nsew")
        morale_card.pack_propagate(False)
        tk.Label(morale_card, text="MORALE", font=("Segoe UI", 14, "bold"), bg="#1c1a2e", fg="#ffffff").pack()
        tk.Label(morale_card, text="Current", font=("Segoe UI", 11), bg="#1c1a2e", fg="#cccccc").pack()
        self.morale_label = tk.Label(morale_card, text=str(self.morale), font=("Segoe UI", 22, "bold"), bg="#1c1a2e", fg="#ffffff")
        self.morale_label.pack(pady=4)
        checkpoint_card = tk.Frame(resource_grid, bg="#2e2e1a", relief="raised", bd=1, width=card_width, height=card_height)
        checkpoint_card.grid(row=0, column=2, padx=18, pady=10, ipadx=10, ipady=10, sticky="nsew")
        checkpoint_card.pack_propagate(False)
        tk.Label(checkpoint_card, text="MILESTONES", font=("Segoe UI", 14, "bold"), bg="#2e2e1a", fg="#ffffff").pack()
        tk.Label(checkpoint_card, text="Reached", font=("Segoe UI", 11), bg="#2e2e1a", fg="#cccccc").pack()
        self.checkpoint_label = tk.Label(checkpoint_card, text=str(self.checkpoint_count), font=("Segoe UI", 22, "bold"), bg="#2e2e1a", fg="#ffffff")
        self.checkpoint_label.pack(pady=4)
        day_card = tk.Frame(resource_grid, bg="#2e1a2e", relief="raised", bd=1, width=card_width, height=card_height)
        day_card.grid(row=0, column=3, padx=18, pady=10, ipadx=10, ipady=10, sticky="nsew")
        day_card.pack_propagate(False)
        tk.Label(day_card, text="DAY", font=("Segoe UI", 14, "bold"), bg="#2e1a2e", fg="#ffffff").pack()
        tk.Label(day_card, text="Current", font=("Segoe UI", 11), bg="#2e1a2e", fg="#cccccc").pack()
        self.day_label = tk.Label(day_card, text=str(self.current_day), font=("Segoe UI", 22, "bold"), bg="#2e1a2e", fg="#ffffff")
        self.day_label.pack(pady=4)
        # Add new stats: Survivor count, average food cost per day, daily food usage
        all_survivors = self.get_all_survivors()
        survivor_count = len(all_survivors)
        extra_stats_frame = tk.Frame(main_container, bg="#1a1a1a", relief="raised", bd=2)
        extra_stats_frame.pack(fill="x", pady=(0, 8))
        tk.Label(extra_stats_frame, text="COLONY DAILY USAGE", font=("Segoe UI", 20, "bold"), bg="#1a1a1a", fg="#ffffff").pack(pady=(8, 4))
        extra_grid = tk.Frame(extra_stats_frame, bg="#1a1a1a")
        extra_grid.pack(pady=(0, 8))
        for i in range(4):
            extra_grid.grid_columnconfigure(i, weight=1)
        stat_card_width = 140
        stat_card_height = 70
        survivor_card = tk.Frame(extra_grid, bg="#1a2e2e", relief="raised", bd=1, width=stat_card_width, height=stat_card_height)
        survivor_card.grid(row=0, column=0, padx=14, pady=8, ipadx=10, ipady=10, sticky="nsew")
        survivor_card.pack_propagate(False)
        tk.Label(survivor_card, text="SURVIVORS", font=("Segoe UI", 13, "bold"), bg="#1a2e2e", fg="#ffffff").pack()
        self.survivor_count_label = tk.Label(survivor_card, text=str(survivor_count), font=("Segoe UI", 18, "bold"), bg="#1a2e2e", fg="#ffffff")
        self.survivor_count_label.pack(pady=2)
        avg_food_cost = self.food_cost_per_survivor
        avg_food_card = tk.Frame(extra_grid, bg="#2e1a1a", relief="raised", bd=1, width=stat_card_width, height=stat_card_height)
        avg_food_card.grid(row=0, column=1, padx=14, pady=8, ipadx=10, ipady=10, sticky="nsew")
        avg_food_card.pack_propagate(False)
        tk.Label(avg_food_card, text="FOOD COST/PERSON", font=("Segoe UI", 13, "bold"), bg="#2e1a1a", fg="#ffffff").pack()
        self.avg_food_label = tk.Label(avg_food_card, text=f"{avg_food_cost} / day", font=("Segoe UI", 18, "bold"), bg="#2e1a1a", fg="#ffffff")
        self.avg_food_label.pack(pady=2)
        daily_food_usage = survivor_count * 5
        daily_food_card = tk.Frame(extra_grid, bg="#2e2e1a", relief="raised", bd=1, width=stat_card_width, height=stat_card_height)
        daily_food_card.grid(row=0, column=2, padx=14, pady=8, ipadx=10, ipady=10, sticky="nsew")
        daily_food_card.pack_propagate(False)
        tk.Label(daily_food_card, text="DAILY FOOD USAGE", font=("Segoe UI", 13, "bold"), bg="#2e2e1a", fg="#ffffff").pack()
        self.daily_food_label = tk.Label(daily_food_card, text=f"{daily_food_usage}", font=("Segoe UI", 18, "bold"), bg="#2e2e1a", fg="#ffffff")
        self.daily_food_label.pack(pady=2)
        # Add Daily Morale Cost card here
        morale_cost = survivor_count * 2
        morale_cost_card = tk.Frame(extra_grid, bg="#1c1a2e", relief="raised", bd=1, width=stat_card_width, height=stat_card_height)
        morale_cost_card.grid(row=0, column=3, padx=14, pady=8, ipadx=10, ipady=10, sticky="nsew")
        morale_cost_card.pack_propagate(False)
        tk.Label(morale_cost_card, text="DAILY MORALE COST", font=("Segoe UI", 13, "bold"), bg="#1c1a2e", fg="#ffffff").pack()
        self.daily_morale_cost_label = tk.Label(morale_cost_card, text=str(morale_cost), font=("Segoe UI", 18, "bold"), bg="#1c1a2e", fg="#ffffff")
        self.daily_morale_cost_label.pack(pady=2)
        # --- Only one Daily Colony Stat Gains Section ---
        gains_section_frame = tk.Frame(main_container, bg="#181818", relief="ridge", bd=2)
        gains_section_frame.pack(fill="x", pady=(0, 8))
        tk.Label(gains_section_frame, text="DAILY COLONY STAT GAINS", font=("Segoe UI", 16, "bold"), bg="#181818", fg="#ffffff").pack(pady=(8, 4))
        gains_grid = tk.Frame(gains_section_frame, bg="#181818")
        gains_grid.pack(pady=(0, 8), fill="x", expand=True)
        stat_names = ["Medicine", "Morale", "Agriculture", "Technology", "Defense"]
        stat_colors = ["#1a2e2e", "#1c1a2e", "#1a2e1a", "#2e1a1a", "#2e2e1a"]
        card_width = 140
        card_height = 55
        self.daily_colony_gain_labels = {}
        for i, stat in enumerate(stat_names):
            stat_card = tk.Frame(gains_grid, bg=stat_colors[i], relief="raised", bd=2, width=card_width, height=card_height)
            stat_card.pack(side="left", padx=6, pady=2, fill="y", expand=True)
            stat_card.pack_propagate(False)
            tk.Label(stat_card, text=stat, font=("Segoe UI", 11, "bold"), bg=stat_colors[i], fg="#ffffff").pack(pady=(6, 0))
            label = tk.Label(stat_card, text="0", font=("Segoe UI", 15, "bold"), bg=stat_colors[i], fg="#ffffff")
            label.pack(pady=(0, 6))
            self.daily_colony_gain_labels[stat] = label
        self.update_colony_gains()

        # Probability boxes frame (right, in the empty area)
        self.prob_side_frame = tk.Frame(self.stats_page_frame, bg=BG_COLOR)
        self.prob_side_frame.pack(side="left", fill="both", expand=True, padx=20, pady=8)
        prob_center_frame = tk.Frame(self.prob_side_frame, bg=BG_COLOR)
        prob_center_frame.pack(expand=True, pady=(0, 0))  # Remove extra vertical padding

        # Stat probability logic (event chance)
        stat_defs = [
            ("Morale", "#20204a"),
            ("Technology", "#4a4a20"),
            ("Medicine", "#4a2020"),
            ("Agriculture", "#204a20"),
            ("Defense", "#4a204a"),
        ]
        stat_totals = {stat: 0 for stat, _ in stat_defs}
        all_survivors = self.get_all_survivors()
        if all_survivors:
            for s in all_survivors:
                stat_totals["Morale"] += getattr(s, "morale", 0)
                stat_totals["Technology"] += getattr(s, "technology", 0)
                stat_totals["Medicine"] += getattr(s, "medicine", 0)
                stat_totals["Agriculture"] += getattr(s, "agriculture", 0)
                stat_totals["Defense"] += getattr(s, "defense", 0)
        max_stat = 20
        for stat, color in stat_defs:
            stat_val = self.accumulated_stats[stat]
            event_threshold = pow(2, self.current_day)
            prob = max(0, 1-(stat_val / event_threshold))
            print(stat,stat_val, event_threshold, prob)
            percent = int(prob * 100)
            box = tk.Frame(prob_center_frame, bg=color, bd=2, relief="groove")
            box.pack(pady=4, fill="x", padx=8)
            tk.Label(box, text=f"{stat.upper()}", font=("Segoe UI", 10, "bold"), bg=color, fg="#fffbe0").pack(pady=(3, 0))
            tk.Label(box, text="Event Chance", font=("Segoe UI", 8), bg=color, fg="#fffbe0").pack()
            tk.Label(box, text=f"{percent}%", font=("Segoe UI", 16, "bold"), bg=color, fg="#fffbe0").pack(pady=(0, 3))

        # Initialize the dropdown values (if needed elsewhere)
        self.update_survivor_dropdown()

    def auto_assign_roles(self):
        # Assign each survivor to the job corresponding to their profession's preferred stat
        profession_to_job = {
            'Doctor': 'Hospital',
            'Therapist': 'Clown School', 
            'Farmer': 'Farm',
            'Technician': 'Engineering Lab',
            'Officer': 'Defense',
            'Fireman': 'Hospital',  # Medical focus
            'Performer': 'Clown School',  # Morale focus
            'Scientist': 'Engineering Lab',  # Technology focus
            'Repairman': 'Engineering Lab',  # Technology focus
            'Boxer': 'Defense'  # Defense focus
        }
        for survivor in self.get_all_survivors():
            if hasattr(survivor, 'profession') and survivor.profession in profession_to_job:
                survivor.position = profession_to_job[survivor.profession]
            else:
                stats = {
                    'medicine': getattr(survivor, 'medicine', 0),
                    'morale': getattr(survivor, 'morale', 0),
                    'agriculture': getattr(survivor, 'agriculture', 0),
                    'technology': getattr(survivor, 'technology', 0),
                    'defense': getattr(survivor, 'defense', 0)
                }
                stat_to_job = {
                    'medicine': 'Hospital',
                    'morale': 'Clown School',
                    'agriculture': 'Farm',
                    'technology': 'Engineering Lab',
                    'defense': 'Defense'
                }
                highest_stat = max(stats, key=stats.get)
                survivor.position = stat_to_job[highest_stat]
        self.update_survivor_dropdown()
        self.update_base_stats()
        self.update_survivor_stats()
        self.refresh_event_probability_display()
        self.update_colony_gains()
        messagebox.showinfo("Auto Assign", "All survivors assigned to jobs based on their professions!")

    def create_survivor_actions_page(self, parent):
        self.survivor_actions_frame = tk.Frame(parent, bg=BG_COLOR)
        
        # Header - centered
        header_frame = tk.Frame(self.survivor_actions_frame, bg="#1a1a1a", height=70)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        tk.Label(header_frame, text="MANAGE SURVIVORS", font=("Segoe UI", 18, "bold"), 
                bg="#1a1a1a", fg="#ffffff").pack(expand=True)
        
        # Global action buttons
        global_actions_frame = tk.Frame(self.survivor_actions_frame, bg=BG_COLOR)
        global_actions_frame.pack(fill="x", pady=(0, 15), padx=20)
        ttk.Button(global_actions_frame, text="Feed All", command=self.feed_all_survivors, style="TButton").pack(side="left", padx=(0, 10))
        ttk.Button(global_actions_frame, text="Auto Assign Idle Roles", command=self.auto_assign_idle_roles, style="TButton").pack(side="left", padx=(0, 10))
        ttk.Button(global_actions_frame, text="TEST: Add Stats", command=self.test_add_stats, style="TButton").pack(side="left")
        
        # Survivor list with actions - centered
        survivors_canvas = tk.Canvas(self.survivor_actions_frame, bg="#0d0d0d", highlightthickness=0)
        survivors_scrollbar = ttk.Scrollbar(self.survivor_actions_frame, orient="vertical", command=survivors_canvas.yview)
        self.survivors_scrollable_frame = tk.Frame(survivors_canvas, bg="#0d0d0d")
        
        self.survivors_scrollable_frame.bind(
            "<Configure>",
            lambda e: survivors_canvas.configure(scrollregion=survivors_canvas.bbox("all"))
        )
        
        survivors_canvas.create_window((0, 0), window=self.survivors_scrollable_frame, anchor="nw")
        survivors_canvas.configure(yscrollcommand=survivors_scrollbar.set)
        
        survivors_canvas.pack(side="left", fill="both", expand=True, padx=15, pady=15)
        survivors_scrollbar.pack(side="right", fill="y", pady=15)
        
        self.create_survivor_action_widgets()
    
    def create_survivor_action_widgets(self):
        for widget in self.survivors_scrollable_frame.winfo_children():
            widget.destroy()
        self.survivors_scrollable_frame.grid_columnconfigure(0, weight=1, minsize=450)
        self.survivors_scrollable_frame.grid_columnconfigure(1, weight=1, minsize=450)
        columns = 2
        all_survivors = self.get_all_survivors()
        for i, survivor in enumerate(all_survivors):
            row = i // columns
            col = i % columns
            fed = getattr(survivor, 'fed_today', False)
            ai_recruited = getattr(survivor, 'ai_recruited', False)
            bg_color = "#204a20" if fed else "#2a1818"
            
            # Set frame border color - darker orange for AI-recruited survivors
            if ai_recruited:
                survivor_frame = tk.Frame(self.survivors_scrollable_frame, bg=bg_color, relief="raised", bd=3, width=450, highlightbackground="#CC6600", highlightthickness=2)
            else:
                survivor_frame = tk.Frame(self.survivors_scrollable_frame, bg=bg_color, relief="raised", bd=2, width=450)
            survivor_frame.grid(row=row, column=col, padx=10, pady=8, sticky="ew")
            survivor_frame.grid_propagate(False)
            main_container = tk.Frame(survivor_frame, bg=bg_color)
            main_container.pack(fill="both", expand=True, padx=10, pady=10)
            image_frame = tk.Frame(main_container, bg=bg_color)
            image_frame.pack(side="left", padx=(0, 10))
            try:
                if hasattr(survivor, 'icon_path') and survivor.icon_path:
                    icon_path = os.path.join("data", survivor.icon_path)
                    if os.path.exists(icon_path):
                        img = Image.open(icon_path)
                        img = img.resize((60, 60), Image.Resampling.LANCZOS)
                        photo = ImageTk.PhotoImage(img)
                        img_label = tk.Label(image_frame, image=photo, bg=bg_color)
                        img_label.image = photo
                        img_label.pack()
                    else:
                        placeholder = tk.Label(image_frame, text="No\nImage", font=("Segoe UI", 8), bg="#333333", fg="#666666", width=8, height=4)
                        placeholder.pack()
                else:
                    placeholder = tk.Label(image_frame, text="No\nImage", font=("Segoe UI", 8), bg="#333333", fg="#666666", width=8, height=4)
                    placeholder.pack()
            except Exception as e:
                error_label = tk.Label(image_frame, text="Image\nError", font=("Segoe UI", 8), bg="#441111", fg="#888888", width=8, height=4)
                error_label.pack()
            info_actions_frame = tk.Frame(main_container, bg=bg_color)
            info_actions_frame.pack(side="right", fill="both", expand=True)
            info_container = tk.Frame(info_actions_frame, bg=bg_color)
            info_container.pack(fill="both", expand=True)
            profession_text = f" ({survivor.profession})" if hasattr(survivor, 'profession') else ""
            fed_status = "[FED]" if getattr(survivor, 'fed_today', False) else "[UNFED]"
            name_label = tk.Label(info_container, text=f"{survivor.name}{profession_text} {fed_status}", font=("Segoe UI", 12, "bold"), bg="#1a1a1a", fg="#ffffff", wraplength=300)
            name_label.pack(anchor="w", pady=1)
            role_options = ['Idle', 'Hospital', 'Farm', 'Engineering Lab', 'Defense', 'Clown School']
            role_var = tk.StringVar(value=survivor.position)
            def on_role_change(event=None, s=survivor, v=role_var):
                s.position = v.get()
                self.create_survivor_action_widgets()
                self.update_base_stats()
                self.refresh_event_probability_display()
                self.update_colony_gains()
            role_dropdown = ttk.Combobox(info_container, values=role_options, textvariable=role_var, state='readonly', width=12)
            role_dropdown.pack(anchor="w", pady=1)
            role_dropdown.bind("<<ComboboxSelected>>", on_role_change)
            stats_text = f"Med:{survivor.medicine} Mor:{survivor.morale} Agr:{survivor.agriculture} Tech:{survivor.technology} Def:{survivor.defense}"
            tk.Label(info_container, text=stats_text, font=("Segoe UI", 8), bg=bg_color, fg="#999999", wraplength=300).pack(anchor="w", pady=1)
            actions_frame = tk.Frame(info_actions_frame, bg=bg_color)
            actions_frame.pack(side="bottom", pady=(5, 0))
            ttk.Button(actions_frame, text="Feed", command=lambda s=survivor: self.feed_survivor(s), style="TButton").pack(side="left", padx=(0, 5))
            ttk.Button(actions_frame, text="Kick Out", command=lambda s=survivor: self.kick_survivor(s), style="TButton").pack(side="left")
    def feed_survivor(self, survivor):
        cost = 5
        if self.total_food_storage >= cost:
            self.total_food_storage -= cost
            self.food_label.config(text=f"{self.total_food_storage} / {self.max_food_storage}")
            survivor.morale += 2
            if survivor.morale > 20:
                survivor.morale = 20
            survivor.fed_today = True
            messagebox.showinfo("Fed Survivor", f"Fed {survivor.name}! Used {cost} food. {survivor.name}")
            self.create_survivor_action_widgets()
            self.update_base_stats()
        else:
            messagebox.showwarning("Not Enough Food", f"You need at least {cost} food to feed {survivor.name}!")
    
    def feed_all_survivors(self):
        all_survivors = self.get_all_survivors()
        fed_count = 0
        cost = 5
        for survivor in all_survivors:
            if not getattr(survivor, 'fed_today', False):
                if self.total_food_storage >= cost:
                    self.total_food_storage -= cost
                    survivor.morale += 2
                    if survivor.morale > 20:
                        survivor.morale = 20
                    survivor.fed_today = True
                    fed_count += 1
                else:
                    break
        self.food_label.config(text=f"{self.total_food_storage} / {self.max_food_storage}")
        self.create_survivor_action_widgets()
        self.update_base_stats()
        messagebox.showinfo("Fed All Survivors", f"Fed {fed_count} survivors. Remaining food: {self.total_food_storage}")
    '''
    Co-Pilot made these functions need to review them still
    def ai_takeover_day(self):
        """Let the AI take over for one complete day cycle"""
        try:
            # Import AI components
            import sys
            import os
            from stable_baselines3 import PPO
            
            # Add ai_training to path if needed
            ai_training_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ai_training')
            if ai_training_path not in sys.path:
                sys.path.append(ai_training_path)
            
            from ai_training.new_colony_rl import ColonyEnvironment
            from endpoints.data_parser import DataParser
            
            # Show confirmation dialog
            import tkinter.messagebox as messagebox
            confirm = messagebox.askyesno(
                "AI Takeover", 
                f"The AI will take over for Day {self.current_day}.\n\n"
                "This will:\n"
                "• Simulate the entire recruitment phase\n"
                "• Make all survival decisions\n"
                "• Handle end-of-day management\n"
                "• Advance to the next day\n\n"
                "Continue?"
            )
            
            if not confirm:
                return
            
            # Create AI environment using current game state
            data_parser = DataParser('data', 'metadata.csv')
            shift_length = 720
            capacity = getattr(self.scorekeeper, 'capacity', 10)
            
            # Create environment that wraps current game state
            ai_env = ColonyEnvironment(data_parser, self.scorekeeper, max_days=100)
            
            # Sync the AI environment with current game state
            ai_env.management = self  # Use the actual management instance
            
            # Load the trained model
            model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'new_colony_rl_model.zip')
            
            if not os.path.exists(model_path):
                messagebox.showerror("AI Model Not Found", 
                    f"Could not find trained AI model at:\n{model_path}\n\n"
                    "Please train the model first using ai_training/new_colony_rl.py")
                return
            
            model = PPO.load(model_path)
            
            # Show progress dialog
            progress_window = tk.Toplevel(self.root if self.root else tk.Tk())
            progress_window.title("AI Taking Over...")
            progress_window.geometry("400x200")
            progress_window.configure(bg=BG_COLOR)
            progress_window.resizable(False, False)
            
            # Center the window
            progress_window.geometry("+%d+%d" % (
                progress_window.winfo_screenwidth()//2 - 200, 
                progress_window.winfo_screenheight()//2 - 100
            ))
            
            progress_label = tk.Label(progress_window, 
                text=f"AI is managing Day {self.current_day}...", 
                font=("Arial", 14), bg=BG_COLOR, fg=FG_COLOR)
            progress_label.pack(pady=20)
            
            action_label = tk.Label(progress_window, 
                text="Initializing...", 
                font=("Arial", 12), bg=BG_COLOR, fg=BORDER_COLOR)
            action_label.pack(pady=10)
            
            progress_window.update()
            
            # Record state before AI takeover
            initial_state = {
                'day': self.current_day,
                'survivors': len(self.get_all_survivors()),
                'food': self.total_food_storage,
                'stats': self.accumulated_stats.copy()
            }
            
            # Reset for new day (similar to clicking "Return to Field")
            if hasattr(self.scorekeeper, 'van_list'):
                self.scorekeeper.van_list.clear()
            if hasattr(self.scorekeeper, 'remaining_time'):
                self.scorekeeper.remaining_time = shift_length
            
            # Get initial observation
            obs = ai_env._get_observation()
            action_count = 0
            decisions = []
            
            # Run AI for one complete day
            while True:
                action, _states = model.predict(obs, deterministic=True)
                obs, reward, terminated, _, info = ai_env.step(action)
                
                action_count += 1
                action_name = info.get('action', 'unknown')
                decisions.append(action_name)
                
                # Update progress
                if action_name in ['save', 'skip', 'squish']:
                    action_label.config(text=f"Action {action_count}: {action_name.upper()}")
                    progress_window.update()
                
                # Day ends with scram or time up
                if action_name in ['scram', 'time_up'] or terminated:
                    action_label.config(text="Completing day management...")
                    progress_window.update()
                    break
            
            # Record final state
            final_state = {
                'day': self.current_day,
                'survivors': len(self.get_all_survivors()),
                'food': self.total_food_storage,
                'stats': self.accumulated_stats.copy()
            }
            
            # Close progress window
            progress_window.destroy()
            
            # Show results
            self.show_ai_results(initial_state, final_state, decisions, action_count)
            
            # Refresh all displays
            self.refresh_all_displays()
            
        except Exception as e:
            import tkinter.messagebox as messagebox
            messagebox.showerror("AI Takeover Error", 
                f"An error occurred during AI takeover:\n\n{str(e)}\n\n"
                "The game state has been preserved.")
            print(f"AI Takeover Error: {e}")
    
    def show_ai_results(self, initial_state, final_state, decisions, action_count):
        """Show the results of the AI takeover"""
        import tkinter.messagebox as messagebox
        
        # Calculate changes
        survivor_change = final_state['survivors'] - initial_state['survivors']
        food_change = final_state['food'] - initial_state['food']
        day_change = final_state['day'] - initial_state['day']
        
        # Count decision types
        saves = decisions.count('save')
        skips = decisions.count('skip')
        squishes = decisions.count('squish')
        
        result_text = f"AI TAKEOVER COMPLETE\n\n"
        result_text += f"Day {initial_state['day']} → Day {final_state['day']}\n\n"
        result_text += f"DECISIONS MADE ({action_count} total):\n"
        result_text += f"• Saved: {saves} survivors\n"
        result_text += f"• Skipped: {skips} encounters\n"
        result_text += f"• Eliminated: {squishes} threats\n\n"
        result_text += f"COLONY CHANGES:\n"
        result_text += f"• Survivors: {initial_state['survivors']} → {final_state['survivors']} "
        result_text += f"({'+' if survivor_change >= 0 else ''}{survivor_change})\n"
        result_text += f"• Food: {initial_state['food']} → {final_state['food']} "
        result_text += f"({'+' if food_change >= 0 else ''}{food_change})\n\n"
        
        # Show stat changes
        result_text += "STAT CHANGES:\n"
        for stat, initial_val in initial_state['stats'].items():
            final_val = final_state['stats'][stat]
            change = final_val - initial_val
            if change != 0:
                result_text += f"• {stat}: {initial_val} → {final_val} ({'+' if change >= 0 else ''}{change})\n"
        
        messagebox.showinfo("AI Takeover Results", result_text)
        '''
    
    def auto_assign_idle_roles(self):
        if getattr(self, '_auto_assign_disabled', False):
            messagebox.showwarning("Auto Assign Disabled", "@̷͙̪͓͔̘̝̰̖̆̀̀͒͐͐̍̂̂̇͘#̶̖͉̘̥̦͔̞̲͙̞́͜$̷̡̼̊̒͝%̵̧̢̧̡̹̫̙͇͖̣̗͑́̔̕^̷̢͎̦͎̝͓̣̺́&̵̦̲̄̐̈́̊̏̿̈́͌͗̀̿̕̚*̴͎̪̯̫͔͉̈͆͋͋̀(̶̢̩͓͖̲̾̿́̓̄͋́̿̄̕͝)̴̡̬͎̱̳̙̠̥̪͔̺̭̭̖̔̽̊(̷̨̡̣̤̰̟̿́̉̈́͆̇͐̈́̇̀̎̅͜ͅ*̴̢̨̰͕̫͖̋͝&̵̢̻̰͇̲͇̘̟̩͍̪͆͌͑̓̈͆͌̌͘ͅ^̸̺̳̭̬̪̞̅̑̂̃͑̾̔̀͐̈̚͠%̶̨̢͖̥͖̭͙͈̪̝͍̈́̈́́̇̌̈́̋͐̏̃̄̓͜͠͝͠$̸̹̩̠̬̼̳͙̬͋́̍̍̐́̒͗̎͘͝#̴̨͚̜̭̥̥̙̮́̏̅̉̈́͜@̵̮̤̭̹̺͙̗̬̬͓̗͈̭͕̥̈́͐̓͑̓͌̈̒̔́͘#̶͔̼̫̼̞̠̫͓̎́̑͘$̶̳̈́̅̿͆̃͗̔́͑́̉%̷̣̮̩̩͈̮͍̱̟̞͐́̎͂̑̏̈́̂͗̕͘͝^̴͕̟̟͇̱͇̓̏̋̐&̸̧͙̰͚̭͎̱̹̘̥̣͎̲͉̎͐̓̈́̿̾͌̕͜͠*̴̥̦̜͚̹͈͇͖̞̖̖̠͚͕̌͐̀̿͌͐̄͜@̵̢̨̛̮̖͕̠͔̹̫͖̲̊̈́̄̓̍́̿̓͌̌̇̾͘͝#̴̧͖̲̪͗̋͗$̴̳̱̩͂̋̄͒̏͝%̴͚̱̝̳̞̻̦̯̅͌̍̚͜ͅ^̸̘͍͍̎́̓͂̾̀̕̚͜&̷̢̢̱͎̻̼͊̆́͊͌̐͛͑̃̕*̴̙͕̣̥͇̠̙̫̞̺̽͠(̷̧̩̺̼̻̪̮͖̻̺̭̞́͛͂͝ͅ)̵͖̭̬̳̹̗̑̆͐̌͐̏̉͂̈͘͝͝(̵̡̧͈̣͕̱͕̘̖̫̻͔̝̩̈͜*̶̧̢̥̺̲̼̪̱̫̹͍̪͛̉́̊̎̉͌̐̚̚̚͜͝&̶̧̳͈̼̍̇̂͛͐̍̈́͐̑͛̑̈̕^̴͙͚̗͉̻̙͌͜͝%̷̧͓̬̲͙͚̘͓̩̊$̶̨̥̰̹͕͚̩̻̯̤̳̱͈̹̦̈́͊̈́̔#̵̡̥̥̺͍͚̳̥̥͓̱͈̤͑̽́͋̅͑@̵̨̰̹̫̠͑͋͋̋̀̇̕͠#̸̛̥͕̫̣͖͓͎͎͋͆̏͊̇̈̒͋͐̈͒͜$̸̹͉̠͔̮̉́̚%̶̛̹̳̘͖̜̠̙̒̈́͂̏̎̊̌͜͝͝^̵̡͎̩̻̱͈͇̙̖̦̼͗̊͜&̶͚̮̅̀͂́̒́̑̀͂̈́̌̍̚͘͝*̶̨̛̛̣̦̫͉͎̰͔̟͊́̑͒͆@̷̛̱̦̥͍͙̯̱̩͕̗͓̙̩͌̈́̋͌̃́͒̔͋̇̽̒͝͝#̶̲̪̖̬̬͓̱̗̩̳̖̰̘̝͛͐̍͐̚̚͝ͅ$̴̨̛͖̙̿͌͛̀̿̎̔͛͝%̴̧̧̤̣̪͈̣̭̲̪̲̠̤̭̎̐̈́͆̊̓̅̌́̋̊́^̵̲͈̳̰̻̯̭͔̬͈̭͕̗͙̂̍͗̿̈́́́̆͠͝ͅ&̸̯̰͎͙͕̟͓̯͇͕̖̪͔̼̆͜*̸̮͍̗̱̙̬̔̇́́͝(̷̞͍̥̤͐͗̈́̔́̄͠)̴̡̳͔̲̹̞̞̫͆̾̑̈̾̈́̓̀͆̓̎̄̓̐͘(̸͖̱̳͍̮̘͓̫͉͖̪̲̬̟̂̃̋͌̈̈́̚*̶̢̨̰̬͈͖͇̯̯̥̬̖̠̐̅́̇̕͜&̵̢̡̛̺̮̮̜̼͎̮̦̻̫̏̉̀̈̌͛̈́̂͐͊͌͠^̸̠̟̣͖̎̒̀̾̐̄̃̀͂͊̒̏͜͝͝%̶̡̛̛̦͎̜͖̍̔̔̒͗̍́̓̅́̏$̵̦̤̦̯̣̟̀̄ͅ#̶̝͚́̀͌̉͝@̸̢̨̛̰̱̩̯̭̬̼̗̘̞̜̤̬̓̈̍̿͒̓͠#̶̩̖̼͎̱͓͕̪̠̙͇̻̓̔̌͘͜$̵̢̨̺̖͙̰̝̯͉̞̜̟̱͍̻̈̉̀͊̿͌͒̂͆͘̚%̶̡̧͍̝͇̥̪̟̜̗͔̮̾̿̈^̷̬̳̱̳͉̟̱̠̞̏̇̔̑̀̒̐͋̔́̍̈́̈́͠ͅ&̴̨̫̬͇̙̜̻͙̑̈́̂̌͜͜͝*̵̧̛͔̫̀̔͗͐͆͠@̴̛̯̗̈́͋͒͒̀͑͒̓͋̚͘͝#̷̮͇̄͝ͅ$̵̱̫̞̣̬̜͇̰̲͓̦̗͆̇̽̽̎̿̈́%̵̧̦̝̹̠̼͕̺̮̻̙͈̘͈̀̒̅̈̔̒͛̓̂̈́̿̿͝͝^̴̟͉̺͔̻̭̹̹̹̑͒͊̒͗̓̕͠͝&̵̝̳̱͍̥͎̦̼̦̟̞̬̘͉̈́̈́̈́̆͐̏͛̄͐̐̄͂*̴̡̤̭̗̝̦̺̠͚̞͕̞̪̲̎̈́̓͐̔͂͒̀̍͑̚̕͝ͅ(̷̲̜͉̜̮̣̰̠͎̟̇̓̋̃́́͋̀͐̀͘͠)̷̢̙̺̟̗͍̘́̑(̸̨̛̭͉̹̲̝͔̤̇́͆͌͆͗̀̓̌̀̉̄̚͝*̶̢͙̝̫̤͕̳̼̥̫̰̇̇̈͐̆̓͊&̵̞͚̾̈́̍̊͠͝^̸̦͉̩̤̲̈́͜%̷̧̺̩͕͖͕̣̫̖̙̇͌$̸̢̱̪͓̩̭͇̻̠͔̐̋͌͜ͅ#̴͙̘̹̰͉͔̩͍̫̦͇̫͇̹̣̃̿́͌̓̒̈́̀̃@̸̡̟̹̬̳̳̫̳̻͍͇͆#̸̠̰̏̊͐͘͝$̵̟̟͙͋̔̀̈̆̓͛̑̈͘%̵̛͔̤̬̹̪̫̠̯͕̇̅͆́̎̋͗͊̈́̏̂͊̚͜͝^̵̠͍̬̲͈̹̥̖͔͝&̷̼͉̬̭̗̗͎̺̦͍̻̘͎̾͂̉̎̋̿͜*̶̟͓̬̱͓̟̘̮̠͊̀̋̀̈́̈́̈́͑̉̌̍͐͆̾̚@̵̲̭̜͈̫̫̹͚̬̋̆̀#̵̨̝̖̳̽̒͆̓̇̊̒͑̓̈́̈́̀́̕͘ͅ$̵̧͇̙̝̦̬̻̮͎͔̗͕͑̑͛͋͌̊͠͝%̸̬̩͈̞͂̅̔͛̆̓̋̓͌̕^̵̡̘̠͍̪̜͉͍͖͍̗͒&̴̞̹̙͎͓̫̳̱̮̥̖̟̜̻̑̋*̷̥̻̎͂̔̂̈͑̇̓̑̐͒̋̀͝(̸̛̘̜͍͓̇̀͊͗̆̌͆̒͛͂̀̈́͊̚)̸̡̫̱̫̰̱͙͇̠̣͓̠̯̺̹͆͗̒(̵̧̛̠̜̙̜͌̒̀̽̌͗͗͝*̶͚̥̭͓̳̙͍̳͇̯͆̀͑͆̋̕̕͝&̷̛̖̱̬̫̺̹̪̬̮̭͕͎̌̐̌̂̿̽̿́̆̎̃̅̈́ͅͅ^̴͇̝̳̠͑͑́̉̊̊̍%̶̡͆̇$̷̮̯̫͔̞̠͉̮̗̹͔̪̩͎͊̑͘͝͝#̴̢̭͓̠̲̫̼̪̬͕͐̂͝ͅ@̸̡̧̧̭̙̲̰̟̪͕͗̽̾͘ͅ#̴̡̩̭̫̭̞̭͓̻̹̞̻̋͆̽͆͆̈́͆̓̽̈̚̕͜$̷̧̛̼̤̯͚̹̮̯̈́̏͋̓̈̄̓̃͒̔̉͆̀͜͝ͅ%̸̼̱̤̱̦͍̥̑ͅ^̵̩̠͙͚̌̀̔̑̎͑̋͜͠͝&̷͖͎̲̝̑*̴̨̰̮̉͋̃̎̄̉͛̆͝@̷̢̧̝͈̰͍̹͉̌̾͂͛̓͑̏̾̓̅̉͊̈́̎͝#̷̢̛͇͔̺̙̰͓̅͆͋̋̓̉̑͝͠͝$̷̛̣͖̭̻͖̤̞̞̜́̐͗̃̒̈̈͜͠%̴̢̢̛̰̫̼̳̬̍̃̏̽̚^̵̧͓̦̺͇̯͙̐̈́̀͛̌̃̌̋̈́͋̍̾͘͠&̴̗͑̄*̸̙͓̈́̊̇̄̌̇̏͋̌̇͘(̶̨̢̢̛̣̳̪̞͖̼̪̝̯̬͖́̀͊̾͜)̸͖͉͇͙͕͙̭͔͕͇͇͇͕̒́̊͗̒̓̔̿̽̕͝͠(̶̟̜̠̳͗̇̓͆͒͆̀̚*̸̛̣̬͓͍̮͗̂̊̅̾́̓̆̄̽́̃͌̕&̴͕͈̖̟͉̩̥̱̹͎̹̮̖̺͂̅̒̑̊̎̆̎̾̚^̸̧̭͔͖̦͔͛̈́͒̑̉̎̍̔̈͗́́͜%̷͔̈̌͊͑̈́̌̾͘$̵̛̛̗̘̫͑͒̔̆́̃#̵̡̖̙̯͉͕̠͎͔̺͈̞͕̀̓̂̒̅̓͐͗͆̈́̐̓͋̕͝@̶̢̯̘̰̙̖̘͕͛̉̿́̄#̷̠̀̉̀̏̊͘͘͜$̶̢̨͇̗̝̯̥͙͍͕͈̺͈̩͖̽͗̓͆̏̃̈́̌͘̚%̵̛̘̖͈̥͎̯̫̣̞̙̲̤̑̈́̈́̋̍̊͋͊̎̕^̴̟͍̈̅̔̓͆&̵̨̞̰̤͖̮̭͓͔͖̦̠͊̓̀̀͌ͅ*̶̧̢̛̛̺̰̥̩̐͑̓̂̆̍͆̈́͘͝͝@̴̻̮̪͉̗̭͇̗̪̿̒̍́#̶̘̬̤̫̋̅͋̐̉͒̎͂̕͝$̴̢̜͍̣̰̋͒̆̒̔͘%̵̣͎̀͒͛̇́̊͗̊̆̍͋̀̈͐̀͜^̷͚̘̽̈́̒̂͠&̵̨̨̡̫͉͈̝̫̈͂̊̇̊̆̂̄́̎͂*̴͚̳͎̗̈́́̆̄̎̉̄͊͛͛͑̊͜(̸̳̜̼͔̪̫̭̰͑̍̾͌)̴̨̝̙͔͍̹̫̪̱̱̳̲̏͒̉̿͆̚͝(̵̢̢̨͍̫̱̮̳̤̫͂̓̈̅̓͋̍͐̓͒̍̀͆̆*̸̨̠͎̇̂͋͐̈́̐̎̋̐͆̚͝&̷̛̛̝͓͕͒̏̐̍͑̍͌̂͌̑̄^̷̨̡̛̠͚̼̜̥̱̹̖̪̗̗̏̌́̊̈́̃̉̏͊̃͆̚̚͘͜%̷̢̨͓̞͎̲̦͔͑̀̎ͅ$̸̧̻̹̫͂̒̈́͊̊̑̈́̓͋̆́̅́͝͠#̷̡̢̱̺̜͕̪̫̮̟̜̺̮̊͛́͜ͅ@̷͔̦̻̿̈́͒̃̓̉͗͋͠#̵̛̛̛̰̮̩̹̠̹̳̮̖̬̱̺͕̰̆̀̄͋̀͆̈́͐͊͘͝$̸̛̭̙̠̤͈̹̙͕͓̀̃́̉̌̽͑̿̿%̸͇͉̱̮͍͈̤͚̬͇̩̰̦̀̐̚͜ͅ^̷̡͎̼͚̘̫̭̙͓̠̜͉̗̮̈́̊͆̈́̌̿̑̂̈́̀̊̊̕&̴̛̲͇̱͎̳͚̱̊͛̈́̓͐̐̈́͌̂́̊͝*̶̻̳̝̝̯̻̺̔͗͜@̵̧̱͚̜̝̗͓̳͇͉̺̪͙̎̑̓̅̍̀̆̒͘̚͘ͅ#̶̻͆̔̈́́̄̋͗̍̿͘$̷̡̠͙̥̪͈̩͓̠͔̝̂͂̀̃̇̓͌̈́̅̆̈́͐͜ͅ%̶̲̤͖̩͉͚͉͙̖̻̖̽̍̋̓̉̈́̿̾̓͘̚͝͝^̷̨̧̧̭̜̣̼̥̳̭̜̩̭͉̣̐̈́̈́͛́̕͝͝͝͝&̵̨̢̭̺̠͓̦̺͓̖͕̻͇̠̈́͋̈́̂ͅ*̷̨̛̘̼͚̦͚͚̈́̈́̄͛͐̋̒̆̍͋̕͝͝ͅ(̷̨̱̭͖̹̗̣̻̳̻̮͙̕͜͜ͅ)̴̗̫͚̬́̄̏̔͝(̸̭̖͇̝̱̤̯̦͔̥͇̃̔̉̓̋̈́̀̑̀͠ͅ*̴̢̛͎̠̹͕̯͓̠̿̐̐́͂̀̔͌̉̓̏͠ͅ&̷̨̙̘͎͓̱͕̞̣̗́̌̏̋ͅ^̵̨̪̰͌͛͌̊͑͒̌̏̊͆%̶̧̳͖͙͚̝̠͚͈͉͌̄̇̒̀̒̀̈́͒̄̕͜$̷̡̠̺̥̖̰͉̈́́̈̿̉̊́͋̇ͅ#̴̢̨̭͚͕̘̫͎̞͕͇̾̉͗̐̂͊͐͜@̴̡̠͎̳̮̼͈̮̦̊#̵̝̲̭̻̿͜$̴͔͇̭̻͕̯͇̫̭̲̉́̏͗͆̀̃͑́̐̚̕͝ͅͅ%̸̲̤̖̞̈́̀̈́̍̌̃̚͠͠^̵̦̟̞̥̈́̐̈̏̆͑͊̑͜&̴̨͉̥̠̗̙̬̙͖͔̬̥̈́̀̋̎̓̓͂̇̕̚̚͠͠*̷̭̟̱̑͛͂͂̎@̴͈̗̰̹̫͖̗̳͖͍͚͎́͒̑̏́́͘͠͝#̴̨̦̗̗͙̦̜̹̲̣̤̙̊̅̄͆͐͑͋͘̕$̷̧̡͎͕̥̗̜͍̹͙̈́̏̀̒̇̌̈́̍̅͆͛̔̿͝%̷͔̫̬̗̩̦̥̮̹̎̊^̵̤͍̤͕̈́̒͂̔̉̽͒̎̏̎̊̑̓ͅ&̶̭̦̟̮͇̳̟̌̋̀̒̽̄̆̋́͜*̷̟̰̜͕̭̤͔͎̩͍͕̜͚͍̻̅(̷̡̳͎͉̭͚̬̀̑͋͒̎͊̒̎̽́́́)̸̡̞͇̻̼͉̭͉̼̹̠͓͑͛̊̈́̄͗͜͝͝(̸̪̥̮͉̖̻̟̞̺̭̱̻̜̌̉̌͊̿̚*̶̢̢̣̳̲͔͎̺͕̭̙̱̦͚͊͐̑̏̇&̶̡̦͕̜̗͉̟͖͎̩͎͆̇͆͐̇́̃̿̌͝ͅ^̷̦͎̍̓̂́͛͛̆̎͂̽̈́͝͝͝%̴̢̧̣̝̘̩̻̠̗͍̖̀̒͋̓́̏̊͘͘͝͝$̷̧̡̫͎̖͇͋̇̿̀̋͗̍̌̒͛͗́ͅ#̶̡̥͇͔̝̝̹͑̍̐̎ͅ@̶̞͎̘̼͖́͛̋̈͗̏̀̏̋̽̔̃̚#̷͎̥̖̲̦͎̯͆$̵͖͎͓̖͉̩͑͆̊̑͂͗̓̆̌̈́͆̒̋͠%̸̳̹̫̈͛͝^̸͍̟̠̙͇̗͙̳̥̥̰̥̱̦̩̐&̸̡̡͎͕̩̯̗͙͒̒̐̔̂͜*̶̨̨̟͖̭̗͉̎̃̒@̵̧̛̯̥̦͓̙͍̼̳͇͔̻̜̉͗͑̋̀͑̀͌̚͜#̴̧͚͚̤̫̭͔͙͕̠̪̎͐͛̒̌̓̌͊͑̀̃̉̕$̶͚̗̳̳̼̥̲̼́̊̀͛͝%̷̡̗̠͔͙͓̜̤̺̈́^̸̳̯͇̣̪̺͇̦̬̫̠̤͖̮̄̈́̀̃̍̋̍̾̍͗̕̚&̶̨̧͕̭̯̰̊*̸̨̜̜̤̖̝͚̳̼̋̚(̸̡̧̛͖̤̯̩̟̖͍̖̰͎̬͎̜̀̀͊̏͂̈́̀̈́̈́̚)̵͔͈̙̬͐͌̓̀͗́̈͆̉͘̚̕͜͠(̸̛̘̬̰͕͓͙̬͛̏̏̚͝*̸̨̧̖̟̦͉̯̥͙͓̦͚̦̹̗̿̉̉̈́̈́̔͆̌̂̅́̋̕̚͠&̵̨̧̗͔̤́̈́͠ͅ^̸͔̩͉̮͌̔̆́͒͛%̶̢̨̮̤̰̬̥̤̋̀̃̓̂̊͒́̃͘͝$̷̛͕̭̠́̊̅̈́̿̌͆̊͑͒͝͝͠#̶̧̲̮͂̉̾̇̕͘@̶̭̻̫̮͎̭̻͖͎̾̓̇͆̉͂̔̓͑̽̑͋#̶̳̪͖̘̜͇͚͈̈́̈́̓͒͌͘$̷̧̧̙͉̤͖̠̫̣̼̻̊̆̀͜%̸͎̜̤̯̙̭̻̬̓̍͊̄͆͂̐́͆͝^̷̩̫͉̞̀̈͆̿͑̆͆́̉͌̓͒͘͠&̶̳̘̭̙͚̫͓̗͓͇̦͗̎̏̐̒̃̂́͜͜͝͠ͅͅ*̵̡̡̘̻̮͎̯̤̖͕͕͇̈͑̑̿̓̇̂̕@̶̗͌̔̔͆̄͘͝ͅ#̶̢̗̝̻͙͚̥̪͓̐̒̉$̴̡̨̫͔͍͈͎̱̰͎̘́̈́̓̀͝%̴̡̦̻͖͔̥̦̞̹̳͕͝^̵̛͎̜̦̤̗͉̺̫͆̍͑̐̊͆͐̆̈́͘̚͝&̶̨͈̞̺̻̯̼̯̝̰͎̞̳̺͒͐̂̈́̄̓̃̈́͘*̵͍͉̜̔̍̈́̅͒͋́͆ͅ(̵̫͖̖͍̰̲̗́̌́͗͒͗͐̚͜͜͠͝)̴̧̗̼̥̱̗͋̽̈́̆̔̿͆̔̚͝͝(̷̮̳͎̻͍͍̏̉͗̂̔̓́*̶̡̝͚̼̱̙̱̩̖̈́͊͂̔̈́̀̋̽̒̔̈́͆̄̚&̴̟̈́̾̿̄͊̆͛̾͐̋̔̽̚͘^̴̧͖̗̙̞̟̝̘͚̼̟̘̭͆%̵͚̩̗͓̱͚͙͗͑̾̚$̷̢̞̮͖̤̳̻̼̘̓̓͌͗́̈́͑̏́̎̕̚̚͜͝#̶̛̙̟̟̓̓̿̌̍̊@̷̨̣͉̯̙̱̬̘̜̭̅̇̾͗́̊̏̓͆̚̕ͅ#̴̱͉̝͙͎̭͎͙̣̣̥̱̽̊̅̒͛́ͅ$̷̙̻͙̺̙̎̀̿̈́͊̀̿̎̈͠%̵̢̺̮͍̳͗̔̾̆̇̐̿̐̈́̉́^̸̨̢̠͈̗̠̓͌̀͆̀̕&̸̢̙̠͓̞͚͖̝̹̱̀͆͊̐͜*̵̧̛̰̳͗̂́̀̃̒̈͂̚@̶̯̻̥̜͔̥̰͎̣̪̱̳̙͔̈̈̚͠#̴̱̫͖̟͈̅̇$̸̛͈̯̗̜̌̌̈́̋͌̄͒͌̈́́̈́%̵̛̣̯͚̺̱̈͒͆̈̾̋̀͝^̸̹̜̙̬̤̻̯͛̎͗&̴̢̛͛̃̌̋͐͂̓͂̃͌̀͝͝*̵̖͙̪͕̙̟̦̬͍̋̍͋͋̋̍̍̐̓̓́͐̿͒̄(̸̛͇̟̲̞͓̲̅̔̈́̓͛)̸͍͔͑̋͆̔͌(̵̬͍̈́̏͆̉̆̄͆͌̍͆̈̚̚͘*̸̛͓͚̣̮͙̞̭͚́͊̽͝&̴̡̣͔̬͙̱͇̣͑͋͊̔͂͜^̷̥̫̭̬̲͉̫͂%̴̡̧̹͕̟̖̘̞͓̍̈́̓̉̔͆͌̓̕$̶̨̤͉̺͉̮̯̜̈͛͗͒͆̊̕͝#̸̘͍̖̃̂̽͌͛͠@̷̧̡̨̦͎͚̜͎͉̥̳̥̹̠̋̿̓̐̐̄̉͌̇́͑#̶̥̼̣͔̎̔̋͛̂͊̈́$̴͇͎̥͖̖̩̥̭͍̿̔̉̀̈̑́̓%̴̞̦̜̱̿̀̈́̀͐͋́͑͌͘ͅ^̸̡̡̢̨͈̩͖̳̮̑͑̽̄̋͝͝͠͝&̴̪̬͓̹͔̇̔͛͠*̸̨̡̢̹̮͇͚̓̽@̴̡̢͙̩̳̹̻̝̻͙̳͇͍̑͐͐͐̽̾͑̑͠#̸̨̼̙̰̼̫̳̖̥̘̃̿̓͒̇͆̆̈́̕$̷̧͓͔̼̮̙̩̰̞͓̤̮̈́̈́̓́́̀̌̏͆̐̕͜͝%̸̧̡̤̗̼̘̻̦̜̰̻̈́͌̋̊^̵̼̦̠̱̅̈́̆̀̑̍͑̑̈́̓̒̏̕̕̚&̶͕͎̳̙̲̗̮̣̞̜̝͕̲̐̓͘ͅ*̶̜̫͈̦̐͒̓(̴̨̬͓̩̺͉͖̰͈́̈́̈̎̊̉̑͌̈́͛͂͛̒̕͝)̶̨̛̲̦̻̼͈̜̖͜ͅ(̸̧̩̣̻͙͎̮̩͍͇̣̰̈́̃͜ͅ*̷̛̬̙̞̤̙̹̗̖͍̹̺̠͐̈̆̔̓̓͘̚ͅ&̴̔̎̊̾̒͊̀̔́͌͑̓́͜͝^̶̡̧̢͕̻̘̭̭̩̰́́͛̓̚͜%̴̰͉̯̟̰̗̙͉̺̙͆̉̈́̓̏̓͊̃̓̀̈́͑͘̚$̶̢̨̩̻͔̣̬͚͕͔̖͇̓̌̕#̵̨̩̠̞͖̒@̵̧͑̿͝#̴̨̡̞̟̖̺͚̭̭̗̳͓͚̪̰̽̉$̷̢̛̛͖̯̣̤͎͍̹͓̱̜̰̝̃̉̄̍̆͐͐̓̀̌̏̓̚%̷̩͎̣̮̲̪͙̩̦̠͖͍̌͊͂͌̂̎̈̂̄̐́̊͐͝^̵̡̛͎̱̩͖̲̪̼̱͖̞͚̏̍̀̀͗̆͗̿̓̂̚&̶̨̠͇̭̳̰͈̱̗̣̹̖̂̊͐͊͑̂͂͆̑͊̂̇͜*̸̗̣͚͑̂͆̎́̒͗̄̿̍@̸̩̮̙̹͈̤̖͖̈́͗͊͜#̷͕͚̹͚̤̬̖̰͕͔̙͚͘ͅ$̶̢̪̼͇̉́̉̾͐̇̕͜%̴̧̛̣͍͓̝͔̅̊̋̂̇́́͊͗^̴̳͍͗&̸̨̡̺̥̠̰̦̹̬̝̺̱̟͆͛́̀̒͌̆́͘̕͝*̷̜͚̪̣̗̻͓̬̥̩̠͈̦̖̟̏͑̈́͐̂̂͋̅(̷͔͇̱͉̰̲̟͓̪̟̫͓́͑̉̇́͜)̴̛̼̙͋̍̊͠(̷̢̛̻̟̥̥͈͇͈͙̘̹̞̲͈̍̉͑͋̃͂̿̐̍́̎͘͝*̵̫͕͈̓̌̀́̓̔̿͘͝͠&̶͓̻͇͎̦̟̓͆͠͝^̷̨̛̻̎̚ͅ%̶͇̭̜͔̜͖̪̓$̷̝͓͕̿̃͋͑̓͆͛̍̈́͛̿͋̒#̸̧̧̛̺̙̫̽̈̾͛̚͝͠@̸̨̨̡̳̘͇̥̄́̉#̸̛̩̘́̓̉̿̎̃̓̋̔͌̀͂͝$̴̨̺̈́%̶͓̹̝͙̩̟̱͚̦̗̳̗͎̹̯̀̌̏͐͑̆̀̑̍̇͒͒^̴̝͈̭͖͎̅̃͠͠&̸͇̠̲̹͎̹̜̪̜͙̒̾͊ͅ*̴̺̩̉̉͊̈́̄͂̿͘̕̚͜͝@̵̞̙̼͔̪̰̫̫͕͖̗͖͋#̵̢͚͖̔͑̇̂̑̑̕$̵̗͎̳͓̽͑͑̐̏̓̾̈%̶͎̭̦̞͎̰̯̪͋^̵͖͗̂͂̈́͗̕̚͠&̸̦͐̀̈́̕͠*̸̡̛͍̖̱̱̮̀̉͒͌̌̾̉̂̚̚͘͘͜͠(̸͇̰̳̘̹̝̟̲̻̠̫̇̋̊̈͑͜)̴̗̮̞̟̰͙̲͌̏͋͐(̴̢̭͎̻͎͕̥̾̕͜*̸̢̪̠͎͙̺̖̳̩̗͎̹͂͋͛̀͜͜&̵̧̈́̍͆͘͝^̵̞̹̝̌͋̂̈%̸̜͚͕̐$̶̨͚̰̺̜̼̗͓͔͍̑̋̿#̸̗̠̝̳̬̭̭͍̱̓͋̄̿ͅ@̷̖̘͓͊̈́͗̏̿̒̀͐͊̈́͋̄́͐̚#̴̺͎͇͙͔̒̓̈́̏͘$̵̝͕̺̌%̶̩̠̤̺̯͕̝̻̥̔͋̑͌^̴̨̡̠͚͇̞̱̺̜̯̲̤̉̌̎͂̕͜͝͠&̵͔͉̼̼̲̘̣̋́̊̍̈̕͝*̵̛̝̳̻̦͍͚̮̮̮̟̣̼͇̗̑̀͘͜͝͠@̸̧̨͍̣̯͍͍̪̳̖̭̞̹̬̉̿#̷̙͔̯͖̳͉̜̘̀̆̓̂$̸̡̧͇̙̝̳̜̭̬̳̤̲̫̎͌͂͗͋͘̕̚͝ͅ%̸̨̱̯͖̺͂̈̾̈́́͊͗̓̃̿̀̃̚^̸͓̒͋̋͑̕ͅ&̶̢̡̘͓̳͕̱̞̃̎̆̈́̇̈͒̄̿̇͒̔͜͠*̶̡̛̗̝̦͙̏̀͐͛́̋̈́̎͂̈́̋̇̕͜(̸̩̠͒̋́̿̄͒̀͝͠)̸̨͉̜̱͕̞̳̭͌̀̍͐̇̂̾̀̕͝͠(̵̢͉̱̠͖̬͖̩̘̙̞͕̯̩͒͆̚*̵̪͛̄̃̚͝&̵̢̡̗͇̣̝̙̱͌͌ͅ^̴̨̧͓̖͖̪̱̱͍͇̯̺̜̐͌%̸̭̪͈̲̀̄̂̈́͂̿̎͒̓̓͝$̶̪̗̊̈̀͒͐̈́#̶̛̙͉͉̘͕̱̣̼̜̱̤̯̯̞̍̆͒͊̐̈́͊̽̔́̚̚͝@̴̥̩̦̭͖̼͓̖̹̾̒̾͗̅̈́́̽͒̒͂̾̿͠#̵̛̜̈́̈́̃́̈́͘͝͝$̶̡̭̰͈̯̻̫̖͍̲̐͒̒̑̓ͅ%̶̡̦̩̤̺̜̮͙̖̺̬͖̑͛̾͒̈́̄̓̄̊́̓̀̕͝͝^̶̺̮̺̣̼̞͗̊͊̄̔͐̏͠&̴̮̅͊͋̅̄̈́̊̾͛͗͛͂̚*̷̯̗̟͈͎́́̀")
            return
            
        profession_to_job = {
            'Doctor': 'Hospital',
            'Therapist': 'Clown School', 
            'Farmer': 'Farm',
            'Technician': 'Engineering Lab',
            'Officer': 'Defense',
            'Fireman': 'Hospital',  # Medical focus
            'Performer': 'Clown School',  # Morale focus
            'Scientist': 'Engineering Lab',  # Technology focus
            'Repairman': 'Engineering Lab',  # Technology focus
            'Boxer': 'Defense'  # Defense focus
        }
        assigned_count = 0
        all_survivors = self.get_all_survivors()
        for survivor in all_survivors:
            if survivor.position == "Idle":
                stats = {
                    'medicine': getattr(survivor, 'medicine', 0),
                    'morale': getattr(survivor, 'morale', 0),
                    'agriculture': getattr(survivor, 'agriculture', 0),
                    'technology': getattr(survivor, 'technology', 0),
                    'defense': getattr(survivor, 'defense', 0)
                }
                stat_to_job = {
                    'medicine': 'Hospital',
                    'morale': 'Clown School',
                    'agriculture': 'Farm',
                    'technology': 'Engineering Lab',
                    'defense': 'Defense'
                }
                highest_stat = max(stats, key=stats.get)
                survivor.position = stat_to_job[highest_stat]
                assigned_count += 1
        if self.management_frame:
            if assigned_count > 0:
                self.create_survivor_action_widgets()
                self.update_base_stats()
                self.refresh_event_probability_display()
                self.update_colony_gains()
                messagebox.showinfo("Auto Assign", f"Assigned {assigned_count} idle survivors to jobs based on their highest stats!")
            else:
                self.refresh_event_probability_display()
                self.update_colony_gains()
                messagebox.showinfo("Auto Assign", "No idle survivors to assign!")
    
    def kick_survivor(self, survivor):
        result = messagebox.askyesno("Kick Survivor", f"Are you sure you want to kick {survivor.name} out of the base? This action cannot be undone!")
        if result:
            if hasattr(self, 'scorekeeper') and survivor in self.scorekeeper.van_list:
                self.scorekeeper.van_list.remove(survivor)
            elif survivor in survivor_list:
                survivor_list.remove(survivor)
            self.morale -= 5
            if self.morale < 0:
                self.morale = 0
            if hasattr(self, 'morale_label'):

                self.morale_label.config(text=str(self.morale))
            messagebox.showinfo("Survivor Kicked", f"{survivor.name} has been kicked out of the base. Morale dropped by 5!")
            self.create_survivor_action_widgets()
            self.update_survivor_dropdown()
            self.update_base_stats()
            self.update_colony_gains()
            self.survivor_count_label.config(text=str(len(survivor_list)))
    
    def show_stats_page(self):
        if hasattr(self, 'survivor_actions_frame') and self.survivor_actions_frame:
            self.survivor_actions_frame.pack_forget()
        if hasattr(self, 'skill_tree_frame') and self.skill_tree_frame:
            self.skill_tree_frame.pack_forget()
        if hasattr(self, 'stats_page_frame') and self.stats_page_frame:
            self.stats_page_frame.pack(fill="both", expand=True)
        if hasattr(self, 'prob_side_frame') and self.prob_side_frame:
            self.prob_side_frame.pack(fill="both", expand=True, side="left")
    
    def show_skill_tree_page(self):
        if hasattr(self, 'survivor_actions_frame') and self.survivor_actions_frame:
            self.survivor_actions_frame.pack_forget()
        if hasattr(self, 'stats_page_frame') and self.stats_page_frame:
            self.stats_page_frame.pack_forget()
        if hasattr(self, 'skill_tree_frame') and self.skill_tree_frame:
            self.skill_tree_frame.pack(fill="both", expand=True)
        if hasattr(self, 'prob_side_frame') and self.prob_side_frame:
            self.prob_side_frame.pack_forget()
        self.update_skill_tree_display()
    
    def show_survivor_actions_page(self):
        if hasattr(self, 'stats_page_frame') and self.stats_page_frame:
            self.stats_page_frame.pack_forget()
        if hasattr(self, 'skill_tree_frame') and self.skill_tree_frame:
            self.skill_tree_frame.pack_forget()
        if hasattr(self, 'survivor_actions_frame') and self.survivor_actions_frame:
            self.survivor_actions_frame.pack(fill="both", expand=True)
        if hasattr(self, 'prob_side_frame') and self.prob_side_frame:
            self.prob_side_frame.pack_forget()
        self.create_survivor_action_widgets()  # Refresh when showing
    
    def simulate_checkpoint(self):
        """Simulate reaching a checkpoint for testing"""
        self.checkpoint_count += 1
        self.technology_bar += 5
        self.checkpoint_label.config(text=str(self.checkpoint_count))
        self.tech_bar_label.config(text=str(self.technology_bar))
        self.update_skill_tree_display()
        messagebox.showinfo("Checkpoint", f"Checkpoint reached! Technology bar increased to {self.technology_bar}")
    
    def test_add_stats(self):
        for stat in self.accumulated_stats.keys():
            self.accumulated_stats[stat] += 3
        self.refresh_event_probability_display()
        self.update_skill_tree_display()
        messagebox.showinfo("Test Stats Added", "Added 3 points to all accumulated stats for testing!")
    
    def add_food(self):
        """Add food for testing"""
        self.total_food_storage = min(self.total_food_storage + 25, self.max_food_storage)
        self.food_label.config(text=f"{self.total_food_storage} / {self.max_food_storage}")
        messagebox.showinfo("Food Added", f"Food storage increased to {self.total_food_storage}")
    
    def advance_day(self):
        all_survivors = self.get_all_survivors()
        # Remove any survivor who is not fed, but first ask the player
        unfed_survivors = [s for s in all_survivors if not getattr(s, 'fed_today', False)]
        if unfed_survivors:
            names = ', '.join(s.name for s in unfed_survivors)
            proceed = messagebox.askyesno("Unfed Survivors", f"The following survivors are unfed and will die: {names}\nDo you want to continue?")
            if not proceed:
                return False
            for s in unfed_survivors:
                if hasattr(self, 'scorekeeper') and s in self.scorekeeper.van_list:
                    self.scorekeeper.van_list.remove(s)
                elif s in survivor_list:
                    survivor_list.remove(s)
            messagebox.showinfo("Unfed Survivors", f"The following survivors died because they were not fed: {names}")
        # Reset fed_today and is_new_today for all survivors for the next day
        # Also remove new recruit protection after their first day
        for s in self.get_all_survivors():
            s.fed_today = False
            s.is_new_today = False
            if getattr(s, 'is_new_recruit', False):
                s.is_new_recruit = False
        food_needed = len(all_survivors) * self.food_cost_per_survivor
        survivors_fed = len(all_survivors)
        if self.total_food_storage < food_needed:
            running_food = self.total_food_storage
            survivors_fed = running_food // self.food_cost_per_survivor
            survivors_unfed = all_survivors[survivors_fed:]
            if survivors_unfed:
                proceed = True # Default to proceeding in non-UI mode
                if self.management_frame:
                    names = ', '.join(s.name for s in survivors_unfed)
                    proceed = messagebox.askyesno("Warning: Unfed Survivors", f"Not enough food! The following survivors will die if you continue: {names}. Proceed?")
                
                if not proceed:
                    return False
                for s in survivors_unfed:
                    if hasattr(self, 'scorekeeper') and s in self.scorekeeper.van_list:
                        self.scorekeeper.van_list.remove(s)
                    elif s in survivor_list:
                        survivor_list.remove(s)
                    self.morale -= 10
                    if self.morale < 0:
                        self.morale = 0
                    if hasattr(self, 'morale_label'):

                        self.morale_label.config(text=str(self.morale))
            self.total_food_storage -= survivors_fed * self.food_cost_per_survivor
        else:
            self.total_food_storage -= food_needed
        self.food_label.config(text=f"{self.total_food_storage} / {self.max_food_storage}")
        completed_day = self.current_day  # Store current day before incrementing for popup
        self.current_day += 1
        self.handle_events()
        morale_decrease = 2 * len(all_survivors)
        self.morale -= morale_decrease
        if self.morale > 100:
            self.morale = 100
        if self.morale < 0:
            self.morale = 0
        removed = 0
        while self.morale < 30 and len(survivor_list) > 0:
            leave_chance = max(1, 10 - int(self.morale / 10))
            if random.randint(1, 10) <= leave_chance:
                s = random.choice(survivor_list)
                survivor_list.remove(s)
                removed += 1
            else:
                break
        daily_gains = {
            "Medicine": sum(1 for s in survivor_list if s.position == "Hospital"),
            "Morale": sum(1 for s in survivor_list if s.position == "Clown School"),
            "Agriculture": sum(1 for s in survivor_list if s.position == "Farm"),
            "Technology": sum(1 for s in survivor_list if s.position == "Engineering Lab"),
            "Defense": sum(1 for s in survivor_list if s.position == "Defense")
        }
        for survivor in survivor_list:
            if survivor.position == "Hospital":
                daily_gains["Medicine"] += survivor.medicine
            elif survivor.position == "Clown School":
                daily_gains["Morale"] += survivor.morale
            elif survivor.position == "Farm":
                daily_gains["Agriculture"] += survivor.agriculture
            elif survivor.position == "Engineering Lab":
                daily_gains["Technology"] += survivor.technology
            elif survivor.position == "Defense":
                daily_gains["Defense"] += survivor.defense
        total_agriculture = sum(s.agriculture for s in survivor_list)
        food_gained = int(total_agriculture * self.food_per_agriculture)
        self.total_food_storage = min(self.total_food_storage + food_gained, self.max_food_storage)
        
        gain_text = []
        for stat, gain in daily_gains.items():
            if gain > 0:
                self.accumulated_stats[stat] += gain
                gain_text.append(f"{stat}: +{gain}")
        if self.management_frame: 
            self.day_label.config(text=str(self.current_day))
            for stat, value in self.accumulated_stats.items():
                self.accumulated_stat_labels[stat].config(text=str(value))
            self.update_skill_tree_display()
            if hasattr(self, 'morale_label'):

                self.morale_label.config(text=str(self.morale))
            if gain_text:
                messagebox.showinfo("Day Advanced", f"Day {self.current_day}\n\nDaily Gains:\n" + "\n".join(gain_text) + f"\n\nMorale: {self.morale}\nTotal accumulated stats updated!" + (f"\n{removed} survivors left due to low morale!" if removed else ""))
            else:
                messagebox.showinfo("Day Advanced", f"Day {self.current_day}\n\nNo workers assigned - no stat gains today!\nMorale: {self.morale}" + (f"\n{removed} survivors left due to low morale!" if removed else ""))
        self.day_label.config(text=str(self.current_day))
        for stat, value in self.accumulated_stats.items():
            self.accumulated_stat_labels[stat].config(text=str(value))
        self.update_skill_tree_display()
        if hasattr(self, 'morale_label'):

            self.morale_label.config(text=str(self.morale))
        if gain_text:
            messagebox.showinfo("Day Advanced", f"Day {completed_day}\n\nDaily Gains:\n" + "\n".join(gain_text) + f"\n\nMorale: {self.morale}\nTotal accumulated stats updated!" + (f"\n{removed} survivors left due to low morale!" if removed else ""))
        else:
            messagebox.showinfo("Day Advanced", f"Day {completed_day}\n\nNo workers assigned - no stat gains today!\nMorale: {self.morale}" + (f"\n{removed} survivors left due to low morale!" if removed else ""))

        # Data logging: Log daily/final stats
        if hasattr(self, 'scorekeeper') and self.scorekeeper:
            # Always log daily stats for all 7 days
            self.scorekeeper.log_daily_stats(self.accumulated_stats)
            # Additionally log final stats on day 7
            if completed_day == 7:
                self.scorekeeper.log_final_stats(self.accumulated_stats)
                
        return True
    
    def update_skill_tree_display(self):
        # Safe update - only update if skill widgets exist
        if hasattr(self, 'skill_widgets') and self.skill_widgets:
            for skill_id, widget in self.skill_widgets.items():
                skill = self.skill_tree[skill_id]
                requirements_met = all(self.accumulated_stats.get(stat, 0) >= req for stat, req in skill["requirements"].items())
                category = widget.get("category", "Medicine")
                base_color = widget.get("category_color", "#1a1a1a")
                
                # Check if skill should be hidden based on active filters
                should_hide = False
                if self.active_stat_filters:  # Only filter if there are active filters
                    skill_uses_active_stat = any(stat in skill["requirements"] for stat in self.active_stat_filters)
                    if not skill_uses_active_stat:
                        should_hide = True
                
                # Hide or show the skill based on filtering
                if should_hide:
                    widget["frame"].grid_remove()  # Hide the skill
                    continue
                else:
                    widget["frame"].grid()  # Show the skill
                
                if skill_id not in self.unlocked_skills and requirements_met:
                    self.checkpoint_count += 1
                    self.checkpoint_label.config(text=str(self.checkpoint_count))
                    self.unlocked_skills.add(skill_id)
                if skill_id in self.unlocked_skills or requirements_met:
                    # Unlocked: Brighter version of category color with bright border
                    if category == "Medicine":
                        unlocked_color = "#6a3030"  # even brighter blackish red
                    elif category == "Technology":
                        unlocked_color = "#6a6a30"  # even brighter blueish black
                    elif category == "Agriculture":
                        unlocked_color = "#306a30"  # even brighter blackish green
                    elif category == "Defense":
                        unlocked_color = "#6a306a"  # even brighter blackish magenta
                    elif category == "Morale":
                        unlocked_color = "#30306a"  # even brighter blackish yellow
                    elif category == "Combination":
                        unlocked_color = "#6a4030"  # brighter orange-brown
                    elif category == "Legendary":
                        unlocked_color = "#7a6a30"  # brighter golden yellow
                    elif category == "GOD":
                        unlocked_color = "#9a9a9a"  # brighter divine silver/white
                    else:
                        unlocked_color = "#333333"
                    
                    widget["status_label"].config(text="UNLOCKED", fg="#00ff00", font=("Segoe UI", 10, "bold"))
                    widget["frame"].config(bg=unlocked_color, relief="raised", highlightbackground="#00ff00")
                    widget["name_label"].config(bg=unlocked_color, fg="#ffffff")
                    
                    # Update all child labels to unlocked colors
                    for child in widget["frame"].winfo_children():
                        for grandchild in child.winfo_children():
                            if isinstance(grandchild, tk.Label) and grandchild != widget["status_label"] and grandchild != widget["name_label"]:
                                grandchild.config(bg=unlocked_color)
                                if "Requirements:" in grandchild.cget("text"):
                                    grandchild.config(fg="#ffffff")
                                elif "Benefit:" in grandchild.cget("text"):
                                    grandchild.config(fg="#ff4444")
                                else:
                                    grandchild.config(fg="#ffffff")
                else:
                    # Locked: Category-specific dark color with white text except benefits
                    widget["status_label"].config(text="LOCKED", fg="#ffffff", font=("Segoe UI", 10, "bold"))
                    widget["frame"].config(bg=base_color, relief="raised", highlightbackground="#333333")
                    widget["name_label"].config(bg=base_color, fg="#ffffff")
                    
                    # Update all child labels to locked colors
                    for child in widget["frame"].winfo_children():
                        for grandchild in child.winfo_children():
                            if isinstance(grandchild, tk.Label) and grandchild != widget["status_label"] and grandchild != widget["name_label"]:
                                grandchild.config(bg=base_color)
                                if "Requirements:" in grandchild.cget("text"):
                                    grandchild.config(fg="#ffffff")
                                elif "Benefit:" in grandchild.cget("text"):
                                    grandchild.config(fg="#ff4444")
                                else:
                                    grandchild.config(fg="#ffffff")

    def add_accumulated_stat(self, stat, amount):
        self.accumulated_stats[stat] = self.accumulated_stats.get(stat, 0) + amount
        if hasattr(self, 'accumulated_stat_labels') and stat in self.accumulated_stat_labels:
            self.accumulated_stat_labels[stat].config(text=str(self.accumulated_stats[stat]))
        self.update_skill_tree_display()
        self.check_and_apply_skill_benefits()
        self.refresh_event_probability_display()
        messagebox.showinfo("Stat Added", f"Added {amount} {stat}! Total: {self.accumulated_stats[stat]}")

    # Logic Functions    
    def update_survivor_dropdown(self):
        # Show: Name (Profession) - CurrentJob for all survivors
        all_survivors = self.get_all_survivors()
        self.survivor_names = [f"{s.name} ({getattr(s, 'profession', 'Unknown')}) - {s.position}" for s in all_survivors]
        if hasattr(self, 'survivor_dropdown') and self.survivor_dropdown:
            self.survivor_dropdown.config(values=self.survivor_names)
            if self.survivor_names:
                self.survivor_var.set(self.survivor_names[0])

    def assign_work(self):
        selected_survivor = self.survivor_var.get()
        selected_work = self.work_var.get()
        if not selected_survivor or not selected_work:
            messagebox.showwarning("Missing Selection", "Please select both a survivor and a work assignment.")
            return
        match = re.match(r"(.+?) \((.+?)\) - (.+)", selected_survivor)
        if not match:
            messagebox.showerror("Error", "Could not parse survivor selection.")
            return
        name, profession, _ = match.groups()
        for s in survivor_list:
            if s.name == name and getattr(s, 'profession', None) == profession:
                s.position = selected_work
                break
        self.update_survivor_dropdown()
        self.update_stats()
        self.update_base_stats()
        self.refresh_event_probability_display()
        self.update_colony_gains()
        messagebox.showinfo("Assignment", f"Assigned {name} ({profession}) to {selected_work}")

    def get_survivor_stats(self):
        all_survivors = self.get_all_survivors()
        return {
            "Total Survivors": len(all_survivors),
            "Engineering Lab": sum(1 for s in all_survivors if s.position == "Engineering Lab"),
            "Clowns": sum(1 for s in all_survivors if s.position == "Clown School"),
            "Farmers": sum(1 for s in all_survivors if s.position == "Farm"),
            "Hospital": sum(1 for s in all_survivors if s.position == "Hospital"),
            "Security": sum(1 for s in all_survivors if s.position == "Defense"),
            "Idle": sum(1 for s in all_survivors if s.position == "Idle"),
        }

    def get_base_stats(self):
        all_survivors = self.get_all_survivors()
        return {
            "Medicine": sum(s.medicine for s in all_survivors if s.position == "Hospital"),
            "Morale": sum(s.morale for s in all_survivors if s.position == "Clown School"),
            "Agriculture": sum(s.agriculture for s in all_survivors if s.position == "Farm"),
            "Technology": sum(s.technology for s in all_survivors if s.position == "Engineering Lab"),
            "Defense": sum(s.defense for s in all_survivors if s.position == "Defense"),
        }

    def update_stats(self):
        # Update survivor stat labels (for selected survivor)
        self.update_survivor_dropdown()
        self.update_skill_tree_display()

    def update_base_stats(self):
        # Update base stat labels if they exist
        if hasattr(self, 'base_stat_labels') and self.base_stat_labels:
            for label, value in self.get_base_stats().items():
                if label in self.base_stat_labels:
                    self.base_stat_labels[label].config(text=str(value))
        
        # Draw radar chart if canvas exists
        if hasattr(self, 'base_radar_canvas') and self.base_radar_canvas:
            self.draw_base_radar_chart()
            
        # Always update skill tree display
        self.update_skill_tree_display()
    def get_preffered_roles_by_idle_survivors(self):
        return {s.name: s.position for s in survivor_list if s.position == "Idle"}

    def get_preffered_roles_by_farm_survivors(self):
        return {s.name: s.position for s in survivor_list if s.position == "Farm"}

    def get_preffered_roles_by_hospital_survivors(self):
        return {s.name: s.position for s in survivor_list if s.position == "Hospital"}

    def get_preffered_roles_by_defense_survivors(self):
        return {s.name: s.position for s in survivor_list if s.position == "Defense"}

    def get_preffered_roles_by_clown_school_survivors(self):
        return {s.name: s.position for s in survivor_list if s.position == "Clown School"}

    def get_preffered_roles_by_lab_survivors(self):
        return {s.name: s.position for s in survivor_list if s.position == "Engineering Lab"}

    def draw_base_radar_chart(self):
        stats = self.get_base_stats()
        labels = list(stats.keys())
        values = list(stats.values())
        self._draw_radar_chart(self.base_radar_canvas, values, labels, title="Base Stats", img_attr='_base_radar_img')

    def draw_survivor_radar_chart(self):
        # Get selected survivor, or first in list if none
        survivor = None
        if hasattr(self, 'survivor_var') and self.survivor_var.get():
            name = self.survivor_var.get().split(' - ')[0]
            for s in survivor_list:
                if s.name == name:
                    survivor = s
                    break
        if survivor is None and survivor_list:
            survivor = survivor_list[0]
        if survivor:
            labels = ["Medicine", "Morale", "Agriculture", "Technology", "Defense"]
            values = [survivor.medicine, survivor.morale, survivor.agriculture, survivor.technology, survivor.defense]
            # Update stat labels
            for i, label in enumerate(labels):
                self.survivor_stat_labels[label].config(text=str(values[i]))
            self._draw_radar_chart(self.survivor_radar_canvas, values, labels, title=f"{survivor.name} Stats", img_attr='_survivor_radar_img')
        else:
            for label in ["Medicine", "Morale", "Agriculture", "Technology", "Defense"]:
                self.survivor_stat_labels[label].config(text="-")
            self.survivor_radar_canvas.delete("all")

    def _draw_radar_chart(self, canvas, values, labels, title="Stats", img_attr=None):
        N = len(labels)
        values = list(values)
        values += values[:1]  # close the loop
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
        angles += angles[:1]
        fig = plt.figure(figsize=(4.5,4.5), dpi=100)  # 3x previous size
        ax = fig.add_subplot(111, polar=True)
        ax.plot(angles, values, color='#ff4444', linewidth=2)
        ax.fill(angles, values, color='#ff4444', alpha=0.4)
        ax.set_xticks(angles[:-1])  # Only the original N angles
        ax.set_xticklabels(labels, fontsize=16, color='#f0f0f0')
        ax.set_yticklabels([])
        ax.set_title(title, fontsize=18, color='#f0f0f0', pad=18)
        ax.spines['polar'].set_color('#f0f0f0')
        ax.tick_params(colors='#f0f0f0')
        fig.patch.set_facecolor('#232323')
        ax.set_facecolor('#232323')
        fig.tight_layout(pad=1.0)
        fig.canvas.draw()
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', transparent=True)
        buf.seek(0)
        img = Image.open(buf)
        img = img.resize((360, 360), Image.LANCZOS)
        if img_attr:
            setattr(self, img_attr, ImageTk.PhotoImage(img))
            tk_img = getattr(self, img_attr)
        else:
            tk_img = ImageTk.PhotoImage(img)
        canvas.delete("all")
        canvas.create_image(180, 180, image=tk_img)
        plt.close(fig)

    def get_total_morale(self):
        return self.morale

    def get_professions_by_idle_survivors(self):
        return {s.name: s.profession for s in survivor_list if s.position == "Idle"}

    def get_professions_by_farm_survivors(self):
        return {s.name: s.profession for s in survivor_list if s.position == "Farm"}

    def get_professions_by_hospital_survivors(self):
        return {s.name: s.profession for s in survivor_list if s.position == "Hospital"}

    def get_professions_by_defense_survivors(self):
        return {s.name: s.profession for s in survivor_list if s.position == "Defense"}

    def get_professions_by_clown_school_survivors(self):
        return {s.name: s.profession for s in survivor_list if s.position == "Clown School"}

    def get_professions_by_lab_survivors(self):
        return {s.name: s.profession for s in survivor_list if s.position == "Engineering Lab"}

    def update_colony_gains(self):
        stat_names = ["Medicine", "Morale", "Agriculture", "Technology", "Defense"]
        daily_gains = {
            "Medicine": sum(1 for s in survivor_list if s.position == "Hospital"),
            "Morale": sum(1 for s in survivor_list if s.position == "Clown School"),
            "Agriculture": sum(1 for s in survivor_list if s.position == "Farm"),
            "Technology": sum(1 for s in survivor_list if s.position == "Engineering Lab"),
            "Defense": sum(1 for s in survivor_list if s.position == "Defense")
        }
        for survivor in survivor_list:
            if survivor.position == "Hospital":
                daily_gains["Medicine"] += survivor.medicine
            elif survivor.position == "Clown School":
                daily_gains["Morale"] += survivor.morale
            elif survivor.position == "Farm":
                daily_gains["Agriculture"] += survivor.agriculture
            elif survivor.position == "Engineering Lab":
                daily_gains["Technology"] += survivor.technology
            elif survivor.position == "Defense":
                daily_gains["Defense"] += survivor.defense
        for stat in stat_names:
            self.daily_colony_gain_labels[stat].config(text=str(daily_gains[stat]))
        # Update morale cost and food usage
        survivor_count = len(survivor_list)
        morale_cost = survivor_count * 2
        self.daily_morale_cost_label.config(text=str(morale_cost))
        daily_food_usage = survivor_count * 5
        self.daily_food_label.config(text=str(daily_food_usage))
        self.survivor_count_label.config(text=str(survivor_count))

    def update_buffs_debuffs_display(self):
        if not hasattr(self, 'buffs_debuffs_frame') or self.buffs_debuffs_frame is None:
            return
        for widget in self.buffs_debuffs_frame.winfo_children():
            widget.destroy()
        buffs = []
        debuffs = []
        # Only show buffs for unlocked skills
        skill_buff_map = [
            ("basic_medicine", lambda: getattr(self, '_medical_event_reduction', 0) >= 0.005, "Reduced medical event chance by 0.5%."),
            ("advanced_medicine", lambda: getattr(self, '_medical_event_reduction', 0) >= 0.015, "Reduced medical event chance by 1%."),
            ("medical_expert", lambda: getattr(self, '_medical_event_reduction', 0) >= 0.035, "Reduced medical event chance by 2%."),
            ("master_medic", lambda: getattr(self, '_medical_event_reduction', 0) >= 0.085, "Reduced medical event chance by 5%."),
            ("defensive_medicine", lambda: getattr(self, '_medical_event_severity_reduction', 0) > 0, "Medical event deaths/stat loss reduced."),
            ("apocalypse_survivor", lambda: getattr(self, '_immune_to_infection', False), "Medical events cannot kill survivors."),
            ("basic_mechanics", lambda: hasattr(self.scorekeeper, 'save_cost') and self.scorekeeper.save_cost < 10, "Reduced action costs for saving survivors."),
            ("fuel_efficiency", lambda: hasattr(self.scorekeeper, 'skip_cost') and self.scorekeeper.skip_cost < 10, "Reduced action costs for skipping survivors."),
            ("turbo_engine", lambda: hasattr(self.scorekeeper, 'scram_cost') and self.scorekeeper.scram_cost < 10, "Reduced action costs for scramming survivors."),
            ("van_capacity_1", lambda: hasattr(self.scorekeeper, 'capacity') and self.scorekeeper.capacity > 5, f"Increased van capacity: {self.scorekeeper.capacity}"),
            ("morale_boost_farming", lambda: getattr(self, 'morale_boost_farming', False), "Farming increases morale by 1 per farmer each day."),
            ("morale_master", lambda: getattr(self, '_morale_cost_reduction', 0) > 0, f"Daily morale cost reduced by {self._morale_cost_reduction}."),
            ("defense_master", lambda: getattr(self, '_defense_event_reduction', 0) > 0, f"Defense event chance reduced by {int(self._defense_event_reduction*100)}%."),
            ("master_farmer", lambda: getattr(self, '_agriculture_event_reduction', 0) > 0, f"Agriculture event chance reduced by {int(self._agriculture_event_reduction*100)}%."),
            ("solar_charging", lambda: getattr(self, '_solar_charging', False), "Gain +2 food and +1 medicine per day."),
            ("sustainable_farming", lambda: getattr(self, 'food_per_agriculture', 1) > 1, f"Each agriculture stat gives {self.food_per_agriculture}x food."),
            ("tactical_medicine", lambda: getattr(self, 'tactical_medicine', False), "Half of defense stat is added to medicine for event checks."),
            ("become_god", lambda: getattr(self, '_is_god', False), "All negative events are ignored.")
        ]
        for skill_id, cond, desc in skill_buff_map:
            if skill_id in getattr(self, 'unlocked_skills', set()):
                buffs.append(desc)
        # Debuffs (event-based, always show if active)
        if getattr(self, '_agriculture_reduce_gain', None) is not None:
            debuffs.append("Food gain reduced by 75% today.")
        if getattr(self, '_agriculture_no_gain', False):
            debuffs.append("No food gain today.")
        if getattr(self, '_medical_no_gain', False):
            debuffs.append("No medicine gain today.")
        if getattr(self, '_morale_double_drop', False):
            debuffs.append("Morale drop is doubled today.")
        if getattr(self, '_van_seat_penalty', 0):
            debuffs.append(f"Van capacity reduced by {self._van_seat_penalty} today.")
        if getattr(self, '_auto_assign_disabled', False):
            debuffs.append("Auto-assign disabled today.")
        if getattr(self, '_defense_double_event', False):
            debuffs.append("Double defense event chance today.")
        if buffs:
            tk.Label(self.buffs_debuffs_frame, text="Buffs:", fg="#00ff00", bg=BG_COLOR, font=("Segoe UI", 11, "bold")).pack(anchor="w")
            for desc in buffs:
                tk.Label(self.buffs_debuffs_frame, text=f"• {desc}", fg="#ffffff", bg=BG_COLOR, font=("Segoe UI", 10)).pack(anchor="w")
        if debuffs:
            # Always show debuffs directly under buffs
            tk.Label(self.buffs_debuffs_frame, text="Debuffs:", fg="#ff5555", bg=BG_COLOR, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(4,0))
            for desc in debuffs:
                tk.Label(self.buffs_debuffs_frame, text=f"• {desc}", fg="#ffffff", bg=BG_COLOR, font=("Segoe UI", 10)).pack(anchor="w")
        if not buffs and not debuffs:
            tk.Label(self.buffs_debuffs_frame, text="No active buffs or debuffs.", fg="#cccccc", bg=BG_COLOR, font=("Segoe UI", 10, "italic")).pack(anchor="w")

    # Remove all food deduction from advance_day (no double dipping)
    def advance_day(self):
        all_survivors = self.get_all_survivors()
        
        # Check if we had survivors the previous day (for event prevention)
        had_survivors_previous_day = len(all_survivors) > 0
        
        # Remove any survivor who is not fed, but first ask the player
        unfed_survivors = [s for s in all_survivors if not getattr(s, 'fed_today', False)]
        if unfed_survivors:
            names = ', '.join(s.name for s in unfed_survivors)
            proceed = messagebox.askyesno("Unfed Survivors", f"The following survivors are unfed and will die: {names}\nDo you want to continue?")
            if not proceed:
                return False
            for s in unfed_survivors:
                if hasattr(self, 'scorekeeper') and s in self.scorekeeper.van_list:
                    self.scorekeeper.van_list.remove(s)
                elif s in survivor_list:
                    survivor_list.remove(s)
            messagebox.showinfo("Unfed Survivors", f"The following survivors died because they were not fed: {names}")
        
        # Reset fed_today and is_new_today for all survivors for the next day
        # Also remove new recruit protection after their first day
        for s in self.get_all_survivors():
            s.fed_today = False
            s.is_new_today = False
            if getattr(s, 'is_new_recruit', False):
                s.is_new_recruit = False
        
        completed_day = self.current_day  # Store current day before incrementing for popup
        self.current_day += 1
        
        # Recovery mechanic: Reset morale and food if no survivors left
        current_survivors = self.get_all_survivors()
        if len(current_survivors) == 0:
            self.morale = 100  # Reset morale to full
            self.total_food_storage = self.max_food_storage  # Reset food to full
            if hasattr(self, 'food_label'):
                self.food_label.config(text=f"{self.total_food_storage} / {self.max_food_storage}")
            if hasattr(self, 'morale_label'):
                self.morale_label.config(text=str(self.morale))
        # Solar charging effect
        if getattr(self, '_solar_charging', False):
            self.total_food_storage = min(self.total_food_storage + 2, self.max_food_storage)
            self.accumulated_stats["Medicine"] += 1
        # Morale cost reduction (will be applied after gains)
        morale_decrease = 2 * len(self.get_all_survivors()) - getattr(self, '_morale_cost_reduction', 0)
        if getattr(self, '_morale_double_drop', False):
            morale_decrease *= 2
        daily_gains = {
            "Medicine": sum(1 for s in survivor_list if s.position == "Hospital"),
            "Morale": sum(1 for s in survivor_list if s.position == "Clown School"),
            "Agriculture": sum(1 for s in survivor_list if s.position == "Farm"),
            "Technology": sum(1 for s in survivor_list if s.position == "Engineering Lab"),
            "Defense": sum(1 for s in survivor_list if s.position == "Defense")
        }
        for survivor in survivor_list:
            if survivor.position == "Hospital":
                daily_gains["Medicine"] += survivor.medicine
            elif survivor.position == "Clown School":
                daily_gains["Morale"] += survivor.morale
            elif survivor.position == "Farm":
                daily_gains["Agriculture"] += survivor.agriculture
            elif survivor.position == "Engineering Lab":
                daily_gains["Technology"] += survivor.technology
            elif survivor.position == "Defense":
                daily_gains["Defense"] += survivor.defense
        # Morale boost farming
        if getattr(self, 'morale_boost_farming', False):
            daily_gains["Morale"] += sum(1 for s in survivor_list if s.position == "Farm")
        # Agriculture event effects
        total_agriculture = sum(s.agriculture for s in survivor_list)
        food_gained = int(total_agriculture * getattr(self, 'food_per_agriculture', 1))
        if getattr(self, '_agriculture_reduce_gain', None) is not None:
            food_gained = int(food_gained * self._agriculture_reduce_gain)
        if getattr(self, '_agriculture_no_gain', False):
            food_gained = 0
        self.total_food_storage = min(self.total_food_storage + food_gained, self.max_food_storage)
        self.food_label.config(text=f"{self.total_food_storage} / {self.max_food_storage}")

        gain_text = []
        for stat, gain in daily_gains.items():
            if gain > 0:
                self.accumulated_stats[stat] += gain
                gain_text.append(f"{stat}: +{gain}")
                # Add morale gains to base morale
                if stat == "Morale":
                    self.morale += gain
        
        # Apply morale costs after gains
        self.morale -= morale_decrease
        if self.morale > 100:
            self.morale = 100
        if self.morale < 0:
            self.morale = 0
        
        # Morale check for survivors leaving (after clown school gains)
        removed = 0
        while self.morale < 30 and len(survivor_list) > 0:
            leave_chance = max(1, 10 - int(self.morale / 10))
            if random.randint(1, 10) <= leave_chance:
                s = random.choice(survivor_list)
                survivor_list.remove(s)
                removed += 1
            else:
                break
        
        # Add food gain to the message if any was gained
        if food_gained > 0:
            gain_text.append(f"Food: +{food_gained}")
        
        # Apply food costs after gains
        food_needed = len(self.get_all_survivors()) * self.food_cost_per_survivor
        if self.total_food_storage >= food_needed:
            self.total_food_storage -= food_needed
        else:
            # Not enough food - feed as many as possible
            survivors_fed = self.total_food_storage // self.food_cost_per_survivor
            self.total_food_storage -= survivors_fed * self.food_cost_per_survivor
            # Kill unfed survivors
            all_survivors = self.get_all_survivors()
            survivors_unfed = all_survivors[survivors_fed:]
            for s in survivors_unfed:
                if hasattr(self, 'scorekeeper') and s in self.scorekeeper.van_list:
                    self.scorekeeper.van_list.remove(s)
                elif s in survivor_list:
                    survivor_list.remove(s)
                self.morale -= 10
                if self.morale < 0:
                    self.morale = 0
        
        # Update food label
        if hasattr(self, 'food_label'):
            self.food_label.config(text=f"{self.total_food_storage} / {self.max_food_storage}")
        
        # Ensure morale stays within bounds
        if self.morale > 100:
            self.morale = 100
        if self.morale < 0:
            self.morale = 0
        self.day_label.config(text=str(self.current_day))
        for stat, value in self.accumulated_stats.items():
            self.accumulated_stat_labels[stat].config(text=str(value))
        self.update_skill_tree_display()
        if hasattr(self, 'morale_label'):

            self.morale_label.config(text=str(self.morale))
        if gain_text:
            messagebox.showinfo("Day Advanced", f"Day {completed_day}\n\nDaily Gains:\n" + "\n".join(gain_text) + f"\n\nMorale: {self.morale}\nTotal accumulated stats updated!" + (f"\n{removed} survivors left due to low morale!" if removed else ""))
        else:
            messagebox.showinfo("Day Advanced", f"Day {completed_day}\n\nNo workers assigned - no stat gains today!\nMorale: {self.morale}" + (f"\n{removed} survivors left due to low morale!" if removed else ""))
        # Reset temporary event flags at the end of the day
        self._agriculture_reduce_gain = None
        self._agriculture_no_gain = False
        self._medical_no_gain = False
        self._morale_double_drop = False
        self._van_seat_penalty = 0
        self._auto_assign_disabled = False
        self._defense_double_event = False
        self.update_buffs_debuffs_display()
        self._auto_feed_disabled = False
        self._random_roles_assigned = False
        
        # Data logging: Log daily/final stats
        if hasattr(self, 'scorekeeper') and self.scorekeeper:
            # Always log daily stats for all 7 days
            self.scorekeeper.log_daily_stats(self.accumulated_stats)
            # Additionally log final stats on day 7
            if self.current_day == 7:
                self.scorekeeper.log_final_stats(self.accumulated_stats)
                
        return True

    def update_skill_tree_display(self):
        # Safe update - only update if skill widgets exist
        if hasattr(self, 'skill_widgets') and self.skill_widgets:
            for skill_id, widget in self.skill_widgets.items():
                skill = self.skill_tree[skill_id]
                requirements_met = all(self.accumulated_stats.get(stat, 0) >= req for stat, req in skill["requirements"].items())
                category = widget.get("category", "Medicine")
                base_color = widget.get("category_color", "#1a1a1a")
                # Check if skill should be hidden based on active filters
                should_hide = False
                if self.active_stat_filters:  # Only filter if there are active filters
                    skill_uses_active_stat = any(stat in skill["requirements"] for stat in self.active_stat_filters)
                    if not skill_uses_active_stat:
                        should_hide = True
                # Hide or show the skill based on filtering
                if should_hide:
                    widget["frame"].grid_remove()  # Hide the skill
                    continue
                else:
                    widget["frame"].grid()  # Show the skill
                if skill_id not in self.unlocked_skills and requirements_met:
                    self.checkpoint_count += 1
                    self.checkpoint_label.config(text=str(self.checkpoint_count))
                    self.unlocked_skills.add(skill_id)
                    # Apply the upgrade effect
                    upgrade_func = getattr(__import__('ui_elements.Tree', fromlist=[skill_id]), f'upgrade_{skill_id}', None)
                    if upgrade_func:
                        upgrade_func(self, self.scorekeeper)
                    self.update_buffs_debuffs_display()
                if skill_id in self.unlocked_skills or requirements_met:
                    # Unlocked: Brighter version of category color with bright border
                    if category == "Medicine":
                        unlocked_color = "#6a3030"  # even brighter blackish red
                    elif category == "Technology":
                        unlocked_color = "#6a6a30"  # even brighter blueish black
                    elif category == "Agriculture":
                        unlocked_color = "#306a30"  # even brighter blackish green
                    elif category == "Defense":
                        unlocked_color = "#6a306a"  # even brighter blackish magenta
                    elif category == "Morale":
                        unlocked_color = "#30306a"  # even brighter blackish yellow
                    elif category == "Combination":
                        unlocked_color = "#6a4030"  # brighter orange-brown
                    elif category == "Legendary":
                        unlocked_color = "#7a6a30"  # brighter golden yellow
                    elif category == "GOD":
                        unlocked_color = "#9a9a9a"  # brighter divine silver/white
                    else:
                        unlocked_color = "#333333"
                    widget["status_label"].config(text="UNLOCKED", fg="#00ff00", font=("Segoe UI", 10, "bold"))
                    widget["frame"].config(bg=unlocked_color, relief="raised", highlightbackground="#00ff00")
                    widget["name_label"].config(bg=unlocked_color, fg="#ffffff")

    def show_buffs_debuffs_popup(self):
        popup = tk.Toplevel(self.root)
        popup.title("Current Buffs & Debuffs")
        popup.geometry("600x500")
        popup.configure(bg=BG_COLOR)
        popup.resizable(False, False)
        
        # Center the popup
        popup.geometry("+%d+%d" % (popup.winfo_screenwidth()//2 - 300, popup.winfo_screenheight()//2 - 250))
        
        frame = tk.Frame(popup, bg=BG_COLOR)
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        buffs = []
        debuffs = []
        # Copy logic from update_buffs_debuffs_display
        if getattr(self, '_medical_event_reduction', 0):
            buffs.append(f"Reduced medical event chance by {int(self._medical_event_reduction*100)}%.")
        if getattr(self, '_medical_event_severity_reduction', 0):
            buffs.append(f"Medical event deaths/stat loss reduced by {int(self._medical_event_severity_reduction*100)}%.")
        if getattr(self, '_immune_to_infection', False):
            buffs.append("Medical events cannot kill survivors.")
        default_cost = 10
        if hasattr(self.scorekeeper, 'save_cost') and self.scorekeeper.save_cost < default_cost:
            buffs.append("Reduced action costs for saving survivors.")
        if hasattr(self.scorekeeper, 'skip_cost') and self.scorekeeper.skip_cost < default_cost:
            buffs.append("Reduced action costs for skipping survivors.")
        if hasattr(self.scorekeeper, 'scram_cost') and self.scorekeeper.scram_cost < default_cost:
            buffs.append("Reduced action costs for scramming survivors.")
        if hasattr(self.scorekeeper, 'squish_cost') and self.scorekeeper.squish_cost < default_cost:
            buffs.append("Reduced action costs for squishing survivors.")
        if hasattr(self.scorekeeper, 'capacity') and self.scorekeeper.capacity > 5:
            buffs.append(f"Increased van capacity: {self.scorekeeper.capacity}")
        if getattr(self, 'morale_boost_farming', False):
            buffs.append("Farming increases morale by 1 per farmer each day.")
        if getattr(self, '_morale_cost_reduction', 0):
            buffs.append(f"Daily morale cost reduced by {self._morale_cost_reduction}.")
        if getattr(self, '_defense_event_reduction', 0):
            buffs.append(f"Defense event chance reduced by {int(self._defense_event_reduction*100)}%.")
        if getattr(self, '_agriculture_event_reduction', 0):
            buffs.append(f"Agriculture event chance reduced by {int(self._agriculture_event_reduction*100)}%.")
        if getattr(self, '_solar_charging', False):
            buffs.append("Gain +2 food and +1 medicine per day.")
        if getattr(self, 'food_per_agriculture', 1) > 1:
            buffs.append(f"Each agriculture stat gives {self.food_per_agriculture}x food.")
        if getattr(self, '_sustainable_farming', False):
            buffs.append("Sustainable farming active - double food production!")
        if getattr(self, 'tactical_medicine', False):
            buffs.append("Half of defense stat is added to medicine for event checks.")
        if getattr(self, '_is_god', False):
            buffs.append("All negative events are ignored.")
        if getattr(self, '_medical_event_reduction', 0):
            buffs.append(f"Medical event chance reduced by {int(self._medical_event_reduction*100)}%.")
        if getattr(self, '_agriculture_reduce_gain', None) is not None:
            debuffs.append("Food gain reduced by 75% today.")
        if getattr(self, '_agriculture_no_gain', False):
            debuffs.append("No food gain today.")
        if getattr(self, '_medical_no_gain', False):
            debuffs.append("No medicine gain today.")
        if getattr(self, '_morale_double_drop', False):
            debuffs.append("Morale drop is doubled today.")
        if getattr(self, '_van_seat_penalty', 0):
            debuffs.append(f"Van capacity reduced by {self._van_seat_penalty} today.")
        if getattr(self, '_auto_assign_disabled', False):
            debuffs.append("Auto-assign disabled today.")
        if getattr(self, '_defense_double_event', False):
            debuffs.append("Double defense event chance today.")
        if getattr(self, '_auto_feed_disabled', False):
            debuffs.append("Auto-feed disabled today.")
        if getattr(self, '_random_roles_assigned', False):
            debuffs.append("Survivor roles randomly reassigned today.")
        if buffs:
            tk.Label(frame, text="Buffs:", fg="#00ff00", bg=BG_COLOR, font=("Segoe UI", 11, "bold")).pack(anchor="w")
            for desc in buffs:
                tk.Label(frame, text=f"• {desc}", fg="#ffffff", bg=BG_COLOR, font=("Segoe UI", 10)).pack(anchor="w")
        if debuffs:
            # Always show debuffs directly under buffs
            tk.Label(frame, text="Debuffs:", fg="#ff5555", bg=BG_COLOR, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(4,0))
            for desc in debuffs:
                tk.Label(frame, text=f"• {desc}", fg="#ffffff", bg=BG_COLOR, font=("Segoe UI", 10)).pack(anchor="w")
        if not buffs and not debuffs:
            tk.Label(frame, text="No active buffs or debuffs.", fg="#cccccc", bg=BG_COLOR, font=("Segoe UI", 10, "italic")).pack(anchor="w")
        
        # Add exit button
        button_frame = tk.Frame(popup, bg=BG_COLOR)
        button_frame.pack(fill=tk.X, pady=(10, 20))
        
        def close_popup():
            popup.destroy()
        
        exit_button = tk.Button(button_frame, text="Close", font=("Segoe UI", 12), 
                               bg="#444444", fg="#ffffff", command=close_popup, width=15)
        exit_button.pack()
        
        # Make popup modal
        popup.transient(self.root)
        popup.grab_set()
        popup.wait_window()

    def randomly_assign_roles(self):
        survivors = self.get_all_survivors()
        possible_roles = ["Farm", "Hospital", "Defense", "Engineering Lab", "Clown School"]
        for s in survivors:
            s.position = random.choice(possible_roles)
        self._random_roles_assigned = True
