# Slide Outline — Coding Task Factory (submission deck)

Full slide-by-slide content with speaker notes lives in `DECK.md`;
this is the one-line-per-slide map.

1. **Title** — Coding Task Factory · Innodata AI Hackathon, Challenge 01 · Karan Chhunchha
2. **The problem** — Agent benchmarks starve for realistic, verifiable tasks; unverified generated tasks poison evaluation.
3. **The idea** — A factory, not a folder of tasks: mine a real repo → generate task packages → prove each one valid.
4. **Base repo** — pallets/click, baseline commit 08b803cf32ceb2ae6a772c62d5da42757a897d44; mined surface: 151 public symbols + 43 test files.
5. **Architecture** — miner (any src-layout repo) → catalog (tasks as data) → patch generation via git diff → repo-parameterised Harbor emitter → validator + independent harness.
6. **Harbor packaging** — instruction.md / task.toml / environment / solution (oracle) / tests (verifier → reward.txt), v0.25.x conventions.
7. **The validity protocol** — three gates: fail-before, pass-after, regression — run at generation AND by an independent from-disk harness. No gate, no package.
8. **The 8 tasks** — truncate_middle · SeparatedList · Result line views · write_table · Group aliases · EnumType · Spinner · Group default command (hard) — seven subsystems of Click.
9. **Results (real runs)** — Click: 8/8 VALID twice over; 43 feature tests; 1,542 regression passes; factory suite 32/32. Generality: 2/2 VALID; combined 10 packages, 54 feature, 1,944 regression.
10. **Generality proof** — same machinery on pallets/itsdangerous @ 672971d6: 2 tasks, both VALID both ways; the two Click-shaped assumptions found and generalised, Click outputs byte-identical after.
11. **Demo flow** — `factory generate` → harness table → one package opened (spec, patch, evidence) → corrupt a patch on a copy → harness says INVALID.
12. **Honest boundaries** — No Docker in build VM → no Harbor trial claimed; task definition is human-seeded from mined gaps (generation/validation fully automated); Dockerfile expects the base repo as build context.
13. **Why this wins / what's next** — Validity-as-product, reproducibility (pinned baseline, anchored edits, deterministic regeneration), proven reuse across 2 repos; next: Harbor trial run, LLM-proposed candidates through the same gates, difficulty calibration, mutation testing.
