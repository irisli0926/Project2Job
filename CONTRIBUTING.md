# Contributing

Bug reports with a small, synthetic example help most. Never attach a real
resume, job application, or private project.

## Making a change

1. Read `AGENTS.md` for the product rules and scope.
2. Edit `skill/`, `schemas/`, or `src/`. Do not edit `plugins/`; it is generated.
3. Add a test. A behavior change also needs an eval case.
4. Run:

   ```bash
   make plugin validate test
   ```

The suite must pass on Python 3.9 with no packages installed.

A change that makes the product claim more than its evidence supports will not be
merged, even when the output reads better.
