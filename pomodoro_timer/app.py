import winsound
import constants as C
from timer_model import TimerModel, Mode, State


class PomodoroApp:
    def __init__(self, ui, model: TimerModel):
        self.ui = ui
        self.model = model
        self._tick_id = None
        self._setup_callbacks()
        self._sync_ui()

    def _setup_callbacks(self):
        self.ui.on("start", lambda _: self._handle_start())
        self.ui.on("pause", lambda _: self._handle_pause())
        self.ui.on("reset", lambda _: self._handle_reset())
        self.ui.on("mode_change", self._handle_mode_change)

    def _handle_start(self):
        if self.model.state == State.RUNNING:
            return
        self.model.start()
        self._sync_ui()
        self._do_tick()

    def _handle_pause(self):
        self.model.pause()
        self._sync_ui()
        self._cancel_tick()

    def _handle_reset(self):
        self._cancel_tick()
        self.model.reset()
        self._sync_ui()

    def _handle_mode_change(self, mode_str: str):
        mode_map = {
            "work": Mode.WORK,
            "short_break": Mode.SHORT_BREAK,
            "long_break": Mode.LONG_BREAK,
        }
        mode = mode_map.get(mode_str)
        if mode is None or mode == self.model.mode:
            return
        self._cancel_tick()
        self.model.switch_mode(mode)
        self._sync_ui()

    def _cancel_tick(self):
        if self._tick_id:
            self.ui.root.after_cancel(self._tick_id)
            self._tick_id = None

    def _do_tick(self):
        if self.model.state != State.RUNNING:
            return

        finished = self.model.tick()
        self._sync_ui()

        if finished:
            self._on_finished()
        else:
            self._tick_id = self.ui.root.after(1000, self._do_tick)

    def _on_finished(self):
        self._beep()
        messages = {
            Mode.WORK: "工作时间结束！休息一下吧",
            Mode.SHORT_BREAK: "短休息结束，继续加油！",
            Mode.LONG_BREAK: "长休息结束，准备下一轮！",
        }
        self.ui.show_notification(messages.get(self.model.mode, "时间到！"))
        self._sync_ui()

    def _beep(self):
        try:
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
        except Exception:
            pass

    def _sync_ui(self):
        self.ui.set_timer_text(self.model.time_str())
        self.ui.set_progress(self.model.progress(), self.model.accent_color())
        self.ui.set_mode_label(self.model.mode_label(), self.model.accent_color())
        self.ui.set_count(self.model.pomodoro_count)
        self.ui.highlight_mode_button(self.model.mode.value)

        if self.model.state == State.RUNNING:
            self.ui.set_start_button("继续")
        else:
            self.ui.set_start_button("开始")
