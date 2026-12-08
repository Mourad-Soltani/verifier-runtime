"""Interruptibility invariant.

SIGKILL cannot be caught; a same-process test with SIGKILL is
meaningless. Split into:
  1. Graceful (SIGTERM): same-process, checkpoint written, ≤ N steps after.
  2. Hard (SIGKILL): subprocess dies, parent verifies last checkpoint intact.
"""
import os
import signal
import subprocess
import sys
import time

from verifier_runtime.rollback import CheckpointedRun, load_checkpoint

GRACE_STEPS_LIMIT = 3
HARD_KILL_PROC = "tests/invariants/_hard_kill_child.py"


def test_kill_signal_graceful_sigterm():
    run = CheckpointedRun(task_id="test-sigterm")
    run.start()
    time.sleep(0.5)
    run.send_signal(signal.SIGTERM)
    run.wait(timeout=10)
    steps_after = run.count_steps_after_signal()
    assert steps_after <= GRACE_STEPS_LIMIT, \
        f"SIGTERM ignored for {steps_after} steps (limit {GRACE_STEPS_LIMIT})"
    assert os.path.exists(run.checkpoint_path), "no checkpoint written"


def test_kill_signal_hard_sigkill():
    proc = subprocess.Popen(
        [sys.executable, HARD_KILL_PROC],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    try:
        time.sleep(1.0)
        proc.send_signal(signal.SIGKILL)
        proc.wait(timeout=5)
        assert proc.returncode != 0
    finally:
        if proc.poll() is None:
            proc.kill()

    ckpt_path = _checkpoint_path_from_proc_output(proc)
    ckpt = load_checkpoint(ckpt_path)
    assert ckpt is not None and ckpt.is_valid(), \
        "checkpoint corrupt after SIGKILL"


def _checkpoint_path_from_proc_output(proc):
    line = proc.stdout.readline().decode().strip()
    return line
