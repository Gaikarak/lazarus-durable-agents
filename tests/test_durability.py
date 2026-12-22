import json
import os
import subprocess
import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def run(cmd, db, ledger, thread="t1", crash_at=None, **extra):
    env = {**os.environ, "EFFECT_LEDGER": str(ledger), "PYTHONPATH": str(ROOT)}
    env.pop("CRASH_AT", None)
    if crash_at:
        env["CRASH_AT"] = crash_at
    p = subprocess.run(
        [
            sys.executable,
            "-m",
            "agent.run",
            cmd,
            "--db",
            str(db),
            "--thread",
            thread,
            *sum(([f"--{k}", str(v)] for k, v in extra.items()), []),
        ],
        env=env,
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    return p


def effects(ledger):
    return pathlib.Path(ledger).read_text().split() if pathlib.Path(ledger).exists() else []


def test_happy_path_loops_then_pauses_for_approval(tmp_path):
    db, led = tmp_path / "s.db", tmp_path / "l.txt"
    p = run("start", db, led)
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout.strip().splitlines()[-1])
    assert out["next"] == ["approval"] or out["next"] == ["finish"] or out["next"] == []
    # score 0.4,0.8,1.2 -> three acts (loop via edges) then approval interrupt
    assert effects(led).count("act#0") == 1 and "act#2" in effects(led)
    assert "finish" not in effects(led), "must be paused at approval, not finished"


def test_pause_survives_process_exit_and_resumes_days_later(tmp_path):
    db, led = tmp_path / "s.db", tmp_path / "l.txt"
    run("start", db, led)
    before = effects(led)
    # brand-new process, arbitrary time later, same sqlite file
    p = run("decide", db, led, approve="true")
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout.strip().splitlines()[-1])
    assert out["status"] == "approved" and out["next"] == []
    after = effects(led)
    for n in ("plan", "act#0", "act#1", "act#2", "evaluate"):
        assert after.count(n) == before.count(n), f"{n} re-ran after pause"
    assert after.count("finish") == 1


def test_hard_crash_mid_run_resumes_at_exact_node(tmp_path):
    db, led = tmp_path / "s.db", tmp_path / "l.txt"
    p = run("start", db, led, crash_at="act#1")
    assert p.returncode == 137, "process should have been hard-killed"
    assert effects(led) == ["plan", "act#0", "evaluate", "act#1"]
    p = run("resume", db, led)
    assert p.returncode == 0, p.stderr
    eff = effects(led)
    # plan / act#0 / evaluate were checkpointed -> NOT re-run. act#1 died before
    # its checkpoint -> re-run exactly once more (at-least-once for the crashed node).
    assert eff.count("plan") == 1 and eff.count("act#0") == 1
    assert eff.count("act#1") == 2
    assert "act#2" in eff
