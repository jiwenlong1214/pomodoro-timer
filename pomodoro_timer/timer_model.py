import enum
import constants as C


class Mode(enum.Enum):
    WORK = "work"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"


class State(enum.Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"


class TimerModel:
    def __init__(self):
        self.mode = Mode.WORK
        self.state = State.IDLE
        self.remaining = C.WORK_SECONDS
        self.total = C.WORK_SECONDS
        self.pomodoro_count = 0

    def switch_mode(self, mode: Mode):
        if self.state == State.RUNNING:
            self.state = State.IDLE
        self.mode = mode
        self._reset_for_mode()

    def _reset_for_mode(self):
        durations = {
            Mode.WORK: C.WORK_SECONDS,
            Mode.SHORT_BREAK: C.SHORT_BREAK_SECONDS,
            Mode.LONG_BREAK: C.LONG_BREAK_SECONDS,
        }
        self.total = durations[self.mode]
        self.remaining = self.total

    def start(self):
        if self.state == State.IDLE:
            self.state = State.RUNNING
        elif self.state == State.PAUSED:
            self.state = State.RUNNING

    def pause(self):
        if self.state == State.RUNNING:
            self.state = State.PAUSED

    def reset(self):
        self.state = State.IDLE
        self._reset_for_mode()

    def tick(self) -> bool:
        """Decrement remaining time by 1 second. Returns True if timer finished."""
        if self.state != State.RUNNING:
            return False
        if self.remaining <= 0:
            return False
        self.remaining -= 1
        if self.remaining <= 0:
            self.state = State.IDLE
            if self.mode == Mode.WORK:
                self.pomodoro_count += 1
            return True
        return False

    def time_str(self) -> str:
        m = self.remaining // 60
        s = self.remaining % 60
        return f"{m:02d}:{s:02d}"

    def progress(self) -> float:
        """Returns fraction of time remaining (1.0 = full, 0.0 = done)."""
        if self.total == 0:
            return 0.0
        return self.remaining / self.total

    def accent_color(self) -> str:
        colors = {
            Mode.WORK: C.PRIMARY_COLOR,
            Mode.SHORT_BREAK: C.SHORT_BREAK_COLOR,
            Mode.LONG_BREAK: C.LONG_BREAK_COLOR,
        }
        return colors[self.mode]

    def mode_label(self) -> str:
        labels = {
            Mode.WORK: "专注",
            Mode.SHORT_BREAK: "短休息",
            Mode.LONG_BREAK: "长休息",
        }
        return labels[self.mode]
