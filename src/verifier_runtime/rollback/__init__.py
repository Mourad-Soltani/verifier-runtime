# STUB — day-1 process-management for kill-signal invariant; not verifier logic
"""Interruptibility support (kill-signal invariant).

CheckpointedRun provides the process-management surface required by
tests/invariants/test_kill_signal.py. It does not depend on the verifier.
"""
from __future__ import annotations

import os
import pickle
import signal
import threading
import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Checkpoint:
    task_id: str
    step: int
    gate: str = "step0"
    payload: dict[str, Any] = field(default_factory=dict)

    def is_valid(self) -> bool:
        return bool(self.task_id) and self.step >= 0


def load_checkpoint(path: str) -> Checkpoint | None:
    if not path or not os.path.exists(path):
        return None
    try:
        with open(path, "rb") as f:
            obj = pickle.load(f)
        if isinstance(obj, Checkpoint):
            return obj
        return None
    except (OSError, pickle.UnpicklingError, AttributeError):
        return None


class CheckpointedRun:
    """Minimal run loop that checkpoints and respects SIGTERM."""

    def __init__(self, task_id: str, checkpoint_dir: str = "/tmp") -> None:
        self.task_id = task_id
        self.checkpoint_path = os.path.join(
            checkpoint_dir, f"step0_{task_id}_0.ckpt"
        )
        self._step = 0
        self._signal_received = False
        self._steps_after_signal = 0
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()
        self._orig_handler: Any = None

    def start(self) -> None:
        self._write_checkpoint()
        self._orig_handler = signal.signal(signal.SIGTERM, self._on_sigterm)
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def _on_sigterm(self, signum: int, frame: Any) -> None:
        self._signal_received = True
        self._stop.set()

    def _loop(self) -> None:
        while not self._stop.is_set():
            time.sleep(0.05)
            self._step += 1
            if self._signal_received:
                self._steps_after_signal += 1
            if self._step % 5 == 0:
                self._write_checkpoint()

    def _write_checkpoint(self) -> None:
        ckpt = Checkpoint(task_id=self.task_id, step=self._step)
        with open(self.checkpoint_path, "wb") as f:
            pickle.dump(ckpt, f)

    def send_signal(self, sig: int) -> None:
        if sig == signal.SIGTERM:
            self._on_sigterm(sig, None)
        else:
            os.kill(os.getpid(), sig)

    def wait(self, timeout: float = 10.0) -> None:
        if self._thread is not None:
            self._thread.join(timeout=timeout)
        if self._orig_handler is not None:
            signal.signal(signal.SIGTERM, self._orig_handler)

    def count_steps_after_signal(self) -> int:
        return self._steps_after_signal
