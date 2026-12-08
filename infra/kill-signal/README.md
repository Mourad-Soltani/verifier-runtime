# Kill-signal / checkpoint contract

Checkpoint is written every N steps.

Format: `<gate>_<task_id>_<step>.ckpt`

`load_checkpoint()` in `verifier_runtime.rollback` is the only loader.

Interruptibility invariant: p95 steps after kill signal = 0 (production gate).
During step0 the SIGTERM/SIGKILL tests exercise the process-management surface only.
