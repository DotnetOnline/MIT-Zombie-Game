"""
Headless UI Components for RL Training
Creates dummy UI elements that exist but don't display anything.
This allows the Management class to work without modifications.
"""
import tkinter as tk

class DummyWidget:
    """A dummy widget that accepts any method call and does nothing"""
    def __init__(self, *args, **kwargs):
        # Add tkinter-compatible attributes that widgets expect
        self._last_child_ids = {}
        self.master = None
        self.children = {}
        
    def config(self, *args, **kwargs):
        """Mock the config method that labels use"""
        pass
    
    def configure(self, *args, **kwargs):
        """Mock the configure method"""
        pass
    
    def pack(self, *args, **kwargs):
        """Mock the pack method"""
        pass
    
    def grid(self, *args, **kwargs):
        """Mock the grid method"""
        pass
    
    def place(self, *args, **kwargs):
        """Mock the place method"""
        pass
    
    def destroy(self, *args, **kwargs):
        """Mock the destroy method"""
        pass
    
    def winfo_children(self):
        """Mock winfo_children method"""
        return []
    
    def __getattr__(self, name):
        """Return a dummy function for any other method calls"""
        return lambda *args, **kwargs: None

class DummyRoot:
    """A dummy root window that creates invisible widgets"""
    def __init__(self):
        self._last_child_ids = {}
        self.master = None
        self.children = {}
    
    def after(self, *args, **kwargs):
        """Mock the after method"""
        pass
    
    def mainloop(self):
        """Mock mainloop - does nothing"""
        pass
    
    def quit(self):
        """Mock quit method"""
        pass
    
    def winfo_children(self):
        """Mock winfo_children method"""
        return []

class DummyFrame(DummyWidget):
    """A dummy frame that can contain other dummy widgets"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

def create_headless_ui_elements():
    """
    Create all the UI elements that Management expects, but as dummy objects
    Returns a dictionary of all the UI elements
    """
    # Create dummy root and frames
    root = DummyRoot()
    main_frame = DummyFrame()
    management_frame = DummyFrame()
    
    # Create all the dummy UI elements that Management uses
    ui_elements = {
        'root': root,
        'main_frame': main_frame,
        'management_frame': management_frame,
        'food_label': DummyWidget(),
        'survivor_count_label': DummyWidget(),
        'morale_label': DummyWidget(),
        'day_label': DummyWidget(),
        'medicine_label': DummyWidget(),
        'agriculture_label': DummyWidget(),
        'technology_label': DummyWidget(),
        'defense_label': DummyWidget(),
        'checkpoint_label': DummyWidget(),
        'capacity_meter': DummyWidget(),
        'colony_stats': DummyWidget(),
        'event_layout': DummyWidget(),
        'game_viewer': DummyWidget(),
        'machine_menu': DummyWidget(),
        'button_menu': DummyWidget(),
        'clock': DummyWidget(),
        'end_screen': DummyWidget(),
        'Tree': DummyWidget()
    }
    
    return ui_elements

# Mock messagebox functions
class DummyMessageBox:
    @staticmethod
    def showinfo(*args, **kwargs):
        """Mock showinfo - does nothing"""
        pass
    
    @staticmethod
    def showerror(*args, **kwargs):
        """Mock showerror - does nothing"""
        pass
    
    @staticmethod
    def showwarning(*args, **kwargs):
        """Mock showwarning - does nothing"""
        pass
    
    @staticmethod
    def askyesno(*args, **kwargs):
        """Mock askyesno - returns True by default"""
        return True
    
    @staticmethod
    def askquestion(*args, **kwargs):
        """Mock askquestion - returns 'yes' by default"""
        return 'yes'

# Replace the real messagebox with our dummy one
import sys

# Mock the entire tkinter module before it gets imported by management.py
class DummyTkinter:
    def __getattr__(self, name):
        """Return a DummyWidget class for any tkinter widget"""
        return type(name, (DummyWidget,), {
            '__init__': lambda self, master=None, **kwargs: DummyWidget.__init__(self)
        })
    
    # Constants that tkinter modules might use
    BOTH = "both"
    LEFT = "left"
    RIGHT = "right"
    TOP = "top"
    BOTTOM = "bottom"
    X = "x"
    Y = "y"
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"
    CENTER = "center"
    W = "w"
    E = "e"
    N = "n"
    S = "s"
    NW = "nw"
    NE = "ne"
    SW = "sw"
    SE = "se"

# Mock ttk as a separate module  
class DummyTTK:
    def __getattr__(self, name):
        """Return a DummyWidget class for any ttk widget"""
        return type(name, (DummyWidget,), {
            '__init__': lambda self, master=None, **kwargs: DummyWidget.__init__(self)
        })

# Mock messagebox module  
class DummyMessageBox:
    @staticmethod
    def showinfo(*args, **kwargs):
        pass
    
    @staticmethod
    def showerror(*args, **kwargs):
        pass
    
    @staticmethod
    def showwarning(*args, **kwargs):
        pass
    
    @staticmethod
    def askyesno(*args, **kwargs):
        return True
    
    @staticmethod
    def askquestion(*args, **kwargs):
        return 'yes'

# Replace tkinter modules
dummy_tk = DummyTkinter()
dummy_ttk = DummyTTK()
dummy_messagebox = DummyMessageBox()

# Set ttk and messagebox as attributes of the tkinter module
dummy_tk.ttk = dummy_ttk
dummy_tk.messagebox = dummy_messagebox

sys.modules['tkinter'] = dummy_tk
sys.modules['tkinter.ttk'] = dummy_ttk
sys.modules['tkinter.messagebox'] = dummy_messagebox
sys.modules['tkinter.filedialog'] = DummyWidget()
sys.modules['tkinter.simpledialog'] = DummyWidget()
sys.modules['tkinter.colorchooser'] = DummyWidget()
sys.modules['tkinter.font'] = DummyWidget()
sys.modules['tkinter.constants'] = DummyWidget()

# Also mock matplotlib's tkinter backend
class DummyMatplotlibTk:
    class FigureCanvasTkAgg(DummyWidget):
        def __init__(self, *args, **kwargs):
            super().__init__()
    
    class NavigationToolbar2Tk(DummyWidget):
        def __init__(self, *args, **kwargs):
            super().__init__()

sys.modules['matplotlib.backends.backend_tkagg'] = DummyMatplotlibTk()
