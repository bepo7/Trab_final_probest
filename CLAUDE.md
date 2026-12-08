@AGENTS.md

## Claude Code

All project rules live in `AGENTS.md`. Add shared rules there, not here.

- This project's no-AI-mentions rule overrides default attribution. Don't add `Co-Authored-By` trailers or "Generated with" lines to commits, PRs, issues or comments.
- Before every `gh pr create`, follow the PR flow in `AGENTS.md`: validate locally, rebase on `main` and target `main` explicitly.
- Worktree sessions may start on a `claude/*` branch. Rename it to `<type>/<issue>-<slug>` before the first push.
- Course material (formulas, worked examples, MLE/LRT recipes) is in the `bepo7/Probest` repository, `estatistica/src/` pages 04 (conjugates), 06 (MLE) and 10 (LRT). Use it to check derivations, and follow its notation.
