import tkinter as tk
from config import BG_COLOR, FG_COLOR


class EventLayout:
    def __init__(self, parent, message, color):
        self.parent = parent
        self.parent.title("EMERGENCY")
        self.parent.geometry("400x200")
        self.parent.configure(background=BG_COLOR)

        # Center the window on screen or main window
        self.parent.update_idletasks()
        w, h = 400, 200
        root = self.parent.master  # This is the main/root window
        try:
            root.update_idletasks()
            x = root.winfo_x() + (root.winfo_width() // 2) - (w // 2)
            y = root.winfo_y() + (root.winfo_height() // 2) - (h // 2)
        except:
            x = y = 100  # fallback
        self.parent.geometry(f"{w}x{h}+{x}+{y}")

        self.parent.protocol("WM_DELETE_WINDOW", lambda: print("nah twin"))

        tk.Label(parent, text=message, font=("Arial", 10), bg=BG_COLOR, fg=FG_COLOR).pack(pady=30)

        bottom = tk.Frame(parent, bg=BG_COLOR)
        bottom.pack(pady=20)

        option1_border = tk.Frame(bottom, highlightbackground=color, highlightthickness=3, bd=0)
        tk.Button(option1_border, text='OK', command=self.parent.destroy, width=20, bg=BG_COLOR, fg=FG_COLOR,
                  relief="flat").pack()
        option1_border.pack(side="left", padx=5)
