import tkinter as tk
import math
import constants as C


class PomodoroUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(C.WINDOW_TITLE)
        self.root.geometry(f"{C.WINDOW_WIDTH}x{C.WINDOW_HEIGHT}")
        self.root.resizable(False, False)
        self.root.configure(bg=C.BG_COLOR)

        self._callbacks = {}

        self._build_ui()

    def _build_ui(self):
        # --- Top bar: title ---
        title = tk.Label(
            self.root, text="番茄时钟", font=(C.FONT_FAMILY, 18, "bold"),
            fg=C.TEXT_COLOR, bg=C.BG_COLOR
        )
        title.pack(pady=(24, 0))

        # --- Mode label ---
        self.mode_label = tk.Label(
            self.root, text="专注", font=C.MODE_FONT,
            fg=C.PRIMARY_COLOR, bg=C.BG_COLOR
        )
        self.mode_label.pack(pady=(6, 0))

        # --- Ring canvas ---
        self.canvas = tk.Canvas(
            self.root, width=C.WINDOW_WIDTH, height=300,
            bg=C.BG_COLOR, highlightthickness=0
        )
        self.canvas.pack()

        # Background ring
        self._ring_bg = self.canvas.create_arc(
            C.RING_CENTER_X - C.RING_RADIUS, C.RING_CENTER_Y - C.RING_RADIUS,
            C.RING_CENTER_X + C.RING_RADIUS, C.RING_CENTER_Y + C.RING_RADIUS,
            start=90, extent=359.9, style="arc",
            width=C.RING_WIDTH, outline=C.RING_BG
        )

        # Progress ring (drawn on top)
        self._ring_fg = self.canvas.create_arc(
            C.RING_CENTER_X - C.RING_RADIUS, C.RING_CENTER_Y - C.RING_RADIUS,
            C.RING_CENTER_X + C.RING_RADIUS, C.RING_CENTER_Y + C.RING_RADIUS,
            start=90, extent=359.9, style="arc",
            width=C.RING_WIDTH, outline=C.PRIMARY_COLOR
        )

        # Timer text (centered in the ring)
        self.timer_text = self.canvas.create_text(
            C.RING_CENTER_X, RING_TEXT_Y,
            text="25:00", font=C.TIMER_FONT,
            fill=C.TEXT_COLOR
        )

        # --- Mode switch buttons ---
        btn_frame = tk.Frame(self.root, bg=C.BG_COLOR)
        btn_frame.pack(pady=(0, 0))

        modes = [("专注", "work"), ("短休息", "short_break"), ("长休息", "long_break")]
        self.mode_buttons = {}
        for i, (label, mode) in enumerate(modes):
            btn = tk.Button(
                btn_frame, text=label, font=C.BUTTON_FONT,
                fg=C.TEXT_COLOR, bg=C.BUTTON_BG,
                activeforeground=C.TEXT_COLOR, activebackground=C.BUTTON_HOVER,
                relief="flat", borderwidth=0,
                padx=16, pady=6,
                command=lambda m=mode: self._fire("mode_change", m)
            )
            btn.grid(row=0, column=i, padx=4)
            self.mode_buttons[mode] = btn

        # --- Control buttons ---
        ctrl_frame = tk.Frame(self.root, bg=C.BG_COLOR)
        ctrl_frame.pack(pady=(16, 8))

        self.start_btn = tk.Button(
            ctrl_frame, text="开始", font=C.BUTTON_FONT,
            fg=C.TEXT_COLOR, bg=C.BUTTON_BG,
            activeforeground=C.TEXT_COLOR, activebackground=C.BUTTON_HOVER,
            relief="flat", borderwidth=0,
            padx=24, pady=8,
            command=lambda: self._fire("start")
        )
        self.start_btn.grid(row=0, column=0, padx=6)

        self.pause_btn = tk.Button(
            ctrl_frame, text="暂停", font=C.BUTTON_FONT,
            fg=C.TEXT_COLOR, bg=C.BUTTON_BG,
            activeforeground=C.TEXT_COLOR, activebackground=C.BUTTON_HOVER,
            relief="flat", borderwidth=0,
            padx=24, pady=8,
            command=lambda: self._fire("pause")
        )
        self.pause_btn.grid(row=0, column=1, padx=6)

        self.reset_btn = tk.Button(
            ctrl_frame, text="重置", font=C.BUTTON_FONT,
            fg=C.TEXT_COLOR, bg=C.BUTTON_BG,
            activeforeground=C.TEXT_COLOR, activebackground=C.BUTTON_HOVER,
            relief="flat", borderwidth=0,
            padx=24, pady=8,
            command=lambda: self._fire("reset")
        )
        self.reset_btn.grid(row=0, column=2, padx=6)

        # --- Session counter ---
        self.count_label = tk.Label(
            self.root, text="已完成: 0 个番茄", font=C.COUNT_FONT,
            fg=C.SUBTEXT_COLOR, bg=C.BG_COLOR
        )
        self.count_label.pack(pady=(10, 0))

    def _fire(self, event: str, data=None):
        if event in self._callbacks:
            self._callbacks[event](data)

    def on(self, event: str, callback):
        self._callbacks[event] = callback

    def set_timer_text(self, text: str):
        self.canvas.itemconfig(self.timer_text, text=text)

    def set_progress(self, fraction: float, color: str):
        extent = fraction * 360
        # An arc from 90 degrees goes clockwise; at 100% it covers 360 degrees
        self.canvas.itemconfig(self._ring_fg, extent=extent, outline=color)

    def set_mode_label(self, text: str, color: str):
        self.mode_label.config(text=text, fg=color)

    def set_count(self, count: int):
        self.count_label.config(text=f"已完成: {count} 个番茄")

    def highlight_mode_button(self, active_mode: str):
        for mode, btn in self.mode_buttons.items():
            if mode == active_mode:
                btn.config(bg=C.BUTTON_ACTIVE, fg=C.BG_COLOR)
            else:
                btn.config(bg=C.BUTTON_BG, fg=C.TEXT_COLOR)

    def set_start_button(self, label: str):
        self.start_btn.config(text=label)

    def show_notification(self, message: str):
        top = tk.Toplevel(self.root)
        top.title("")
        top.geometry("300x100")
        top.configure(bg=C.SURFACE_COLOR)
        top.resizable(False, False)
        top.attributes("-topmost", True)

        # Center on parent
        top.update_idletasks()
        px = self.root.winfo_x() + (C.WINDOW_WIDTH - 300) // 2
        py = self.root.winfo_y() + (C.WINDOW_HEIGHT - 100) // 2
        top.geometry(f"+{px}+{py}")

        tk.Label(
            top, text=message, font=(C.FONT_FAMILY, 16, "bold"),
            fg=C.TEXT_COLOR, bg=C.SURFACE_COLOR
        ).pack(expand=True)

        tk.Button(
            top, text="好的", font=C.BUTTON_FONT,
            fg=C.TEXT_COLOR, bg=C.BUTTON_ACTIVE,
            relief="flat", borderwidth=0,
            padx=20, pady=4,
            command=top.destroy
        ).pack(pady=(0, 12))

        # Auto-dismiss after 5 seconds
        top.after(5000, top.destroy)


RING_TEXT_Y = C.RING_CENTER_Y
