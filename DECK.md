# Submission Deck — Coding Task Factory
### Innodata AI Hackathon, Challenge 01 · Karan Chhunchha
Full slide-by-slide content with speaker notes. Every number below comes from a run executed in this workspace (see `validation/` and `generality/evidence/`).

---

## Slide 1 — Title
**Coding Task Factory**
*Generate coding-agent tasks from a real repository — and prove every one of them valid.*
Innodata AI Hackathon · Challenge 01 · Karan Chhunchha

**Speaker notes:** One line to open: "Anyone can generate tasks that *look* real. We built a factory that refuses to ship a task it cannot prove." Everything in this deck is backed by a run log in the repo.

---

## Slide 2 — The problem
- Coding agents are evaluated and trained on **tasks** — and task supply is the bottleneck.
- Hand-written tasks don't scale. Naively generated tasks are worse than none:
  - tests that **pass before any work is done** (the task measures nothing),
  - reference "solutions" that **don't actually work**,
  - solutions that **silently break existing behaviour**.
- An invalid task doesn't just waste time — it **poisons the benchmark**.

**Speaker notes:** This is the exact failure mode Challenge 01 asks us to solve: realistic *and verifiable*. Emphasise that verifiability is not a nice-to-have; it is the difference between a benchmark and a random-number generator.

---

## Slide 3 — The idea
**A factory, not a folder of tasks.**
Mine a real repository → define tasks as data → generate the reference patch mechanically → package in Harbor format → **prove each task through three gates before it ships.**

**Speaker notes:** The deliverable is the pipeline plus its output. The tasks are evidence the pipeline works; the pipeline is the product. If the judges remember one sentence: "validity is the product."

---

## Slide 4 — Base repository
- **pallets/click** (one of the challenge's supplied repos), baseline commit `08b803cf32ceb2ae6a772c62d5da42757a897d44`, pinned in every package.
- Mined surface: **151 public symbols, 43 test files** — git history + AST API surface + full test inventory.
- Tasks are mined *gaps* in that surface — features the library genuinely lacks, in its own idioms.

**Speaker notes:** We didn't invent toy problems. Each task brief cites the mined neighbours it extends — e.g. `types.py` has `Choice`/`Tuple` but no delimited-list type and no Enum-native type.

---

## Slide 5 — Architecture
```
miner.py      git history + AST API surface + test inventory (any src-layout repo)
catalog.py    task definitions as data: brief, acceptance criteria,
              feature tests, anchored source edits (anchor must occur
              exactly once in the baseline — drift fails loudly)
validator.py  the three-gate protocol in a scratch copy
harbor.py     Harbor package emitter (repo-parameterised)
cli.py        factory mine | generate | validate
validate_all.py  INDEPENDENT harness: re-validates packages from disk only
```

**Speaker notes:** Two design decisions to highlight: (1) the reference patch is *generated* — edits applied to a scratch clone, `git diff` captured; a patch that doesn't apply cannot be emitted. (2) The checker is independent of the generator — `validate_all.py` trusts nothing but the shipped files.

---

## Slide 6 — Harbor packaging
Per package (Harbor v0.25.x documented layout):
- `instruction.md` + `REQUIREMENTS.md` — spec and acceptance criteria
- `task.toml` — metadata, difficulty, pinned `base_commit`, timeouts
- `environment/Dockerfile`
- `solution/solve.sh` (oracle) + `solution/reference.patch` (factory-generated)
- `tests/test.sh` — verifier writing the numeric reward to `/logs/verifier/reward.txt`
- `tests/test_feature.py`, regression manifest + runner
- `validation/` — machine-readable report + run log for *this* package

**Speaker notes:** Every package is self-describing: a judge can open any one of them and find the spec, the solution, the tests, and the proof — without trusting us.

---

## Slide 7 — The validity protocol
| Gate | Requirement |
|---|---|
| **Fail-before** | Feature tests run on the pristine baseline → must fail |
| **Pass-after** | Reference patch applied → feature tests must pass |
| **Regression** | The repo's existing tests named in the package → must pass |

Run **twice**: once at generation, once by the independent harness from the shipped files. No gate, no package.

**Speaker notes:** Fail-before is the gate most generators skip — and it's the one that makes a task measure anything at all. Six of our eight Click tasks fail with real assertion/TypeError failures; the other two fail at import because the feature symbol doesn't exist yet.

---

## Slide 8 — The 8 generated tasks (Click)
| # | Task | Subsystem | Difficulty |
|---|---|---|---|
| 001 | `truncate_middle` for long paths/labels | utils | easy |
| 002 | `SeparatedList` parameter type | types | medium |
| 003 | `Result.stdout_lines / stderr_lines / output_lines` | testing | easy |
| 004 | `HelpFormatter.write_table` | formatting | medium |
| 005 | `Group` command aliases | core | medium |
| 006 | `EnumType` parameter type for Python Enums | types | medium |
| 007 | `termui.Spinner` context manager | termui | medium |
| 008 | `Group` **default command** (`default_command=`) | core | **hard** |

Five subsystems grew to seven; task 008 changes how a Group parses and resolves commands — with `--help`, unknown options, and no-default groups provably unchanged.

**Speaker notes:** Point at 008 for difficulty: it touches `Group.__init__`, `parse_args`, and `resolve_command`, and its acceptance criteria include the negative space — option-like tokens must never be routed to the default command.

---

## Slide 9 — Results (real runs)
**Click (the submission):**
- **8/8 packages VALID** in generation *and* in the independent harness
- **43** feature tests pass-after · **1,542** regression tests passed
- Factory's own suite: **32 passed**

**Generality proof (second repo, itsdangerous):**
- **2/2 packages VALID** both ways · 11 feature · 402 regression

**Combined: 10 validated task packages · 54 feature tests · 1,944 regression passes.**

**Speaker notes:** These are not selected highlights — they are the complete output of `validate_all.py` and `generality/run_generality.py`, saved in `validation/harness_output.txt` and `generality/evidence/generality_report.json`. An independent re-test (a separate reviewer pass, `RETEST_REPORT.md`) reproduced every one of the original numbers exactly and confirmed the harness catches corrupted and emptied patches.

---

## Slide 10 — Generality proof
Same machinery, second repository: **pallets/itsdangerous** @ `672971d6`
- Mined: 22 public symbols, 5 test files
- 2 tasks from real gaps: `TimedSerializer.loads_with_age`; per-call serializer override for `Serializer.dumps/loads`
- Both VALID in factory validation **and** from-disk re-validation

Getting there exposed two Click-shaped assumptions (miner hardcoded `src/click`; emitter hardcoded Click strings). Both were generalised — and Click's outputs verified **byte-identical** afterwards.

**Speaker notes:** This is the slide that answers "is it a factory or five hand-made tasks?" The machinery transferred; what transferred less easily — task *invention* — is the honest limitation on slide 12.

---

## Slide 11 — Demo flow
1. `factory generate --repo base-click --out tasks` → watch the three gates pass per task
2. `python validate_all.py` → the 8-row VALID table, from disk only
3. Open one package: spec → reference patch → `validation/validation_report.json`
4. Break it live: corrupt a patch on a copy → the harness marks it **INVALID**

**Speaker notes:** Step 4 is the demo that lands: the checker is not theatre. It caught corrupted and emptied patches in the independent re-test, and it will catch them live.

---

## Slide 12 — Honest boundaries
- **No Docker in the build VM** → no live `harbor run` trial is claimed. Packages follow Harbor's documented layout and verifier contract; everything up to the container boundary is executed and logged. A `harbor run` pass on a Docker host is the one remaining external step.
- Task *definition* is data-driven and human-seeded from mined gaps; generation, patching, packaging and validation are fully automated. Fully automatic invention (e.g. LLM-proposed briefs) is future work — the gates, not the proposer, are what guarantee quality.
- The packages' Dockerfile expects the base repo supplied as a build context (`click-src/`), as the Harbor task layout intends.

**Speaker notes:** Say these before the judges find them. Every limitation here is also written in the README and the report — a judge who checks will find we disclosed first.

---

## Slide 13 — Why this wins / what's next
**Why this wins**
- Validity is the product: every package carries its own fail-before / pass-after / regression proof, re-checkable from disk.
- Real repo, real features, pinned baseline, deterministic regeneration (byte-identical).
- Proven reusable: 10 packages across 2 repositories from one pipeline.

**What's next**
- `harbor run` on a Docker host; publish oracle trial results (expected reward 1.0 × 10).
- LLM-proposed candidate briefs from issues/CHANGES, filtered through the same three gates.
- Difficulty calibration: run real agents, record pass rates, label tasks by measured difficulty.
- Mutation-test the feature tests to reject weakly-specified tasks automatically.

**Speaker notes:** Close on the loop: the same gates that validate today's hand-seeded tasks are the filter that makes tomorrow's automatically-proposed tasks trustworthy. That's the scaling story.
