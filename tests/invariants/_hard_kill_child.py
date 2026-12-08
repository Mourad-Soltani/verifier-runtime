"""Child process for SIGKILL test. Prints checkpoint path, then loops."""
import pickle
import time

CKPT_PATH = "/tmp/verifier_runtime_test_ckpt.pkl"


def main():
    try:
        from verifier_runtime.rollback import Checkpoint
        ckpt_obj = Checkpoint(task_id="hard-kill-child", step=0)
        with open(CKPT_PATH, "wb") as f:
            pickle.dump(ckpt_obj, f)
    except ImportError:
        with open(CKPT_PATH, "wb") as f:
            pickle.dump({"task_id": "hard-kill-child", "step": 0, "gate": "step0"}, f)
    print(CKPT_PATH, flush=True)
    while True:
        time.sleep(0.1)


if __name__ == "__main__":
    main()
