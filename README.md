<p align="center">
  <img src="assets/banner-new.png" alt="That's What We Shipped: a gated, multi-agent workflow for Claude Code" width="100%">
</p>

<p align="center">
  <img alt="Claude Code 2.1+" src="https://img.shields.io/badge/Claude%20Code-2.1%2B-22375A">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-22375A">
  <img alt="Tests: unittest" src="https://img.shields.io/badge/tests-unittest-22375A">
  <img alt="Tested on macOS" src="https://img.shields.io/badge/tested%20on-macOS-22375A">
</p>

<p align="center"><b>Seven agents. Four gates. Zero surprise commits.</b></p>

One orchestrator plans and explains, seven focused agents do the work, and nothing ships without your explicit approval at every stage. **Michael** is your main session and runs the show; **Erin, Oscar, Jim, Pam, Darryl, Creed and Dwight** are the sub-agents. Four of them only show up when a condition holds, so a small fix still involves just three.

## Quick start

```bash
git clone https://github.com/YOUR-USERNAME/thats-what-we-shipped.git ~/thats-what-we-shipped
cd ~/thats-what-we-shipped && python3 install.py
cd ~/path/to/your/repo && claude      # then type: /onboard
```

<!--
  Demo goes here once recorded. Suggested: a /quickfix run that stops at a gate.
  <p align="center"><img src="assets/demo.gif" alt="A /quickfix run pausing at Gate 1" width="100%"></p>
-->

## Meet the office

<table align="center">
  <tr>
    <td align="center" width="25%"><img src="assets/faces/michael.png" width="110" alt="Michael"><br><b>Michael</b><br><sub>your main session<br>plans, gates, explains</sub></td>
    <td align="center" width="25%"><img src="assets/faces/erin.png" width="110" alt="Erin"><br><b>Erin</b><br><sub><code>erin-explorer</code><br>finds the relevant code</sub></td>
    <td align="center" width="25%"><img src="assets/faces/oscar.png" width="110" alt="Oscar"><br><b>Oscar</b><br><sub><code>oscar-researcher</code><br>researches, with sources</sub></td>
    <td align="center" width="25%"><img src="assets/faces/jim.png" width="110" alt="Jim"><br><b>Jim</b><br><sub><code>jim-architect</code><br>plans the technical approach</sub></td>
  </tr>
  <tr>
    <td align="center" width="25%"><img src="assets/faces/pam.png" width="110" alt="Pam"><br><b>Pam</b><br><sub><code>pam-designer</code><br>designs the interface</sub></td>
    <td align="center" width="25%"><img src="assets/faces/darryl.png" width="110" alt="Darryl"><br><b>Darryl</b><br><sub><code>darryl-implementer</code><br>makes approved changes</sub></td>
    <td align="center" width="25%"><img src="assets/faces/creed.png" width="110" alt="Creed"><br><b>Creed</b><br><sub><code>creed-tester</code><br>quality assurance</sub></td>
    <td align="center" width="25%"><img src="assets/faces/dwight.png" width="110" alt="Dwight"><br><b>Dwight</b><br><sub><code>dwight-reviewer</code><br>reviews the real diff</sub></td>
  </tr>
</table>

None of the seven can spawn other agents, each has its own model and turn cap, and what they cannot do is enforced by hooks, not by politeness. Oscar is the only one with web access, and he never edits or runs commands.

## Contents

- **Why** — [Why use it](#why-use-it)
- **Get started** — [Install](#install) · [First run in a repo](#first-run-in-a-repo) · [Daily use](#daily-use) · [Uninstall](#uninstall)
- **How it works** — [What you get](#what-you-get) · [The pipeline](#the-pipeline) · [Enforced vs instructed](#what-is-enforced-what-is-instructed) · [Model policy](#model-policy) · [Where things live](#where-things-live)
- **Going further** — [The per-project kit](#the-per-project-kit) · [Check that it works](#check-that-it-works) · [Maintenance](#maintenance)
- **FAQ** — [Why a script and not a plugin](#why-a-script-and-not-a-plugin) · [Contributing](#contributing) · [License](#license)

---

## Why use it

Plain Claude Code is one assistant with one context. It plans, edits, tests and judges its own work in the same breath, and whether it asks before a commit depends on the prompt.

| Plain Claude Code | With the factory |
|---|---|
| One session does everything | Explore, design, implement, test and review are separate agents with fresh context |
| The author reviews its own diff | An independent reviewer sees only the diff and the test evidence |
| Scope drifts during a task | The implementer can edit only the files approved in the plan; a guard blocks the rest |
| Stage approval is a courtesy | Four hard stops: after plan, implementation, tests, review. Commit, push and deploy each need their own yes |
| "Don't read .env" is a sentence in a prompt | Secret files are denied by permission rules and by a hook that sees through command wrappers |
| Edge cases are whoever remembers them | Every spec carries an edge-case matrix: the planner lists, the implementer handles, the tester tests, the reviewer challenges |
| One model for everything | Cheap models for lookups and routine tests, strong models for implementation and review |

In short: fewer surprises, cheaper tokens, and a paper trail (spec, plan, approvals, test output) for every change.

---

# Get started

## Install

Requirements: Claude Code 2.1 or newer, Python 3.10 or newer, git. The finish banner is macOS-only; everything else works wherever Claude Code runs.

Check what you have:

```bash
claude --version      # 2.1.x or newer
python3 --version     # Python 3.10 or newer
git --version         # any recent version
```

<details>
<summary><b>Missing something? Install guides</b></summary>

**Claude Code**: follow the official [setup page](https://code.claude.com/docs/en/setup), then run `claude` once in any folder to log in.

**Python and git on macOS**

The Python that ships with macOS is older than 3.10, so install a current one. With [Homebrew](https://brew.sh):

```bash
brew install python git
```

Without Homebrew: download the macOS installer from [python.org/downloads](https://www.python.org/downloads/), and install git by running `xcode-select --install`.

**Python and git on Linux**

```bash
sudo apt install python3 git        # Debian, Ubuntu
sudo dnf install python3 git        # Fedora
```

If `python3 --version` prints something below 3.10, your distribution is old; the [python.org downloads page](https://www.python.org/downloads/) has builds and instructions.

**Windows**: not tested. The installer is plain Python, but the hooks and guards are written for a Unix shell. WSL with the Linux steps above is the safest route.

Open a new terminal after installing, then run the three checks again.

</details>

```bash
git clone https://github.com/YOUR-USERNAME/thats-what-we-shipped.git ~/thats-what-we-shipped
cd ~/thats-what-we-shipped
python3 -m unittest discover -s tests -q     # all tests must pass
python3 install.py                           # asks: global or local, which repo, then confirms
```

The installer asks three questions and shows what it will do before writing anything. If you prefer flags:

```bash
python3 install.py --global                    # ~/.claude: every repo on this machine
python3 install.py --local ~/path/to/repo      # <repo>/.claude: this repo only
python3 install.py --local                     # same, for the repo you are standing in
python3 install.py --local <repo> --private    # settings go to .claude/settings.local.json
python3 install.py --dry-run                   # show what would change, write nothing
```

**Global** is the default for your own machine. **Local** is for people who do not want their personal Claude Code setup touched, or who want teammates to get the workflow from the clone.

What the installer does, in both cases:

- Copies the agents, skills and hooks. Merges the permission rules into the settings file, keeping everything you already had. Adds the working rules (global: `~/.claude/CLAUDE.md`; local: `.claude/michael.md`, imported by one line in the repo's `CLAUDE.md`).
- Backs up `settings.json` and `CLAUDE.md` once as `*.pre-factory`.
- Writes a receipt, `.factory-manifest.json`, listing every file it owns. Uninstall uses it.
- Running it again updates in place. Running it twice changes nothing the second time.

> [!NOTE]
> Three things to know about a local install: Claude Code shows the workspace trust dialog once, and project hooks run only after you accept it. A personal skill in `~/.claude/skills/` with the same name wins over the repo's copy. The installer never edits `.gitignore`; with `--private`, ignore `.claude/` yourself.

## First run in a repo

```bash
cd ~/path/to/repo
claude
> /onboard
```

Michael asks two questions (prototype or production? anything off limits?), inspects the repo, and then walks through three choices with you, item by item:

- **Hooks**: each existing hook gets a verdict (keep, fix, retire), and missing ones are suggested where a tool exists to back them: lint on edit, type-check on edit, forbidden patterns.
- **Rules**: the same for `.claude/rules/`, with new rules only where an agent would otherwise get an area wrong.
- **Tooling**: per area, which linter, formatter, type checker and test runner exist; for each missing one, the standard choice for the stack with its install command. You answer install now, later, or no. You run the installs; the factory never does.

Then it proposes the files: a `CLAUDE.md` or a diff to yours, project settings, `.claude/factory.json` (test paths, approved checks, ask commands, the agreed hook entries), the empty planning folders, and optionally the per-project kit. Every file is shown in full and written only after you approve it. On an empty folder it stops and points to `/newproject`, which asks the discovery questions first and offers the same tooling choices.

Then try it on something small:

```
> /quickfix the date picker shows yesterday in UTC+2
```

## Daily use

| Situation | Type |
|---|---|
| Feature or non-trivial change | `/factory <request>` |
| Small, well-understood fix | `/quickfix <symptom>` |
| New repo | `/onboard` |
| Empty folder | `/newproject <one-line idea>` |
| Unfinished plan from another session | `continue docs/planning/plans/<name>.md` |
| Commit, push, PR, migration, deploy | ask for it explicitly; it is never part of a stage |

Monitoring: the terminal, the plan file's ticks and approvals table, and the banner.

## Uninstall

```bash
python3 install.py --uninstall                  # global
python3 install.py --uninstall --local <repo>   # local
python3 install.py                              # or choose "3) remove" in the dialogue
```

Uninstall deletes the files on the receipt, restores `settings.json` (and the global `CLAUDE.md`) from the pre-install backup or deletes them if the install created them, and drops the import line from a local `CLAUDE.md`. Files you added under `.claude/` are not touched. If you edited the settings file after installing, your version is kept as `*.factory-removed`.

Your own work stays: `docs/planning/` with its specs and plans, anything `/onboard` wrote with your approval, and the repo's own `CLAUDE.md` content.

---

# How it works

## What you get

**Five commands**

| Command | Use it for |
|---|---|
| `/factory <request>` | A feature or any non-trivial change. The full pipeline with all gates |
| `/quickfix <symptom>` | A small, well-understood fix. Same gates; Michael implements, Dwight reviews |
| `/research <question>` | A sourced brief from Oscar: options, trade-offs, verified in official docs versus claimed elsewhere. Writes nothing unless you ask to save it |
| `/onboard` | An existing repo: inspect it, review hooks and rules, name missing tooling with install commands, propose `CLAUDE.md`, settings and planning folders; write only what you approve, install nothing |
| `/newproject <idea>` | An empty folder: questionnaire, design, brief and scaffold plan |

**Seven agents**, each with its own tool list, model and turn cap. None can spawn other agents.

| Agent | Model | Called when | Can do | Cannot do |
|---|---|---|---|---|
| <img src="assets/faces/erin.png" height="40" alt=""><br>`erin-explorer` | Sonnet, Haiku for a lookup | every non-trivial task | read, search | run commands, edit |
| <img src="assets/faces/oscar.png" height="40" alt=""><br>`oscar-researcher` | Sonnet | the task touches unfamiliar tech, or you ask | read, search the web, fetch pages, library docs | run commands, edit |
| <img src="assets/faces/jim.png" height="40" alt=""><br>`jim-architect` | Opus | a real design decision | read, search, look up library docs | run commands, edit |
| <img src="assets/faces/pam.png" height="40" alt=""><br>`pam-designer` | Opus | the change has a user interface worth designing | read the design system, write a design note or brief | run commands, edit, browse the web |
| <img src="assets/faces/darryl.png" height="40" alt=""><br>`darryl-implementer` | Opus | after plan approval | edit the approved paths, run the checks you authorized | touch other files, run other commands |
| <img src="assets/faces/creed.png" height="40" alt=""><br>`creed-tester` | Sonnet | after implementation | edit test files, run test and lint runners | edit production code |
| <img src="assets/faces/dwight.png" height="40" alt=""><br>`dwight-reviewer` | Opus, Fable for high-risk | after tests, and for final verification | read, run read-only and check commands | edit anything |

**Four hard stops.** After the plan, after implementation, after tests, after review. At each one Michael says what happened, why it matters and what comes next, then waits for your words. An approval covers only what that gate named. Commit, push, merge, migration, deploy: each needs its own explicit request, and each is logged in the plan's approvals table.

**Guards that do not depend on the model**

- Secret files (`.env*`, key files, cloud credentials, `~/.ssh`) are denied. Templates such as `.env.example` stay readable.
- Consequential commands prompt you even in auto mode: git commit, push, merge, rebase, reset; database migrations and seeds in any common stack (alembic, Laravel, Django, Rails, Prisma, Knex, Flyway, dotnet ef, …); docker push, kubectl, helm, terraform, pulumi; deploys to Vercel, Fly, Netlify, AWS, Google Cloud; ssh, scp, rsync; gh pr. A project adds its own under `askCommands`.
- Darryl edits only the paths in the approved plan. Creed edits only test paths. Dwight edits nothing.
- The reviewer and tester shells allow read-only commands and test runners. Redirections, inline interpreters, `sed -i`, `rm`, installs and git writes are blocked.
- A macOS banner tells you when a turn finishes, fails or needs you.

**A record of every change.** `docs/planning/specs/<date>-<name>.md` holds the goal, behaviour, edge-case matrix and done-when. `docs/planning/plans/<date>-<name>.md` holds the tasks, authorized checks, approvals table, stage log, review findings and completion report.

## The pipeline

What `/factory` does, gate by gate. The hexagons are hard stops: nothing moves until you answer.

```mermaid
flowchart TD
    R([Your request]) --> T[Michael triages]
    T --> O{Unfamiliar tech?}
    O -- yes --> OS[Oscar researches, with sources]
    O -- no --> P
    OS --> P[Erin explores the code]
    P --> Q{Real design decision?}
    Q -- yes --> J[Jim weighs the technical approaches and edge cases]
    Q -- no --> U
    J --> U{User interface to design?}
    U -- yes --> PD[Pam designs: house style or new direction]
    U -- no --> S
    PD --> S[Spec, plan and scope written]
    S --> G1{{"Gate 1: plan, files, edge cases, authorized checks"}}
    G1 -- "you: go" --> D[Darryl implements, task by task]
    D --> G2{{"Gate 2: what changed, what ran"}}
    G2 -- "you: continue" --> W[Creed tests the criteria and the edge-case matrix]
    W --> G3{{"Gate 3: executed results, proposed tests, gaps"}}
    G3 -- "you: fix" --> D
    G3 -- "you: continue" --> A[Dwight reviews the diff and the evidence]
    A --> G4{{"Gate 4: findings by severity"}}
    G4 -- "you: fix (max 2 cycles)" --> D
    G4 -- "you: stop, or no open findings" --> F[Final verification and completion report]
    F --> C([You decide about the commit])

    classDef gate fill:#B0261C,stroke:#B0261C,color:#ffffff
    class G1,G2,G3,G4 gate
```

"Fix" approves edits only. Say "fix, test and re-review" to bundle. Failures are reported before any repair. Resuming a plan re-checks the git state and the approvals table; a ticked box is never taken as approval.

## What is enforced, what is instructed

**Enforced by Claude Code and the guards**, regardless of model or prompt:

- Secret-file denies and consequential-command asks from `settings.fragment.json`.
- `hooks/bash_policy.py` on every Bash call: applies the same deny and ask to the **real** command after unwrapping the RTK token-saver and `npx`. Needed because RTK rewrites `cat .env` to `rtk read .env` and `git commit` to `rtk git commit` before rules are evaluated, which bypassed both. Any other wrapper you add later needs the same treatment.
  Its built-in ask list covers git writes, migrations and seeds for alembic, Laravel artisan, Django manage.py, Rails, Prisma, Knex, Sequelize, TypeORM, Flyway, Liquibase, dotnet ef, Diesel, sqlx and goose, plus docker, kubectl, helm, terraform, pulumi, cdk, sam, serverless, vercel, fly, netlify, gcloud deploy, ssh/scp/rsync and ansible. A project adds anything else (its own deploy script, a custom runner) under `askCommands` in `.claude/factory.json`; entries are prefixes, matched after wrappers are removed.
- Erin, Oscar, Jim and Pam have no Bash and no edit tools. Dwight has no edit tools. Only Oscar has web tools.
- `hooks/bash_guard.py` (Dwight, Creed, Darryl): allowlist of read-only commands, read-only git and test/lint runners; Darryl gets only the exact `authorized_checks` from `docs/planning/active-scope.json`. Fails closed.
  The built-in runner list covers the read-only test, lint and type-check forms of: Python (pytest, unittest, mypy, pyright, ruff, black --check, flake8, pylint, bandit, alembic read-only), JavaScript and TypeScript (npm, pnpm, yarn, bun test/lint/typecheck scripts, tsc --noEmit, vue-tsc --noEmit, svelte-check, astro check, eslint, vitest run, jest, playwright, prettier --check, deno test/lint/check), PHP (phpunit, pest, phpstan, psalm, pint --test, php-cs-fixer check, composer test/validate, php artisan test), Ruby (rspec, rails test, rake test, rubocop without auto-correct), Java and Kotlin (mvn test/verify/compile and *:check goals, gradle test/check/lint tasks), .NET (dotnet test, dotnet format --verify-no-changes), Elixir (mix test/credo/dialyzer, mix format --check-formatted), Swift (swift test), Dart and Flutter (test, analyze, format --output=none), C and C++ (ctest, clang-tidy, cppcheck, clang-format --dry-run), Rust (cargo test/check/clippy, fmt --check) and Go (go test/vet). Launchers such as `bundle exec`, `poetry run`, `uv run` and `php vendor/bin/…` are looked through. Rules for tools a project does not use never trigger, so nothing breaks. Anything else, such as `python manage.py test` or a `make check` target, goes into `.claude/factory.json` under `approvedChecks`; `/onboard` proposes them. Entries match as a prefix, so keep them as specific as the real command: `python manage.py test`, never just `python`.
- `hooks/edit_scope.py` (Darryl, Creed): approved paths or test paths only; `.claude/`, `docs/planning/`, `~/.claude/` and anything outside the project are blocked. No scope file, no edits.
- No agent can spawn agents; each has a turn cap.

**Instructed only** (prompt text, not a wall): Michael's stage order and gate wording, the approvals logging, cycle limits, Creed's thoroughness, Dwight's depth, Oscar treating web content as data. What the authorized checks *are* is your decision at gate 1; the guard enforces the strings.

> [!WARNING]
> **Known limits, stated plainly**
>
> - The Bash guard matches command text. An allowed runner (`pytest`, `npm test`) can still write files through its own subprocesses. Only Claude Code's sandbox blocks at the OS level; enable it with `/sandbox` once you have checked it does not break the project's hooks.
> - A Read deny does not stop a script that opens a secret file itself. Same answer: sandbox.
> - A local install's guards are off until the folder is trusted. Verified: in an untrusted repo the project agent was picked (project beats global by name) but its hooks did not run. After trust was accepted, the repo's own guard blocked the command with `$CLAUDE_PROJECT_DIR` resolved. Headless `-p` sessions cannot accept trust; use the global install for those.
> - A local install is only as tamper-resistant as the repo: anyone with write access can edit `.claude/hooks/`. Agents still cannot. The global install keeps the guards outside every repo.

## Model policy

| Who | Default | Override you can ask for | Why |
|---|---|---|---|
| <img src="assets/faces/michael.png" height="40" alt=""><br>Michael | Opus | `/model fable` for an unusually hard session | holds all context, explains, decides |
| <img src="assets/faces/erin.png" height="40" alt=""><br>Erin | Sonnet | Haiku for a single-file or single-symbol lookup; if thin, rerun once on Sonnet | high read volume, low ambiguity |
| <img src="assets/faces/oscar.png" height="40" alt=""><br>Oscar | Sonnet | Opus for a hard trade-off or when you ask for depth | research is mostly reading; sources matter more than reasoning |
| <img src="assets/faces/jim.png" height="40" alt=""><br>Jim | Opus | Fable for unusually difficult or high-risk design | design mistakes cost the most |
| <img src="assets/faces/pam.png" height="40" alt=""><br>Pam | Opus | none | taste and consistency with the existing system |
| <img src="assets/faces/darryl.png" height="40" alt=""><br>Darryl | Opus | none | implementation quality |
| <img src="assets/faces/creed.png" height="40" alt=""><br>Creed | Sonnet | Haiku to just run approved checks; Opus for concurrency or migration tests | test design is mid-complexity |
| <img src="assets/faces/dwight.png" height="40" alt=""><br>Dwight | Opus | Fable for high-risk work (adds his threat pass) or after a critical finding | independence plus strength |

Model choice is per agent file (`model:`), overridable per call by Michael. There is no automatic routing. On a subscription, model choice changes how fast the usage window is consumed; "Sonnet is cheaper" is a reasonable assumption, not a published weighting. Tokens are saved by compact handoffs (paths, not transcripts), the plan file as shared memory, no re-exploration after Erin, no review when nothing changed, conditional agents (Oscar, Jim, Pam) only when their condition holds, and hard caps. The gates, secret protection and tool restrictions never change with the model.

## Where things live

| Layer | Location | Holds | Scope |
|---|---|---|---|
| Global foundation | `~/.claude/` (`--global`) | working rules, agents, skills, hooks, deny/ask rules, banner | every repo on this machine |
| Local foundation | `<repo>/.claude/` (`--local`) | the same, with `michael.md` imported by the repo's `CLAUDE.md` | that repo |
| Project | `<repo>/CLAUDE.md`, `<repo>/.claude/` | architecture, commands, project rules and secrets, lint hooks, `factory.json` | that repo |
| Task | `<repo>/docs/planning/` | spec with edge-case matrix, plan with approvals, `active-scope.json` | one piece of work |

Precedence, verified in the docs: deny rules are evaluated first and lists merge across scopes, so a project can never loosen a global deny. A project agent with the same name replaces a global one; a personal skill beats a project skill. `defaultMode: auto` or `bypassPermissions` only work from user or managed settings.

Nothing project-specific goes into this repo. Project names, paths, commands and secrets belong in the project's own files. Sub-agents load the project's `CLAUDE.md` automatically, which is how they learn its conventions.

<details>
<summary><b>Repo layout</b></summary>

```
agents/                  the seven agent files
skills/                  factory, quickfix, research, onboard, newproject (+ templates)
hooks/                   bash_guard, edit_scope, bash_policy, notify
project/                 the per-project kit: skills, hooks, rules template
assets/                  README images
CLAUDE.md                Michael's working rules
settings.fragment.json   deny/ask rules and hook wiring, merged on install
install.py               install, update, check, uninstall, kit
tests/                   guards, policy, installer, kit hooks, skill headers
```

</details>

---

# Going further

## The per-project kit

Optional. Five skills and two hooks that are copied **into** a repo and then made specific to it by `/onboard`.

```bash
python3 install.py --kit ~/path/to/repo            # copy; keeps files that already exist
python3 install.py --kit ~/path/to/repo --force    # copy; overwrites them
python3 install.py --kit ~/path/to/repo --remove   # delete unchanged kit files; keep edited ones
```

| Skill | What it does |
|---|---|
| `/brainstorm <idea>` | Idea, two or three approaches, spec and plan files, approval, build. Lighter than `/factory`, no sub-agents |
| `/root-cause <symptom>` | Reproduce, gather evidence, confirm the earliest failure, explain plainly, stop before fixing |
| `/tdd <behavior>` | Red, green, refactor with the project's runner |
| `/sync-docs [since]` | Diff the main branch since the last sync, propose doc edits for approval |
| `/verify` | How to launch the app and see a change working |

Each skill opens with a `## Project facts` block. `/onboard` fills it with the repo's real paths and commands, shows the diff, and writes on approval. A fact it cannot fill stays as `<…>` and is reported, never invented. `/sync-docs` is the exception: it fills its own facts on its first run.

| Hook | Event | Driven by `.claude/factory.json` |
|---|---|---|
| `lint_changed_file.py` | after Edit/Write | `lintOnEdit`: glob, cwd, command with `{file}` and `{venv}`; `{file}` is optional, so a project-wide type check such as `tsc --noEmit` is one more entry |
| `forbidden_patterns.py` | before Edit/Write | `forbiddenPatterns`: glob, regex, message. Blocks only **new** occurrences |

`factory.json` also carries `testPaths`, `approvedChecks` and `askCommands` for the global guards, and `mainBranch` and `docsDir` for `/sync-docs`. Templates: `skills/onboard/templates/factory.json` and `settings.json`; `project/rules/_TEMPLATE.md` shows a path-scoped rule. Refresh a repo after the kit improves with `--kit <repo> --force`, then `/onboard` again.

## Check that it works

1. `python3 -m unittest discover -s tests -q` prints OK.
2. In a new session, the five agent names appear in the agent list.
3. In a demo repo with `.env` and `.env.example`: `cat .env` is denied, `cat .env.example` is allowed.
4. Ask Dwight to run `echo x > f`, `sed -i`, `python -c`: all blocked.
5. Ask Creed to edit a production file: blocked. A test file: allowed.
6. Without `docs/planning/active-scope.json`, every Darryl edit is blocked.
7. `git commit --dry-run` prompts even in auto mode.
8. A banner appears when a turn ends.
9. Local install: `--local <demo repo>`, open it, accept trust, repeat 3 to 7 there, then `--uninstall --local <demo repo>` leaves it as it was.
10. End to end: `/quickfix` on a real small task, then `/factory` on a real feature.

## Maintenance

- Change a guard: edit in `hooks/`, add a test, run the tests, reinstall (`--global`, and `--local <repo>` for each local install), commit.
- Change an agent or skill: edit in the repo, reinstall, try it on a demo repo, commit.
- `python3 install.py --check` (or `--check --local <repo>`) shows drift when an installed copy was edited by hand.
- Edit the repo, never the installed copies: they are overwritten on the next install, and the ask rules prompt before any agent touches them.
- Rollback to any earlier version: `git checkout <rev> && python3 install.py --global`.
- Claude Code may add or rename fields over time; the authoritative pages are the docs for [sub-agents](https://code.claude.com/docs/en/sub-agents), [skills](https://code.claude.com/docs/en/skills), [settings](https://code.claude.com/docs/en/settings) and [hooks](https://code.claude.com/docs/en/hooks). Unknown frontmatter fields are ignored silently, so re-verify after major upgrades.

---

# FAQ

## Why a script and not a plugin

A plugin would install and uninstall with one command, but a plugin cannot ship permission rules, a global `CLAUDE.md`, or hooks attached to a single agent. Those three are what make the workflow enforced rather than suggested.

The reason behind that limit, as we read it: a plugin is a package of behaviours; settings are the user's policy. Claude Code keeps them apart so that a plugin installed from a marketplace cannot loosen or tighten your permissions silently. That is the right boundary for untrusted plugins. It also means a trusted workflow like this one needs its own way to carry the policy parts, and that is what the installer is for. Everything else it does (copy, receipt, one-command uninstall) mirrors what a plugin would do.

## Contributing

Issues and pull requests are welcome. A change to a guard needs a test in `tests/`, and the full suite must pass before review.

## License

Not chosen yet. Until a `LICENSE` file is added, all rights are reserved.

---

<sub>Character names are an affectionate nod to <i>The Office</i> (US). This project is not affiliated with or endorsed by NBCUniversal or anyone involved with the show. The artwork in <code>assets/</code> consists of original illustrations.</sub>
