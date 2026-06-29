from __future__ import annotations

import queue
import threading
import traceback
from collections.abc import Callable
from typing import Any


class UiDispatcher:
    def __init__(self, root: Any) -> None:
        self.root = root
        self.queue: queue.Queue[Callable[[], None]] = queue.Queue()
        self.root.after(40, self._drain)

    def post(self, callback: Callable[[], None]) -> None:
        self.queue.put(callback)

    def _drain(self) -> None:
        try:
            while True:
                callback = self.queue.get_nowait()
                try:
                    callback()
                except Exception:
                    traceback.print_exc()
        except queue.Empty:
            pass
        finally:
            if self.root.winfo_exists():
                self.root.after(40, self._drain)

    def run(self, work: Callable[[], Any], success: Callable[[Any], None],
            error: Callable[[Exception], None],
            finally_: Callable[[], None] | None = None) -> None:
        def target() -> None:
            try:
                result = work()
                self.post(lambda: success(result))
            except Exception as exc:
                self.post(lambda exc=exc: error(exc))
            finally:
                if finally_:
                    self.post(finally_)
        threading.Thread(target=target, daemon=True).start()
