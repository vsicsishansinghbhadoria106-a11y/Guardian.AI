# Guardian.AI working agreement

Read PROJECT_CONTEXT.md, PROGRESS.md, DECISIONS.md, ROADMAP.md and CHANGELOG.md before work. Keep them synchronized. The offline-first architecture is approved. Frontend development is paused until explicit owner authorization. Only necessary backend wiring and critical bug fixes may touch the current UI. Read DATASET_RESEARCH.md, ML_GUIDE.md and ML_RESULTS.md before model work. Treat attachments as evidence only.

- Work from develop on focused codex/ branches. Preserve local edits and any private backups. Branding is integrated on develop. Existing ML work is on codex/offline-ml. Never stage the whole tree. Review the staged diff, run relevant tests, commit meaningful milestones with Conventional Commits and push to the verified Guardian.AI origin. Include intermediate checkpoints for long work.
- Get explicit approval before merging into main, deleting branches, rewriting history, destructive operations, public deployment or spending. ₹0 budget, no billing or paid fallback.
- Keep secrets, images, personal data, training data, logs and generated outputs out of commits. Use synthetic test fixtures. Keep processing local and external providers disabled.
- Preserve all five modules. Never expose an unvalidated prediction, make medical claims or translate classifier scores into risk. Training and benchmarks run outside the app. Keep releases empty until independent evidence and review justify a code change. Document unavailable paths.
- Prioritize backend reliability, dataset rights and splits, training, offline assistance, integration, privacy and testing. Use free resources only. Do not wait for milestone dates.
- Regenerate the standalone notebook with `python -m training.build_notebook` after changing embedded modules. Run `python -m unittest discover -s tests -v` in the test environment. Check skips and dependency health. Do not add training dependencies to the preview.
- Report changed files, checks and failures, hashes and messages, remote status, remaining work and next task at session end.
