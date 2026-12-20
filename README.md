# Datum

Datum is an autonomous engineering agent for [Physical-Engineering’s Last Exam (PLE)](https://github.com/google-research/ple). It pairs Gemini 4 Hydrogen with tools for reading project files, running calculations and checking the deliverables the evaluator will grade.

**Development status** · The official kit accepted the configuration, and all 21 local tests passed with the optional file readers installed. The WebSocket and MCP tests used scripted model responses. The 29-task dev set has yet to run, so there is no benchmark score or submission-ready `artifacts/` directory.

[Setup and validation record](START-HERE.md) · [Kaggle writeup draft](Writeup/Kaggle-draft.md) · [Experiment launcher](run_ple.py)

## Quick start

Run the commands below in Bash from the directory containing this README. Use Git, Python 3.12 and [uv](https://docs.astral.sh/uv/). On Windows, use a Linux development distribution under WSL 2 for the competition kit.

If you unpacked the development ZIP, restore the standalone Git repository from the included bundle. Skip this step if you already have a `Datum/` checkout.

```bash
git clone Datum.bundle Datum
```

Run the core tests without Docker or a model key. The first run may download Python dependencies.

```bash
(
  cd Datum || exit 1
  uv run --no-project --python 3.12 --with-requirements requirements.txt \
    python -m unittest discover -s tests -v
)
```

With the base dependencies, expect 17 tests to pass and four optional format tests to skip. To exercise PDF, Excel, DXF and IFC files as well, add `--with pymupdf --with openpyxl --with ezdxf --with ifcopenshell` before `python` in the command above.

## How Datum checks its work

![Datum records the task requirements, builds the files, reopens them and routes defects back for repair. The evaluator mediates access to the task container.](Writeup/01-architecture.png)

The worker keeps a checkpoint of output paths, source references, units and open questions. When the conversation grows too long, Datum drops older tool calls together with their replies and retains the checkpoint.

At handoff, Datum reopens the files named in the checkpoint and final response. It can catch missing outputs, malformed archives, broken spreadsheet references and invalid Python. If the task lacks a required reader, the inspection report identifies the checks it could perform.

For substantial tasks, a fresh conversation with the same model reviews the saved outputs and can request repairs. The default budget allows 96 turns across the worker and up to two reviews. Short tasks and tasks near their deadline can skip review.

### Try a clearance check

This example uses only the Python standard library. A beam ends at 1,000 mm and a duct starts at 1.1 m. Their 100 mm gap falls below the example’s 150 mm requirement.

```bash
(
  cd Datum || exit 1
  python3 - <<'PY'
from clearance import screen

boxes = [
    {"id": "beam", "unit": "mm", "lo": [0, 0, 0], "hi": [1000, 300, 300]},
    {"id": "duct", "unit": "m", "lo": [1.1, 0, 0], "hi": [1.5, 0.2, 0.2]},
]
result = screen(boxes, clearance_mm=150)
print(result["below_clearance"], result["examples"][0]["gap_mm"])
PY
)
```

Expected output is `1 100.0`. The screen converts units and compares axis-aligned boxes. The caller must first put the objects in the same coordinate frame. Check flagged pairs against the actual shapes, insulation and intended connections before drawing an engineering conclusion.

## Run a PLE experiment

Clone the official kit alongside `Datum/` and validate the sponsored configuration. These commands use the kit revision tested during development and make no model calls.

```bash
git clone https://github.com/google-research/ple.git ple
git -C ple checkout 5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2
(cd ple && uv run python -m kit validate ../Datum)
```

Live evaluation requires a working Docker engine, Harbor, [approved access to the dev set](https://huggingface.co/datasets/google/physical-engineerings-last-exam) and a model endpoint. Configure credentials in your environment and keep them out of Git. **Live checks, agent calls and judging can incur charges.**

| Run mode | Configuration |
| --- | --- |
| Local AI Studio | Set `GEMINI_API_KEY` or `GOOGLE_API_KEY`. The launcher switches the experiment clone to `gemini/gemini-4-hydrogen`. The default local judge is Hydrogen. |
| Sponsored configuration | Set `MODEL_PROXY_URL` and `MODEL_PROXY_KEY` and pass `--proxy`. The clone retains `google-cloud/gemini-4-hydrogen`. |

Supply `HF_TOKEN` through the environment or use an authenticated Hugging Face session. Start with a single task to check access and cost.

```bash
uv tool install harbor==0.20.0 --with websockets
python3 run_ple.py pilot --kit ple --work experiments/pilot --turns 24
```

The launcher clones the committed source into a fresh work directory for each experiment. The default pilot runs `data-center-site-model`. Inspect `experiments/pilot/results/results.json` before starting a full run. Use a new directory when repeating an experiment.

## Generate and verify the submission

The following commands use the sponsored configuration and require the local model proxy. Run the import only after all 29 tasks have measurements.

```bash
python3 run_ple.py dev --proxy --kit ple --work experiments/h96
python3 run_ple.py import --kit ple --work experiments/h96
uv run --with matplotlib --with pyyaml python Writeup/figures.py \
  --kit ple --out Writeup/measured \
  --run "Hydrogen 96" experiments/h96/results/results.json
```

The import uses the official kit to populate `Datum/artifacts/`. Leave the generated files and manifest intact. The reporting script produces a score-versus-cost plot, a task outcome breakdown, a comparison table and a CSV for reviewing failures. Add a `--run` argument for each additional complete run using the same judge and dataset revision.

Review the exported files for sensitive data, commit them with the harness, then run `python3 run_ple.py final --kit ple`. Look for `ready to submit` and obtain the final commit with `git -C Datum rev-parse HEAD`. See [the submission checklist](START-HERE.md#final-checks) for the GitHub and Kaggle steps.

## Project map

| Path | Purpose |
| --- | --- |
| `Datum/serve.py`, `Datum/taskbridge.py` | WebSocket server, task operations, MCP requests and cancellation |
| `Datum/harness.py`, `Datum/model.py` | Worker and reviewer conversations, context management, model retries and usage reporting |
| `Datum/actions.py`, `Datum/inspection.py`, `Datum/clearance.py` | File tools, format checks and geometric screening |
| `Datum/submission.yaml` | Sponsored model, install command, server command and turn limits |
| `Datum/tests/` | Local regression tests and optional file round trips |
| `run_ple.py`, `Writeup/` | Experiment launcher, reporting tools and competition materials |

## License

The harness uses the Apache License 2.0. See `Datum/LICENSE` and `Datum/NOTICE` for terms and attribution. Engineering deliverables require professional review before real-world use.
