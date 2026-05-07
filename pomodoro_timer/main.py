import tkinter as tk
from timer_model import TimerModel
from timer_ui import PomodoroUI
from app import PomodoroApp


def main():
    root = tk.Tk()
    model = TimerModel()
    ui = PomodoroUI(root)
    app = PomodoroApp(ui, model)
    root.mainloop()


if __name__ == "__main__":
    main()
