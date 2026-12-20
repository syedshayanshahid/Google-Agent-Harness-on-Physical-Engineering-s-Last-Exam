"""Run in Linux or WSL 2 with git, uv and Docker. No credentials on the command line."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd, cwd, env=None):
    result = subprocess.run([str(x) for x in cmd], cwd=cwd, env=env, check=False)
    if result.returncode:
        raise SystemExit(result.returncode)


def prepare(entry, base, model, turns, review):
    dest = base / "entry"
    if dest.exists():
        raise SystemExit(
            "Choose a fresh run directory. Existing files were left intact."
        )
    base.mkdir(parents=True, exist_ok=True)
    run(["git", "clone", "--no-local", "--quiet", entry, dest], base)
    conf = dest / "submission.yaml"
    src = conf.read_text(encoding="utf-8")
    for old, new in [
        ("google-cloud/gemini-4-hydrogen", model),
        ('DATUM_TURNS: "96"', f'DATUM_TURNS: "{turns}"'),
        ('DATUM_REVIEW: "1"', f'DATUM_REVIEW: "{int(review)}"'),
    ]:
        if src.count(old) != 1:
            raise SystemExit(
                "Submission settings changed. Review the launcher before proceeding."
            )
        src = src.replace(old, new)
    if src != conf.read_text(encoding="utf-8"):
        conf.write_text(src, encoding="utf-8", newline="\n")
        run(["git", "add", "submission.yaml"], dest)
        run(
            [
                "git",
                "-c",
                "user.name=Datum local",
                "-c",
                "user.email=datum@localhost",
                "commit",
                "-qm",
                "Local evaluation settings",
            ],
            dest,
        )
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "mode", choices=["prepare", "check", "pilot", "dev", "import", "final"]
    )
    ap.add_argument(
        "--kit", required=True, type=Path, help="google-research/ple checkout"
    )
    ap.add_argument(
        "--entry", type=Path, default=Path(__file__).resolve().parent / "Datum"
    )
    ap.add_argument(
        "--work",
        type=Path,
        help="New directory for prepare/check/pilot/dev, existing one for import",
    )
    ap.add_argument(
        "--proxy",
        action="store_true",
        help="Use configured PLE proxy instead of local AI Studio alias",
    )
    ap.add_argument(
        "--model",
        choices=["gemini-4-hydrogen", "gemini-4-neon"],
        default="gemini-4-hydrogen",
    )
    ap.add_argument("--turns", type=int, choices=range(8, 241), default=96, metavar="N")
    ap.add_argument("--no-review", action="store_true")
    ap.add_argument(
        "--task", default="data-center-site-model", help="One dev task for pilot"
    )
    ap.add_argument("--tasks-dir", type=Path)
    ap.add_argument("--trials", type=int, default=1)
    a = ap.parse_args()
    kit, entry = a.kit.resolve(), a.entry.resolve()
    if not (kit / "eval/run.py").is_file() or not (entry / ".git").is_dir():
        ap.error("Expected a PLE checkout and a standalone Datum Git clone.")
    if sys.platform == "win32":
        ap.error("Run inside the Linux filesystem on WSL 2 or a Linux host.")
    if not (shutil.which("uv") and shutil.which("git")):
        ap.error("Install git and uv first.")
    if a.mode != "final" and not a.work:
        ap.error("--work is required for this mode.")
    if a.work:
        base = a.work.resolve()
        if base.is_relative_to(entry):
            ap.error("Keep temporary files outside the entry.")
        out = base / "results"
    env = os.environ.copy()

    def uv(*args):
        run(["uv", "run", "python", *args], kit, env)

    def kitcmd(command, target, *args):
        uv("-m", "kit", command, target, *args)

    if a.mode == "import":
        if (entry / "artifacts").exists():
            ap.error(
                "Entry already has artifacts. Use the kit's import command directly to merge a rerun."
            )
        rec = json.loads((out / "results.json").read_text(encoding="utf-8"))
        if (
            not rec["complete"]
            or len({r["id"] for r in rec["tasks"]}) != 29
            or not all(r["measured"] for r in rec["tasks"])
        ):
            ap.error("Only a complete 29-task run can be imported by this helper.")
        kitcmd("artifacts", entry, "--from", out)
        return
    if a.mode == "final":
        kitcmd("validate", entry)
        kitcmd("artifacts", entry)
        kitcmd("check", entry)
        return
    if a.mode != "prepare":
        if not shutil.which("docker"):
            ap.error("Docker required for live checks.")
        if a.proxy:
            if not all(env.get(s) for s in ("MODEL_PROXY_URL", "MODEL_PROXY_KEY")):
                ap.error("Export MODEL_PROXY_URL and MODEL_PROXY_KEY for proxy runs.")
        else:
            for key in ("MODEL_PROXY_URL", "MODEL_PROXY_KEY"):
                env.pop(key, None)
            if not env.get("GEMINI_API_KEY") and env.get("GOOGLE_API_KEY"):
                env["GEMINI_API_KEY"] = env["GOOGLE_API_KEY"]
            if not env.get("GEMINI_API_KEY"):
                ap.error("Configure GEMINI_API_KEY securely in your environment.")
            if not env.get("JUDGE_BASE_URL") and not env.get("JUDGE_API_KEY"):
                # Fix the judge across AI Studio runs, even when the worker changes.
                env.update(
                    JUDGE_MODEL="gemini-4-hydrogen",
                    JUDGE_BASE_URL="https://generativelanguage.googleapis.com/v1beta/openai",
                    JUDGE_API_KEY=env["GEMINI_API_KEY"],
                )
        if a.mode in {"pilot", "dev"} and not shutil.which("harbor"):
            ap.error("Install Harbor 0.20.0 with websockets first.")
    if a.mode == "pilot" and ("," in a.task or not a.task.strip()):
        ap.error("Select one task for a pilot.")
    if a.trials < 1:
        ap.error("Use positive concurrency.")
    target = prepare(
        entry,
        base,
        ("google-cloud/" if a.proxy else "gemini/") + a.model,
        a.turns,
        not a.no_review,
    )
    kitcmd("validate", target)
    if a.mode == "prepare":
        return
    kitcmd("check", target)
    if a.mode == "check":
        return
    flags = ["--trials", a.trials, "--out", out]
    if a.mode == "pilot":
        flags += ["--tasks", a.task]
    if a.tasks_dir:
        flags += ["--tasks-dir", a.tasks_dir.resolve()]
    uv("eval/run.py", target, *flags)
    kitcmd("artifacts", target)


if __name__ == "__main__":
    main()
