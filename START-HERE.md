# Datum · PLE entry

**Source commit** `918da0874a5f5224c591d4335de1fb6677b7080e`  
**Submission state** · Development build. The 29-task evaluation, final commit, GitHub link and Kaggle submission are outstanding.

[Open the repository guide](Datum/README.md) · [Read the draft](Writeup/Kaggle-draft.md) · [Cover](Writeup/cover.png) · [Architecture](Writeup/01-architecture.png)

The code in `Datum/` is a standalone Apache-2.0 Git checkout. `Datum.bundle` carries the same Git commit for a clean Linux clone. Keep the writeup and analysis files outside that checkout. The competition requires unpacked artifacts inside the final repository.

## Validation record

| Check | Observed result |
|---|---|
| Official kit configuration | Passed for `google-cloud/gemini-4-hydrogen` |
| Python 3.12.7 with just the server dependencies | 17 tests passed. Four optional readers skipped |
| Python 3.13.3 with the optional readers | 21 tests passed, including real files created with openpyxl, PyMuPDF, IfcOpenShell and ezdxf |
| Local Linux protocol exercise | Passed the kit’s file instruction, random MCP word retrieval over SSE and cancellation with a scripted model. The test used the official frame validators, a read-only root, UID 1000, 2 CPUs and 4 GB |
| Reporting script | A temporary fixture verified the token arithmetic, plot generation, paired table and refusal of partial results. No fixture scores are included |
| Entry preparation | Kit parser accepted the AI Studio clone, sponsored clone and a reduced-budget Neon clone |
| Full `kit check` and `eval/run.py` | Stopped at missing local model proxy settings. No paid API calls or live judge scores |
| `kit artifacts` | Refused the missing folder. 0 of 29 tasks exported |

After the Linux protocol exercise, Docker Desktop lost its connection to the engine. The separate test of the install command in a fresh Linux container could not start. The final checkout passed the three scripted protocol tests again on the host. A full build and a live model response still need verification.

## Run on Linux or WSL 2

Use the Linux filesystem with a working Docker daemon, Git, uv, and Python 3.11+. On this Windows host only the Docker-managed WSL distribution was available. Use a normal development distribution or a Linux machine. The [evaluation guide](https://github.com/google-research/ple/tree/main/eval) describes resource requirements. Allow at least 6 CPUs, 16.25 GB of Docker memory and sufficient free space for large world images. Run the following in a fresh Linux directory containing a copy of `Datum.bundle`, `run_ple.py` and the `Writeup` directory. If a clean Linux checkout already exists, skip the first line.

```bash
git clone Datum.bundle Datum
git clone https://github.com/google-research/ple.git ple
git -C ple checkout 5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2
uv tool install harbor==0.20.0 --with websockets
python3 run_ple.py prepare --kit ple --work experiments/preview
```

`prepare` creates a clone and validates its configuration. It makes no model calls. Each experiment uses a fresh directory. The launcher evaluates committed code. Commit any intended changes before starting an experiment.

### Credentials and costs

Rotate the previously shared key in [Google AI Studio](https://aistudio.google.com/apikey). Keep keys outside Git, chat, screenshots and command-line arguments. The launcher accepts `GEMINI_API_KEY` or `GOOGLE_API_KEY` for local development only. The dev set requires approved [Hugging Face dataset access](https://huggingface.co/datasets/google/physical-engineerings-last-exam) and a read token or existing authenticated session. Bash can read secrets from hidden prompts without embedding them in shell history.

```bash
read -rsp 'New AI Studio key ' GEMINI_API_KEY && echo
read -rsp 'Hugging Face read token ' HF_TOKEN && echo
export GEMINI_API_KEY HF_TOKEN
```

All live checks and experiments can incur charges. Set appropriate provider quotas and check the cost of a pilot first. A turn ceiling does not enforce a dollar budget. The AI Studio path uses `gemini/gemini-4-hydrogen` in the experiment clone and defaults to Gemini 4 Hydrogen as the local judge. If a separate judge is configured, verify the destination, key and model before running. Always disclose the actual `judge_model` in the results.

### Pilot, full dev run and import

```bash
python3 run_ple.py pilot --kit ple --work experiments/pilot --turns 24
python3 run_ple.py dev --kit ple --work experiments/h96
python3 run_ple.py import --kit ple --work experiments/h96
```

Run each step only after reviewing the previous result. The live modes run `kit check` before evaluation. To preserve the exact sponsored configuration throughout, set `MODEL_PROXY_URL` and `MODEL_PROXY_KEY` for a configured [model proxy](https://github.com/google-research/ple/blob/main/docs/models.md) and add `--proxy` to the pilot and dev commands. This is the preferred route for matching the submitted tree digest. The local AI Studio alias changes the experimental clone’s YAML, so importing that run can warn about a digest difference. Document that model alias in the writeup. Never edit the manifest or task files. Import only the complete reference run, with review enabled at 96 turns.

### Comparisons and figures

When cost permits, repeat the dev command with distinct work directories. Use `--turns 24` and `--turns 48` for the budget sweep, `--no-review` at 96 turns for the ablation, and `--model gemini-4-neon` at 96 turns for a second model. Keep the judge and dataset revision fixed. For a different model family, use a separate kit-compatible clone and explicitly set the same judge. Do not merge the experimental outputs into the reference entry.

```bash
uv run --with matplotlib --with pyyaml python Writeup/figures.py \
  --kit ple --out Writeup/measured \
  --run "Hydrogen 96" experiments/h96/results/results.json \
  --run "Hydrogen 48" experiments/h48/results/results.json \
  --run "Hydrogen 24" experiments/h24/results/results.json \
  --run "Hydrogen without review" experiments/no-review/results/results.json \
  --run "Neon 96" experiments/neon/results/results.json
```

Omit any comparison run that has not been completed. A single run produces one point and cannot establish a plateau. Figure 3 uses the first run only. The table reports paired task wins, ties and losses. Use `task-review.csv` to record evidence for root causes. Scores alone cannot identify an engineering error.

The script uses the [global standard Model Garden rates](https://cloud.google.com/model-garden/pricing) checked on 20 December 2026. The default uncached input, cached read and output prices per million tokens are USD 1.50, 0.075 and 7.50 for Hydrogen and USD 3, 0.15 and 15 for Neon. These are reference estimates for reported usage, excluding judging, infrastructure, unreported retries, cache-write premiums and account-specific discounts. Update rates with `--rates rates.json` for other pricing, a JSON object keyed by bare model ID with arrays of three prices in the order above. Report actual paid costs separately if available.

## Final checks

Review the exported files for sensitive information. If any must change, fix the generator and rerun. From the same directory, with the sponsored proxy configured, use the kit on the committed entry.

```bash
git -C Datum add -A
git -C Datum commit -m "Include PLE dev artifacts with Datum"
python3 run_ple.py final --kit ple
git -C Datum rev-parse HEAD
```

Require the kit’s `ready to submit` verdict. Replace the draft SHA with the final 40-character SHA. Publish that commit to the intended GitHub project and add its URL under Project Links. Complete the draft’s live analysis and figures, remove the working notes, and upload the cover separately. Review the [Kaggle submission page](https://www.kaggle.com/competitions/physical-engineerings-last-exam/writeups) and submit the writeup before the deadline. A saved draft does not count as a submission.
