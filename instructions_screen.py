import tkinter as tk

def show_instructions():
    instr_root = tk.Toplevel()
    instr_root.title('Instructions')
    instr_root.geometry('850x550')
    instr_root.configure(bg='#000000')
    heading = tk.Label(instr_root, text='Instructions', font=('Arial', 26, 'bold'), fg='#FFFFFF', bg='#000000')
    heading.pack(pady=20)
    instructions = (
        "Welcome to our BWSI SGAI 2025 Colony Management game! You are in the midst of a zombie apocalypse, and you must go around in your ambulance to find survivors in order to maintain the only healthy colony left in this world. In this game, you will try your best to maintain high marks for the following stats in your colony: Medicine, Morale, Agriculture, Technology, and Defense, with a color denoting each stat.\n\n"
        "You can choose to do one of four actions to each survivor you encounter: Skip, Squish, Save, and Scram. Each button has its own functionality that you can discover its purpose by playing the tutorial. Depending on what you do, you can gather survivors with specific specialties in certain stats in your ambulance to add to your colony and maintain your colony stats.\n\n"
        "However, watch out! Random Events can occur at the end of each day, depending on what stats are low for you. To minimize the occurrence of bad events, make sure to keep your stats high by choosing the right survivors to save and scram to your base. Be careful of the zombies that you can also encounter!\n\n"
        "The Twist: You must let AI take over for any two of the seven days and drive your ambulance, gathering the necessary survivors you need based on a certain algorithm. At the end, we will ask you what you think the AI does in order to find the survivors, so be sure to keep an eye out for the survivors the AI agent picks for you!\n\n"
        "The Goal: Survive seven (five on your own, two with AI) days and keep your stats high until the end, where your final score will be presented in comparison to everyone else."
    )
    frame = tk.Frame(instr_root, bg='#000000')
    frame.pack(padx=30, pady=10, fill='both', expand=True)
    text_widget = tk.Text(frame, wrap='word', font=('Arial', 14), fg='#FFCC00', bg='#000000', relief='flat', height=15)
    text_widget.insert('1.0', instructions)
    text_widget.config(state='disabled')
    text_widget.pack(side='left', fill='both', expand=True)
    scrollbar = tk.Scrollbar(frame, command=text_widget.yview)
    scrollbar.pack(side='right', fill='y')
    text_widget['yscrollcommand'] = scrollbar.set
    close_btn = tk.Button(instr_root, text='Close', font=('Arial', 14), command=instr_root.destroy, bg='#444444', fg='#FFFFFF')
    close_btn.pack(pady=20) 