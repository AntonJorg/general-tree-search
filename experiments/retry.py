import sys
import traceback


def run_with_retries(fn, *args, max_attempts, label):
    """
    Call fn(*args), retrying when it raises, so that a single crashing game does
    not stop a long experiment run. Each failure's traceback goes to stderr.
    Returns fn's result, or None if every attempt failed.
    """
    for attempt in range(1, max_attempts + 1):
        try:
            return fn(*args)
        except Exception:
            print(
                f"ERROR in {label} (attempt {attempt}/{max_attempts}):\n"
                f"{traceback.format_exc()}",
                file=sys.stderr,
                flush=True,
            )
    print(f"GIVING UP on {label} after {max_attempts} attempts", file=sys.stderr, flush=True)
    return None
