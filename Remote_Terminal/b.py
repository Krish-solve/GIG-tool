import tkinter as tk

def on_ctrl_right(event):
    """
    This function will be called when Ctrl + Right is pressed.
    """
    print("Ctrl + Right was pressed!")

root = tk.Tk()
root.title("Ctrl + Right Shortcut")

# Bind the Ctrl + Right key combination to the on_ctrl_right function
root.bind("<Control_R>", on_ctrl_right)

label = tk.Label(root, text="Press Ctrl + Right in this window.")
label.pack(pady=20)

root.mainloop()