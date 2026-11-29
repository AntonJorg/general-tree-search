"""
A crashing game must be retried, and a game that keeps crashing must be
skipped instead of stopping the experiment run.
"""

from retry import run_with_retries


def test_retries_until_success(capsys):
    calls = []

    def flaky(x):
        calls.append(x)
        if len(calls) < 3:
            raise RuntimeError("boom")
        return x * 2

    assert run_with_retries(flaky, 21, max_attempts=5, label="flaky") == 42
    assert len(calls) == 3
    assert capsys.readouterr().err.count("ERROR in flaky") == 2


def test_gives_up_after_max_attempts(capsys):
    def always_fails():
        raise RuntimeError("boom")

    assert run_with_retries(always_fails, max_attempts=3, label="bad") is None
    err = capsys.readouterr().err
    assert err.count("ERROR in bad") == 3
    assert "GIVING UP on bad" in err
