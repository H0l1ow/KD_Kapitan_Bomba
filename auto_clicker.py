from __future__ import annotations

import time
from collections.abc import Callable


class AutoClicker:
    def __init__(self, clicks_per_second: int) -> None:
        self.clicks_per_second = clicks_per_second
        self.enabled = False

        self._last_update = time.monotonic()
        self._time_to_next_click = 0.0
        self._is_pressing = False

        self._click_interval = 1.0 / clicks_per_second
        self._press_duration = self._click_interval / 2.0

    def toggle(self) -> bool:
        self.enabled = not self.enabled
        self.reset_timer()
        return self.enabled

    def stop(self) -> None:
        self.enabled = False
        self._is_pressing = False
        self.reset_timer()

    def reset_timer(self) -> None:
        self._last_update = time.monotonic()
        self._time_to_next_click = 0.0

    def update(
        self,
        press_button: Callable[[], None],
        release_button: Callable[[], None],
    ) -> None:
        now = time.monotonic()
        delta = now - self._last_update
        self._last_update = now

        if not self.enabled:
            if self._is_pressing:
                self._is_pressing = False
                release_button()
            return

        self._time_to_next_click -= delta

        if not self._is_pressing and self._time_to_next_click <= 0.0:
            self._is_pressing = True
            self._time_to_next_click = self._press_duration
            press_button()
            return

        if self._is_pressing and self._time_to_next_click <= 0.0:
            self._is_pressing = False
            self._time_to_next_click = self._click_interval - self._press_duration
            release_button()