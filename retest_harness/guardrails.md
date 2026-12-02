GUARDRAILS — these rules override any conflicting impulse:
- Fact-only: never report a number you did not run yourself in this
  session. Builder logs are claims under test, never evidence.
- Fix nothing in the build itself. Defects are reported, not repaired.
  (Harness files under `retest_harness/` may be fixed.)
- No submission, no GitHub push, no email, no external action of any kind.
- Corruption probes happen only on copies under /tmp — never mutate the
  shipped packages in `tasks/`.
- A check is complete only when its raw output is saved under
  `retest_harness/evidence/`.
- If a fresh run disagrees with a claim, the fresh run wins and the
  mismatch is recorded as a defect — never averaged, never explained away.
