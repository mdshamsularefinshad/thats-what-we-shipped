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

One orchestrator plans and explains, seven focused agents do the work, and nothing ships without your explicit approval at every stage. **Michael** is your main session and runs the show; **Erin, Oscar, Jim, Pam, Darryl, Creed and Dwight** are the sub-agents. Three of them only show up when a condition holds, so a small fix still involves just three.

## Quick start

```bash
git clone https://github.com/mdarefinsaad/thats-what-we-shipped.git ~/thats-what-we-shipped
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
- **Get started** — [Install](#install) · [First run in a repo](#first-run-in-a-repo) · [Daily use](#daily-use) · [Four everyday workflows](#four-everyday-workflows) · [Uninstall](#uninstall)
- **How it works** — [What you get](#what-you-get) · [The pipeline](#the-pipeline) · [Enforced vs instructed](#what-is-enforced-what-is-instructed) · [Model policy](#model-policy) · [Where things live](#where-things-live)
- **Going further** — [The per-project kit](#the-per-project-kit) · [Check that it works](#check-that-it-works) · [Maintenance](#maintenance)
- **FAQ** — [Why a script and not a plugin](#why-a-script-and-not-a-plugin) · [Contributing](#contributing) · [Credits](#credits) · [License](#license)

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
| One model for everything | Cheap models for lookups, tests and everyday implementation; strong models for planning, review and high-risk work |

In short: fewer surprises, cheaper tokens, and a paper trail (spec, plan, approvals, test output) for every change.

---

# Get started

## Install

Requirements: Claude Code 2.1.295 or newer (the guards use `onFailure: block`, which arrived in that version), Python 3.10 or newer, git. The finish banner is macOS-only; everything else works wherever Claude Code runs. Optional: the `context7` plugin gives Oscar direct library-docs lookups; without it he uses the web.

Tested with Claude Code 2.1.314 on macOS 27 with Python 3.14. Linux is expected to work and has not been tried; Windows is not supported.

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
git clone https://github.com/mdarefinsaad/thats-what-we-shipped.git ~/thats-what-we-shipped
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

- Copies the agents, skills, hooks, [Michael's output style](#they-stay-in-character) and the [faces in the chat](#faces-in-the-chat). Merges the permission rules into the settings file, keeping everything you already had; your model and plugin choices are never touched. Writes the working rules to `michael.md` next to your `CLAUDE.md` and appends one import line to it (`@michael.md` globally, `@.claude/michael.md` in a repo). Your own `CLAUDE.md` content stays exactly as it was.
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
- **Documentation**: where the docs live and how they are kept current, including any sync skill or script the repo already has. Recorded in `CLAUDE.md` so every agent knows, and used at the end of each `/factory` run.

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

## Four everyday workflows

What you type, what happens, and where you decide. Everything in **bold** is your decision; nothing moves past it without your words.

### 1. Build a feature

```
you      /factory add CSV export to the reports page
factory  Oscar researches (only if unfamiliar tech) → Erin maps the code → Jim weighs approaches
         (only if there is a real decision) → Pam designs the UI (only if there is one)
factory  decision round (only if something is undecided): numbered questions, each with a
         recommended answer
you      answer; "yes" accepts a recommendation
factory  spec + plan + the checks Darryl may run
you      GATE 1  read the plan, say "go"
factory  Darryl builds, task by task, inside the approved files
you      GATE 2  "continue"
factory  Creed writes and runs the tests
you      GATE 3  "continue", or "fix", or "stop"
factory  Dwight reviews the diff and the test evidence
you      GATE 4  "fix" (max two rounds), or "stop"
factory  final verification, completion report
you      look at it with /verify if it has a screen, then "commit it" when you want
```

### 2. Fix a bug

```
you      /quickfix the date picker shows yesterday in UTC+2
factory  finds the cause (Erin on Haiku for a quick lookup), explains it in plain words,
         writes a short plan with a checklist and the checks it will run
you      GATE A  "go"
factory  Michael fixes it himself, runs only the approved checks
you      GATE B  "run the tests"
factory  the related tests plus a regression test for the bug (Creed if the setup is non-trivial)
you      GATE C  "review"
factory  Dwight reviews
you      "fix" or "stop", then "commit it" when you want
```

If it turns out to be more than a small fix (more than one cause, more than three files, a design decision, or more than two open decisions), or touches auth, migrations, payments, deletion or external communication, Michael stops and recommends `/factory`.

### 3. Discuss or research something

```
you      /research should we move session storage from MySQL to Redis?
factory  Oscar reads official docs first, then the web; returns options, trade-offs,
         a recommendation, and a source with a date for every claim
you      ask follow-ups; the same Oscar answers, he keeps what he read
you      "save it" if you want the brief in docs/planning/research/ for a later /factory
```

For a question that needs no web, just ask Michael in plain words; he answers himself and no agent is started. A brief that leads to a feature is named in that feature's spec as an input.

### 4. Just test or verify something

```
you      "run the backend tests"          Michael runs the project's test command and shows the output
you      /tdd rejects uploads over 10 MB   red → green → refactor with the project's runner (kit skill)
you      /verify                           launches the app and walks to the change, so you can look
```

None of these writes a plan or opens a gate; they are plain commands. Adding tests to code that already exists is a feature in its own right: `/factory add tests for the webhook retry path`.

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
| <img src="assets/faces/erin.png" height="40" alt=""><br>`erin-explorer` | Haiku, Sonnet for a multi-area map | every non-trivial task | read, search | run commands, edit |
| <img src="assets/faces/oscar.png" height="40" alt=""><br>`oscar-researcher` | Sonnet | the task touches unfamiliar tech, or you ask | read, search the web, fetch pages, library docs | run commands, edit |
| <img src="assets/faces/jim.png" height="40" alt=""><br>`jim-architect` | Fable | a real design decision | read, search | run commands, edit, browse the web |
| <img src="assets/faces/pam.png" height="40" alt=""><br>`pam-designer` | Sonnet, Opus for a new direction | the change has a user interface worth designing | read the design system, write a design note or brief | run commands, edit, browse the web |
| <img src="assets/faces/darryl.png" height="40" alt=""><br>`darryl-implementer` | Sonnet, Opus for high-risk work | after plan approval | edit the approved paths, run the checks you authorized | touch other files, run other commands |
| <img src="assets/faces/creed.png" height="40" alt=""><br>`creed-tester` | Sonnet | after implementation | edit test files, run test and lint runners | edit production code |
| <img src="assets/faces/dwight.png" height="40" alt=""><br>`dwight-reviewer` | Opus, Sonnet for a re-review | after tests, and for final verification | read, run read-only and check commands | edit anything |

### Faces in the chat

Michael's face and name appear above his replies, and each agent run gets a card with the agent's face, task and status, then the first lines of the report.

<img src="assets/factory-faces.png" alt="Example: Michael's face above two replies, a card for Erin marked done and a card for Dwight marked working" width="700">

*A drawn example, not a screenshot.*

It is a small mod, `skills/factory-faces/`, and comes with the install. The pictures show in the desktop app; the VS Code extension and the phone app show the names only. It uses no tokens. After a global install, Michael's name appears above every reply in every project. To turn it off or on again, run one of these and start a new session:

```bash
claude plugin disable factory-faces@skills-dir
claude plugin enable factory-faces@skills-dir
```

### They stay in character

Michael talks like Michael: bad jokes, wrong sayings, sudden sincerity, and some teasing when you ask for something silly. The seven agents have their own voices, and they tease him back.

- **The banter is real.** Michael can put one line of small talk in a handoff, and an agent can open its report with one line for him. He quotes it word for word and never makes up a reply. The line also shows on the agent's card.
- **The work stays plain.** Approvals, findings, test results, code, commits and planning files carry no jokes, and Michael drops the act for security problems, lost data or an upset user. This is instructed, not enforced by a hook.

Michael's voice is an [output style](https://code.claude.com/docs/en/output-styles), `output-styles/michael.md`, which ordinary sub-agents do not receive. Each agent's voice is the "Your voice" section of its own file. The install turns the style on only when you have not chosen one yourself. To switch Michael's voice off in a project, run `/output-style default`; for every project, set `"outputStyle": "default"` in `~/.claude/settings.json`. The agents keep their opening line either way.

### How they work

**Lean code.** Erin lists what the change can reuse, Jim prefers the approach with the least new code, Darryl writes the least code that fully does the task (never skipping a planned part, validation or error handling), and Dwight flags code the spec did not ask for.

**Four hard stops.** After the plan, after implementation, after tests, after review. At each one Michael says what happened, why it matters and what comes next, then waits for your words. An approval covers only what that gate named. Only the stop after implementation can be approved ahead, when the user picks "build and test" at the plan; a build that is not clean still stops. Commit, push, merge, migration, deploy: each needs its own explicit request, and each is logged in the plan's approvals table.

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
    U -- no --> DR
    PD --> DR{Decisions still open?}
    DR -- yes --> DQ[Decision round: numbered questions, each with a recommended answer]
    DR -- no --> S
    DQ --> S[Spec, plan and scope written]
    S --> G1{{"Gate 1: plan, files, edge cases, authorized checks"}}
    G1 -- "you: go" --> D[Darryl implements, task by task]
    D --> G2{{"Gate 2: what changed, what ran"}}
    G2 -- "you: continue" --> W[Creed tests the criteria and the edge cases marked test]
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

Before the spec is written, Michael runs a decision round: facts are looked up by Erin or Oscar, and only decisions that change behaviour, data, scope or cost come to you, numbered, each with a recommended answer you can accept with "yes"; anything you leave open is listed as an assumption at Gate 1.

"Fix" approves edits only. Say "fix, test and re-review" to bundle. Failures are reported before any repair. Resuming a plan re-checks the git state and the approvals table; a ticked box is never taken as approval.

## What is enforced, what is instructed

Two kinds of safety exist here. A **wall** is a permission rule or a hook: Claude Code itself stops the action, whatever the model was told. A **sign** is text in a prompt: the agent is asked to behave, and usually does. The factory puts every rule that matters behind a wall, and uses signs only for style and process.

**The walls**

| Rule | Who it applies to | What stops it |
|---|---|---|
| Secret files (`.env*`, keys, cloud credentials, `~/.ssh`) cannot be read | everyone | deny rules in settings, plus `bash_policy.py` on every shell command |
| Commit, push, merge, migrations, deploys prompt you first | everyone, even in auto mode | ask rules in settings, plus `bash_policy.py` |
| Erin, Oscar, Jim, Pam cannot run commands or edit | those four | no Bash or edit tools in their agent files |
| Only Oscar can reach the web | everyone else | no web tools in their agent files |
| Dwight cannot edit anything | Dwight | no edit tools, and `bash_guard.py` blocks redirects, `sed -i`, `rm` and similar |
| Creed edits test files only | Creed | `edit_scope.py` with the project's test paths |
| Darryl edits only the files in the approved plan | Darryl | `edit_scope.py` with `approved_paths` from `active-scope.json` |
| Darryl runs only the checks you approved at gate 1 | Darryl | `bash_guard.py` with the exact `authorized_checks` strings |
| Creed and Dwight run only read-only commands and test or lint runners | Creed, Dwight | `bash_guard.py` allowlist |
| No agent starts other agents; every agent has a turn cap | everyone | `disallowedTools: Agent` and `maxTurns` |
| No planning file or `.claude/` file is edited by an agent | all agents | `edit_scope.py` |

Everything unknown is blocked, not allowed. A tool the guard has never heard of needs one line in the project's `factory.json` (`approvedChecks` for a check, `askCommands` for something consequential), and `/onboard` proposes those lines.

**The signs** (prompt text, so reliable but not absolute): the order of the stages and the wording of the gates, the approvals log, the two-cycle limit on review fixes, how thorough Creed and Dwight are, Oscar treating what he reads on the web as data, the decision round and its question format, the lean-code rules. One sign is deliberately yours: *which* checks Darryl may run is decided by you at gate 1; the guard only enforces the strings you chose.

<details>
<summary><b>Why there is a shell policy on top of the permission rules</b></summary>

Permission rules match the command text Claude Code evaluates. The RTK token-saver rewrites `cat .env` into `rtk read .env` and `git commit` into `rtk git commit` before that evaluation, so both rules stopped matching; a demonstration showed `.env` being printed. `hooks/bash_policy.py` runs on every shell command, removes wrappers such as `rtk` and `npx`, and applies the same deny and ask to the real command. Any other wrapper you add later needs the same treatment.

</details>

<details>
<summary><b>What the guards know out of the box</b></summary>

Check runners allowed for Creed and Dwight, in their read-only forms: Python (pytest, unittest, mypy, pyright, ruff, black --check, flake8, pylint, bandit, alembic read-only), JavaScript and TypeScript (npm, pnpm, yarn, bun test/lint/typecheck scripts, tsc --noEmit, vue-tsc --noEmit, svelte-check, astro check, eslint, vitest run, jest, playwright, prettier --check, deno test/lint/check), PHP (phpunit, pest, phpstan, psalm, pint --test, php-cs-fixer check, composer test/validate, php artisan test), Ruby (rspec, rails test, rake test, rubocop without auto-correct), Java and Kotlin (mvn test/verify/compile and *:check goals, gradle test/check/lint tasks), .NET (dotnet test, dotnet format --verify-no-changes), Elixir (mix test/credo/dialyzer, mix format --check-formatted), Swift (swift test), Dart and Flutter (test, analyze, format --output=none), C and C++ (ctest, clang-tidy, cppcheck, clang-format --dry-run), Rust (cargo test/check/clippy, fmt --check), Go (go test/vet). Launchers such as `bundle exec`, `poetry run`, `uv run` and `php vendor/bin/…` are looked through.

Commands that prompt you: git commit/push/merge/rebase/reset/tag, gh pr create/merge, gh release; migrations and seeds for alembic, Laravel artisan, Django manage.py, Rails, Prisma, Knex, Sequelize, TypeORM, Flyway, Liquibase, dotnet ef, Diesel, sqlx, goose; docker push and compose up, kubectl apply/delete, helm, terraform, pulumi, cdk, sam, serverless; deploys with vercel, fly, netlify, eb, gcloud; ssh, scp, rsync, ansible-playbook.

Entries in `approvedChecks` and `askCommands` match as a prefix, so keep them as specific as the real command: `python manage.py test`, never just `python`.

</details>

> [!WARNING]
> **Known limits**
>
> - The guards read command text. An allowed runner such as `pytest` can still write files through its own subprocesses, and a script can open `.env` by itself. Only Claude Code's sandbox blocks that at the OS level; enable it with `/sandbox` once you have checked it does not break the project's hooks.
> - The shell policy looks through `rtk`, `npx`, `sh -c`, `eval`, `env`, `nice`, `time`, `sudo`, git's global options and globs that would match a secret name. It does not see a command assembled from a variable, a shell function defined earlier in the same command, or a script file that does the reading. For the three guarded agents those forms are blocked outright by the stricter guard; the gap is the main session, where you are watching.
> - A local install's guards are off until you accept the folder's trust dialog once. Verified: before trust, the project agent was picked but its hooks did not run; after trust, the repo's own guard blocked the command. Headless `-p` sessions cannot accept trust, so use the global install for those.
> - A local install is only as tamper-resistant as the repo: anyone with write access can edit `.claude/hooks/`. Agents cannot. The global install keeps the guards outside every repo.

## Model policy

| Who | Default | Effort | Override you can ask for | Why |
|---|---|---|---|---|
| <img src="assets/faces/michael.png" height="40" alt=""><br>Michael | Opus | the session's own setting | `/model fable` for an unusually hard session | holds all context, explains, decides |
| <img src="assets/faces/erin.png" height="40" alt=""><br>Erin | Haiku | medium | Sonnet for a map that spans several areas, or once when a Haiku answer is thin | high read volume, low ambiguity |
| <img src="assets/faces/oscar.png" height="40" alt=""><br>Oscar | Sonnet | medium | Opus for a hard trade-off or when you ask for depth | research is mostly reading; sources matter more than reasoning |
| <img src="assets/faces/jim.png" height="40" alt=""><br>Jim | Fable | high | none | design mistakes cost the most; he runs once per feature, so the stronger model is cheap here |
| <img src="assets/faces/pam.png" height="40" alt=""><br>Pam | Sonnet | medium | Opus for a new direction | taste and consistency with the existing system |
| <img src="assets/faces/darryl.png" height="40" alt=""><br>Darryl | Sonnet | medium | Opus for high-risk work | implementation quality |
| <img src="assets/faces/creed.png" height="40" alt=""><br>Creed | Sonnet | medium | Haiku at low effort to just run approved checks; Opus for concurrency or migration tests | test design is mid-complexity |
| <img src="assets/faces/dwight.png" height="40" alt=""><br>Dwight | Opus | high | Sonnet at medium effort for a re-review of fixed hunks (Opus when a fixed finding was critical) | independence plus strength |

Model and effort are set per agent file (`model:`, `effort:`), and Michael can override either per call. The files use aliases (`haiku`, `sonnet`, `opus`, `fable`), so each account gets its newest version of each model and nothing is pinned. On Bedrock, Vertex and Foundry the `haiku` alias resolves to Haiku 4.5; there you may prefer Erin on Sonnet. The installer does not change your main session's model; run Michael on Opus with `/model opus` (or set it in your settings) for the best planning and explanations. There is no automatic routing. On a subscription, model choice changes how fast the usage window is consumed; "Sonnet is cheaper" is a reasonable assumption, not a published weighting. Tokens are saved by compact handoffs (paths, not transcripts), the plan file as shared memory, no re-exploration after Erin, no review when nothing changed, conditional agents (Oscar, Jim, Pam) only when their condition holds, and hard caps. The gates, secret protection and tool restrictions never change with the model.

## Where things live

| Layer | Location | Holds | Scope |
|---|---|---|---|
| Global foundation | `~/.claude/` (`--global`) | working rules, agents, skills, hooks, output style, faces, deny/ask rules, banner | every repo on this machine |
| Local foundation | `<repo>/.claude/` (`--local`) | the same, with `michael.md` imported by the repo's `CLAUDE.md` | that repo |
| Project | `<repo>/CLAUDE.md`, `<repo>/.claude/` | architecture, commands, project rules and secrets, lint hooks, `factory.json` | that repo |
| Task | `<repo>/docs/planning/` | spec with edge-case matrix, plan with approvals, `active-scope.json` | one piece of work |

Precedence, verified in the docs: deny rules are evaluated first and lists merge across scopes, so a project can never loosen a global deny. A project agent with the same name replaces a global one; a personal skill beats a project skill. `defaultMode: auto` or `bypassPermissions` only work from user or managed settings.

Nothing project-specific goes into this repo. Project names, paths, commands and secrets belong in the project's own files. Sub-agents load the project's `CLAUDE.md` automatically, which is how they learn its conventions.

### Two features at once

Each session is its own team: its own Michael and its own agents, with no shared memory. What two sessions do share is the folder. In one checkout they use the same `docs/planning/active-scope.json`, so one feature's scope replaces the other's, and both Darryls edit the same working tree, so every test run and review sees the other feature's half-done changes. `/factory` stops when the scope file already belongs to another unfinished plan.

Give each parallel feature its own folder with a git worktree, a second checkout of the same repo on its own branch:

```bash
git worktree add ../<repo>-<feature> -b <feature>
```

Open the second session in that folder and merge the branches when both are done. With a local install the worktree has the factory only if `.claude/` is committed, and its guards start after you accept that folder's trust dialog once. The global install works in any folder.

<details>
<summary><b>Repo layout</b></summary>

```
agents/                  the seven agent files
skills/                  factory, quickfix, research, onboard, newproject (+ templates);
                         factory-faces, the mod that draws the faces in the chat
hooks/                   bash_guard, edit_scope, bash_policy, notify
output-styles/           Michael's voice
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

Optional. Four skills and two hooks that are copied **into** a repo and then made specific to it by `/onboard`.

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
| `/verify` | How to launch the app and see a change working |

Each skill opens with a `## Project facts` block. `/onboard` fills it with the repo's real paths and commands, shows the diff, and writes on approval. A fact it cannot fill stays as `<…>` and is reported, never invented.

Documentation is deliberately not a kit skill: every repo keeps its docs its own way (a README, a `docs/` folder, a wiki, docstrings, Storybook, a sync script). `/onboard` records where the docs live and how they are kept current in the repo's `CLAUDE.md`, and every `/factory` run ends with a "docs to update" item that proposes the edits or names the repo's own sync command for you to run.

| Hook | Event | Driven by `.claude/factory.json` |
|---|---|---|
| `lint_changed_file.py` | after Edit/Write | `lintOnEdit`: glob, cwd, command with `{file}` and `{venv}`; `{file}` is optional, so a project-wide type check such as `tsc --noEmit` is one more entry |
| `forbidden_patterns.py` | before Edit/Write | `forbiddenPatterns`: glob, regex, message. Blocks only **new** occurrences |

`factory.json` also carries `testPaths`, `approvedChecks` and `askCommands` for the global guards. Templates: `skills/onboard/templates/factory.json` and `settings.json`; `project/rules/_TEMPLATE.md` shows a path-scoped rule. Refresh a repo after the kit improves with `--kit <repo> --force`, then `/onboard` again.

## Check that it works

1. `python3 -m unittest discover -s tests -q` prints OK.
2. In a new session, the seven agent names appear in the agent list.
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

See [CONTRIBUTING.md](CONTRIBUTING.md): how to run the tests, what a guard change needs, and how to try a change on a demo repo. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Credits

The decision round adapts the grilling skill from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT). The lean-code rules adapt the rules file of [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) (MIT).

## License

Not chosen yet; a `LICENSE` file will be added before the first release.

---

<sub>Character names are an affectionate nod to <i>The Office</i> (US). This project is not affiliated with or endorsed by NBCUniversal or anyone involved with the show. The artwork in <code>assets/</code> consists of original illustrations.</sub>
