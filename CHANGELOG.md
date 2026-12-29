# Changelog

## Unreleased

First public version. Tested with Claude Code 2.1.314 on macOS with Python 3.14.

- Seven agents named after *The Office* (US): Erin explores, Oscar researches, Jim plans the technical approach, Pam designs the interface, Darryl implements, Creed tests, Dwight reviews. Michael is the main session.
- Five commands: `/factory`, `/quickfix`, `/research`, `/onboard`, `/newproject`.
- Four hard stops per feature; commit, push, migrations and deploys always need their own approval.
- Guards: secret-file denies, consequential-command asks across thirty tools, per-agent edit scope and shell allowlists for twelve ecosystems, a shell policy that looks through wrappers. Guards fail closed, including when the guard itself cannot run.
- Installer: global or local target, interactive dialogue, per-target manifest, exact uninstall that keeps post-install edits; the user's `CLAUDE.md`, model and plugins are never replaced.
- Jim plans on Fable by default (was Opus with Fable on request); Michael stays on Opus.
- Michael continues the same Darryl, Pam and Creed for follow-up work on a feature (scope extensions, fixes, design changes, test re-runs); Dwight always starts fresh.
- `/factory` stops instead of overwriting another unfinished plan's `active-scope.json`; the README explains running two features at once with git worktrees.
- New model tiers: Erin on Haiku (Sonnet for a multi-area map); Pam and Darryl on Sonnet, with Opus for a new visual direction (Pam) or high-risk work (Darryl).
- Dwight on Opus with no Fable; a re-review of fixed hunks runs on Sonnet at medium effort, unless a fixed finding was critical. The final read is skipped when nothing changed since his last review.
- Every agent file sets an explicit `effort:` (Erin, Oscar, Pam, Darryl, Creed medium; Jim and Dwight high); the run-only Haiku Creed pass uses low.
- Decision round in `/factory`'s plan stage: facts are looked up by Erin or Oscar, only consequential decisions go to the user, one numbered round at a time with a recommended answer each; answers are recorded with the user's words and date, open ones become named assumptions listed at Gate 1. Jim and Pam return decisions in that format; the spec template gains an Open questions table and an Assumptions section.
- Lean code: Erin lists reuse candidates, Jim prefers the approach with the least new code and names what he left out, the plan drops tasks no criterion needs, Darryl writes the least code that fully does each task without skipping planned work, and Dwight flags code the spec did not ask for.
- `/quickfix` follows the same rules: the same size line as `/factory`'s triage (one clear cause, ≤3 files, no design choice; anything larger goes to `/factory`), decisions with a recommended answer (more than two means `/factory`), the lean-code rule with the cause fixed once in shared code, and `/factory`'s re-review model for fixed hunks.
- Fix: the shell policy and the agent guard now see through RTK's global flags and every RTK subcommand that runs another command (`proxy`, `bypass`, `err`, `test`, `summary`, nested too); `rtk run` is judged like `sh -c`. Before, `rtk bypass git push`, `rtk err git push` and similar forms skipped the approval prompt, and `rtk run "cat .env"` skipped the secret-file block.
- Faces in the chat: the install now includes `factory-faces`, a mod that shows Michael's face above his replies and a card with the face, task and status for each agent run. The installer copies binary files, and uninstall also removes the types Claude Code generates inside the mod.
- Fix: an agent started together with other calls keeps its face card when the app folds those calls into one line.
- Characters: Michael talks like Michael Scott through an output style, and each agent has a voice of its own. Michael can add a line of small talk to a handoff, the agent can answer in the first line of its report, and the face card shows that line. Approvals, findings, results, code and planning files stay plain. The installer sets the output style only when the user has none.
- Fewer and shorter test runs: the plan names the tests and their number before Gate 1, each edge case is marked `test`, `by hand` or `not tested`, one test may cover several cases, and fixes run only the failed and related tests.
- Tests follow the customer and the damage: the customer's use of the feature is tested first, what could leak data, charge wrongly, lose data or let someone in always gets a test, and rare cases with little damage are written down without one. A review finding gets a test only when it is a real bug on a realistic path or belongs to that always-test group.
- One final run in two parts: all quick tests, lint, types and the feature's own browser tests before the commit; all browser tests once in the pull request, which must be green before the merge. Without such a pull request check, or when the whole suite takes only a few minutes, the whole suite runs once before the commit.
- Fewer repeats: only a test that failed by chance is repeated, alone and three times, once its cause is fixed; a long test run is started once.
- `/tdd` runs the related tests after each step instead of the whole suite, which waits for the final run before the commit.
- Every face has the same size: the eight pictures share one frame and one head size, in the README and in the chat, and Michael's face above his replies is as tall as the agents' faces.
- Faster features: the plan can split the building into parts that share no file, with one Darryl per part at the same time after a shared base; Michael decides the number and names it at Gate 1. Erin and Oscar start together when both are needed. At Gate 1 the user can approve "build and test" in one go for work that is not high-risk; a build that is not clean still stops at Gate 2.
- Onboarding reviews existing hooks and rules, proposes missing tooling with install commands, and records how the repo keeps its documentation.
