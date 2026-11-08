# Standard tooling per stack

Used by `/onboard` (step 5) and `/newproject` (setup) to propose what is missing. One row per stack: the standard choice today, how the user installs it, and what pairs with it in the factory. Propose the standard choice unless the repo already uses an equivalent; never install anything yourself. Verify the install command against the tool's current docs before quoting it when in doubt.

| Stack | Linter | Formatter | Type checker | Test runner | Install (user runs) | Pairs with |
|---|---|---|---|---|---|---|
| Python | ruff | ruff format | pyright (or mypy) | pytest | `pip install ruff pyright pytest` (into `requirements-dev.txt` / `pyproject` dev group) | `lintOnEdit`: `ruff check --select F {file}`; type check: `pyright {file}`; `approvedChecks` if the runner is wrapped (`make test`) |
| JavaScript / TypeScript | eslint | prettier | tsc (`vue-tsc` for Vue, `svelte-check` for Svelte) | vitest (jest if the repo already uses it); Playwright for end-to-end | `npm i -D eslint prettier typescript vitest` (+ `@playwright/test`) | `lintOnEdit`: `npx --no eslint --quiet {file}`; type check: `npx tsc --noEmit -p tsconfig.json` (no `{file}`: tsc checks the project) |
| PHP / Laravel | phpstan (or psalm) | pint (Laravel) or php-cs-fixer | phpstan level | pest or phpunit; `php artisan test` | `composer require --dev phpstan/phpstan laravel/pint pestphp/pest` | `lintOnEdit`: `vendor/bin/pint --test {file}`; check: `vendor/bin/phpstan analyse {file}` |
| Ruby / Rails | rubocop | rubocop (`-a` only by the user) | sorbet (optional) | rspec, or `rails test` | `bundle add rubocop rspec-rails --group development,test` | `lintOnEdit`: `bundle exec rubocop {file}` |
| Java / Kotlin | checkstyle / detekt | spotless | compiler | JUnit via mvn or gradle | plugin in `pom.xml` / `build.gradle` | `approvedChecks`: `./gradlew test`, `mvn test` already allowed; `spotlessCheck` task |
| .NET | built-in analyzers | `dotnet format` | compiler | xunit / nunit via `dotnet test` | `dotnet new xunit` in a test project | check: `dotnet format --verify-no-changes`; `dotnet test` already allowed |
| Go | `go vet`, golangci-lint | gofmt | compiler | `go test` | `go install github.com/golangci/golangci-lint/cmd/golangci-lint@latest` | `lintOnEdit`: `gofmt -l {file}`; `approvedChecks`: `golangci-lint run` |
| Rust | clippy | rustfmt | compiler | `cargo test` | `rustup component add clippy rustfmt` | check: `cargo clippy`, `cargo fmt --check` already allowed |
| Elixir | credo | `mix format` | dialyzer (optional) | ExUnit (`mix test`) | `{:credo, "~> 1.7", only: [:dev, :test]}` in `mix.exs` | check: `mix credo`, `mix format --check-formatted` already allowed |
| Swift | swiftlint | swiftformat | compiler | XCTest (`swift test`) | `brew install swiftlint swiftformat` | `lintOnEdit`: `swiftlint lint {file}`; `approvedChecks` for `swiftformat --lint` |
| Dart / Flutter | `dart analyze` | `dart format` | analyzer | `flutter test` / `dart test` | bundled with the SDK | check: `dart analyze`, `dart format --output=none --set-exit-if-changed {file}` already allowed |
| C / C++ | clang-tidy, cppcheck | clang-format | compiler | ctest (CTest / GoogleTest / Catch2) | `brew install llvm cppcheck` or the distro package | `lintOnEdit`: `clang-format --dry-run --Werror {file}`; check: `clang-tidy {file}` |

## Worked example: a FastAPI backend in `backend/` with a React frontend in `frontend/`

One real filling of `factory.json`. Every path below came from that repo's layout and config files; a different repo gets different values, and a repo without one of these areas does not get its entries.

```json
{
  "testPaths": ["backend/tests/**", "frontend/src/**/*.test.{ts,tsx}"],
  "approvedChecks": ["npm run build"],
  "lintOnEdit": [
    {
      "glob": "backend/**/*.py",
      "cwd": "backend",
      "venv": ".venv/bin",
      "command": "{venv}/ruff check --select F --output-format concise --no-cache {file} && {venv}/ruff format --check --no-cache {file}"
    },
    {
      "glob": "frontend/src/**/*.{ts,tsx}",
      "cwd": "frontend",
      "command": "npx --no eslint --quiet {file}"
    },
    {
      "glob": "frontend/src/**/*.{ts,tsx}",
      "cwd": "frontend",
      "command": "npx --no tsc --noEmit -p tsconfig.app.json"
    }
  ],
  "forbiddenPatterns": [
    {"glob": "backend/app/**/*.py", "pattern": "^\\s*print\\(", "flags": "m", "message": "no print(); use logging"},
    {"glob": "backend/app/**/*.py", "pattern": "SELECT\\s+\\*", "flags": "i", "message": "no SELECT *; name the columns"}
  ],
  "mainBranch": "origin/develop",
  "docsDir": "docs/wiki"
}
```

Both ruff entries are check-only. Auto-fixing (`ruff check --fix`, `ruff format` without `--check`) rewrites files on every edit and is proposed only when the user asks for it on a codebase that is already formatted. `askCommands` is absent because that repo has no deploy script of its own; the built-in list covers its git and alembic commands.

Notes for the proposal:
- A type check that has no single-file mode (tsc, phpstan on a project) runs on the whole area; say so, because it is slower on every edit, and let the user choose between a hook and an `approvedChecks` entry Darryl runs per task.
- A formatter is proposed as **check-only** in hooks (`--check`, `--test`, `--dry-run`); auto-formatting a codebase that was never formatted rewrites unrelated lines and is the user's decision, done once by hand.
- A test runner proposal names the first test to write: the walking skeleton for a new project, the riskiest untested area for an existing one.
- Playwright and other end-to-end runners need a running app or a `webServer` config; say what the repo has before proposing them.
