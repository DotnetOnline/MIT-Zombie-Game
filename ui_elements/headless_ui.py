"""
Headless UI Components for RL Training
Creates dummy UI elements that exist but don't display anything.
This allows the Management class to work without modifications.
"""
import tkinter as tk

class DummyWidget:
    """Dummy widget for headless RL environment"""
    def __init__(self):
        pass
    
    def config(self, **kwargs):
        pass
    
    def pack(self, **kwargs):
        pass
    
    def grid(self, **kwargs):
        pass
    
    def place(self, **kwargs):
        pass

class DummyFrame:
    """Dummy frame for headless RL environment"""
    def __init__(self):
        pass
    
    def config(self, **kwargs):
        pass
    
    def pack(self, **kwargs):
        pass
    
    def grid(self, **kwargs):
        pass
    
    def place(self, **kwargs):
        pass

class DummyRoot:
    """Dummy root for headless RL environment"""
    def __init__(self):
        pass
    
    def withdraw(self):
        pass
    
    def destroy(self):
        pass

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
