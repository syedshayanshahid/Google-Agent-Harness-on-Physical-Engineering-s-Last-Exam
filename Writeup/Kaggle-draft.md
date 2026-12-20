918da0874a5f5224c591d4335de1fb6677b7080e

**Working draft.** The SHA identifies the source-only build. Replace it with the artifact-bearing commit after validation. The GitHub Project Link, live measurements and two results figures are pending.

# Datum checks the file the engineer will receive

A file can open successfully and still describe a pipe running through a beam. In a controlled example, shifting a coordinate origin by 200 mm changed a 100 mm clearance into a 100 mm overlap. The same two boxes, expressed in different frames, supported opposite conclusions. That observation shaped how I designed Datum for Physical-Engineering’s Last Exam.

Datum pairs Gemini 4 Hydrogen with a WebSocket harness. It asks the model to record the evidence behind important decisions, reopens declared outputs and gives a separate conversation the opportunity to challenge a result. The evidence so far comes from controlled software tests. Dev-set performance remains unmeasured.

## Why reopen the files?

A project can fail at three different points. The agent might miss a requested output, write an unreadable file or use the wrong engineering assumption. These failures need different checks.

The worker records required paths and source references in a checkpoint. When the working context fills, the harness keeps the brief, the latest checkpoint and recent tool exchanges. Removing a tool call also removes its reply. That keeps the model from reading a number without the request that produced it.

When the worker proposes a final response, Datum combines the checkpoint paths with the paths named at delivery. A task-side inspector reopens each file. It checks archive integrity, reads worksheet formulas, records missing cached values and inspects IFC units where the appropriate readers are available. A missing parser reduces what the harness can establish. The inspection record exposes that distinction to the reviewer.

![Figure 1. The harness sends each task operation through the evaluator. A failed inspection or review sends the worker back to the saved deliverable.](01-architecture.png)

For substantial tasks, a fresh conversation sees the assignment, inspection evidence and proposed response. It can trace one important result back to its source, request a repair and inspect the revision. Both conversations use the same model. They can share a misconception, especially if the proposed response anchors the reviewer.

## Engineering reasoning on an offset grid

The [public routing task](https://github.com/google-research/ple/blob/main/eval/README.md#the-dev-set) asks for mechanical and electrical services routed around structure, a cross-aisle and sprinkler heads. The floor tile grid and structural grid have different origins. A model that uses a tile index as a structural coordinate can generate a tidy drawing that misses the obstacle’s true location.

An engineer reviewing this design would first reconcile dimension strings and grid intersections across sheets. I would expect the reviewer to trace a reference point through the model’s placement hierarchy, verify a second point away from the origin, and distinguish clearance around insulation from distance to the pipe centreline. That is the proposed professional comparison for this task. No licensed reviewer has assessed this entry.

Datum asks the worker to identify that coordinate transform before applying a numerical screen. The screen converts every enclosing box to metres, tests for overlap on all three axes and combines positive gaps by Euclidean distance. Its output is a list of candidate pairs. Two angled pipes can have intersecting boxes while their actual surfaces remain clear. A final decision requires checking the true geometry and the required clearance envelope.

In the synthetic test, the first box ends at 1,000 mm. The second starts at 1.1 m. Subtracting a 0.2 m origin offset moves that start to 0.9 m. The screen flags the resulting overlap. It cannot infer which origin is correct. That decision still requires the drawings.

## What failed in controlled tests

A simple existence check would have accepted six of seven defective fixtures. Six paths existed, including an empty file, a PDF missing its end marker, an incomplete IFC exchange file, a bad ZIP, malformed JSON and invalid Python. The seventh path was missing. The inspector rejected all seven. This deliberately constructed test measures specific detection rules. It says little about their frequency on real projects.

A second test supplied a readable report with a factor-of-1,000 error. A scripted reviewer requested a change from 3,000 m to 3 m after checking a 3,000 mm reference. The worker corrected the file and the reviewer reopened it. This establishes that a correction can travel through the loop. The live experiment must establish how often the model notices such an error unaided.

**Dev analysis pending.** Insert Figure 3 and trace two actual failures from the verifier evidence to the earliest wrong decision. Include one attempted fix that did not help. Compare identical budgets with and without review, reporting regressions as well as recoveries.

## Does the approach transfer?

The model client reads its endpoint and model identifier from the evaluator. File checks and geometry calculations are independent of the model. The planned comparison holds the task revision, judge, prompt and turn ceiling fixed across two models. Comparing task by task will show whether a similar mean conceals different strengths.

**Comparison pending.** Insert the measured model, judge, mean score, estimated cost and paired wins, ties and losses for each complete run. Identify the model that produced the committed artifacts. A second Gemini variant would test transfer within one family. A different family would support a stronger claim.

## What does verification cost?

The default budget is 96 model turns across writing and review. Each of at most two reviewer conversations can consume nine turns. Short text jobs can bypass review. Images leave the history after one follow-up, so the model must reopen a crop when it needs to inspect a detail again.

I would compare 24, 48 and 96 turns on the same 29 tasks. Each point in Figure 2 should show mean normalized score against mean estimated model cost per task. The estimate prices uncached input, cached reads and generated tokens separately using [Google Cloud’s published rates](https://cloud.google.com/model-garden/pricing). The local judge and infrastructure are excluded.

**Scaling results pending.** Insert Figure 2, report the marginal score gain and additional cost between adjacent budgets, and state whether the evidence supports a plateau. Report any unmeasured tasks separately before drawing a conclusion.

*Draft text and original figures licensed under CC BY 4.0. Code licensed under Apache 2.0.*
