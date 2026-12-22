"""Tests for hooks/bash_policy.py (global Bash policy that sees through the RTK wrapper).

    python3 -m unittest -v tests/test_bash_policy.py
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

HOOK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hooks", "bash_policy.py")


def run(command: str, project: str = "/tmp") -> subprocess.CompletedProcess:
    payload = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": project, "tool_input": {"command": command}}
    env = dict(os.environ, CLAUDE_PROJECT_DIR=project)
    return subprocess.run([sys.executable, "-I", HOOK], input=json.dumps(payload), capture_output=True, text=True, env=env)


def decision(res: subprocess.CompletedProcess) -> str:
    if res.returncode == 2:
        return "deny"
    if res.stdout.strip():
        return json.loads(res.stdout)["hookSpecificOutput"]["permissionDecision"]
    return "none"


class SecretFiles(unittest.TestCase):
    DENY = [
        "cat .env", "rtk read .env", "rtk cat .env", "rtk proxy cat .env", "head -3 .env.local",
        "cat backend/.env.production", "sed -n 1,5p ./.env", "cat ~/.ssh/id_rsa", "cat ~/.aws/credentials",
        "cat deploy/server.pem", "cat keys/app.p12", "cat ~/.config/gcloud/application_default_credentials.json",
        "cat backend/vertex-service-account.json", "cat creds/google_credentials.json", "ls secrets/",
        "cat ~/.npmrc", "cat ~/.netrc", "grep TOKEN .env", "python3 -c 'print(1)' && cat .env",
        "cat src/app.py | tee .env", "cat '.env'", 'cat ".env.staging"', "cat ~/.docker/config.json",
        # wrappers, shells and globs
        "sh -c 'cat .env'", "bash -c \"ls && cat .env\"", "eval 'cat .env'", "env cat .env", "nice -n 5 cat .env",
        "time cat .env", "cat .e*", "cat .en?", "cat id_*", "cat keys/*.pem", "FOO=1 cat .env",
        # RTK subcommands that run another command
        "rtk bypass cat .env", "rtk err cat .env", 'rtk run "cat .env"', 'rtk run -c "cat .env"',
        "rtk err 'cat .env'", "rtk proxy 'cat .env'", "rtk bypass 'cat .env'", "/opt/homebrew/bin/rtk read .env",
    ]
    ALLOW = [
        "cat .env.example", "rtk read .env.example", "cat .env.sample", "cat config/.env.template",
        "cat src/app.py", "git status", "ls -la", "grep -rn SECRET src/", "cat environment.md",
        "cat .envrc.example", "python3 -m pytest tests -q", "cat README.md",
        "cat *.json", "ls .editorconfig", "cat .eslintrc.js", "sh -c 'ls -la'", "cat i*",
    ]

    def test_denied(self):
        for cmd in self.DENY:
            with self.subTest(cmd=cmd):
                res = run(cmd)
                self.assertEqual(decision(res), "deny", f"{cmd!r}: {res.stdout} {res.stderr}")
                self.assertIn("bash_policy: blocked", res.stderr)

    def test_allowed(self):
        for cmd in self.ALLOW:
            with self.subTest(cmd=cmd):
                self.assertEqual(decision(run(cmd)), "none", cmd)


class ConsequentialCommands(unittest.TestCase):
    ASK = [
        "git commit -m x", "rtk git commit -m x", "git push", "rtk git push origin main", "git push --force",
        "git merge develop", "git rebase main", "git reset --hard HEAD~1", "git tag v1",
        "alembic upgrade head", ".venv/bin/alembic upgrade head", "cd backend && .venv/bin/alembic downgrade -1",
        "alembic stamp head", "docker push repo/img:1", "docker compose up -d", "docker-compose up",
        "kubectl apply -f k8s/", "kubectl delete pod x", "terraform apply", "terraform destroy",
        "ssh user@host", "scp a user@host:b", "rsync -av a/ host:b/", "gcloud run deploy svc --image x",
        "gh pr create --fill", "gh pr merge 12", "gh release create v1", "ls && git push",
        # other stacks' migrations and seeds
        "php artisan migrate", "php artisan migrate:fresh --seed", "./artisan db:wipe", "vendor/bin/sail artisan migrate:rollback",
        "python manage.py migrate", "python3 ./manage.py flush --no-input", "./manage.py loaddata fixtures.json",
        "bin/rails db:migrate", "rails db:drop", "rake db:reset", "bundle exec rails db:migrate", "bundle exec rake db:drop",
        "npx prisma migrate deploy", "prisma migrate reset", "npx --yes prisma db push", "pnpm exec prisma migrate dev",
        "npx knex migrate:latest", "npx sequelize-cli db:migrate", "npx typeorm migration:run", "typeorm schema:drop",
        "poetry run alembic upgrade head", "uv run alembic downgrade -1", "pipenv run python manage.py migrate",
        "dotnet ef database update", "flyway migrate", "liquibase update", "diesel migration run", "sqlx database reset",
        "goose up",
        # infrastructure and deploys
        "helm upgrade --install app ./chart", "pulumi up", "cdk deploy", "sam deploy --guided", "serverless deploy",
        "vercel", "vercel --prod", "vercel deploy", "fly deploy", "netlify deploy --prod", "ansible-playbook site.yml",
        "cd app && npx prisma migrate reset",
        # wrappers, shells and git global options
        "sh -c 'git commit -m x'", "bash -c \"git push origin main\"", "eval 'git push'", "nice git push", "time git push",
        "env GIT_AUTHOR_NAME=a git commit -m x", "git -C . commit -m x", "git -c user.name=a commit -m x",
        "git --git-dir=.git push", "sudo docker push repo/img",
        # RTK subcommands that run another command, RTK global flags, nesting and rtk run (sh -c)
        "rtk proxy git push", "rtk err git push", "rtk test git push", "rtk summary git push", "rtk run git push",
        "rtk bypass git push", "rtk -v proxy git push", "rtk --ultra-compact git push", "rtk -u git push",
        "rtk --skip-env git push", "rtk -vv err --skip-env git push", "rtk bypass git commit -m x",
        "rtk proxy rtk bypass git push", "rtk err env X=1 git push", 'rtk run "git push"', 'rtk run -c "git push"',
        'rtk run --command="git push"',
        "rtk err 'git push'", "rtk test 'git push'", "rtk summary 'git push'", "rtk proxy 'git push'",
        "rtk bypass 'git push'", "rtk err 'true && git push'", "/opt/homebrew/bin/rtk git push",
        "/opt/homebrew/bin/rtk bypass git push",
    ]
    NONE = [
        "git status", "git diff", "git log --oneline", "rtk git status", "git commit --help | head -1" if False else "git show HEAD",
        "alembic heads", ".venv/bin/alembic current", "docker ps", "docker compose ps", "kubectl get pods",
        "terraform plan", "gh pr view 12", "gh pr list", "echo git push", "cat notes/git-push-guide.md",
        # read-only or test forms of the same tools
        "php artisan migrate:status", "php artisan test", "php artisan route:list", "python manage.py test",
        "python manage.py showmigrations", "python manage.py makemigrations", "rails db:migrate:status",
        "npx prisma generate", "npx prisma migrate status", "npx knex migrate:status", "dotnet ef migrations list",
        "flyway info", "liquibase status", "helm list", "pulumi preview", "cdk diff", "vercel ls", "fly status",
        "bundle exec rspec", "bundle exec rails db:migrate:status", "poetry run pytest -q", "uv run ruff check .",
        "npx typeorm migration:show", "sh -c 'git status'", "git -C . status", "time pytest -q",
        "rtk bypass git log -3", "rtk err pytest -q", "rtk test cargo test", "rtk summary ls", 'rtk run "git status"',
        "rtk err 'pytest -q'", "rtk proxy 'git status'", "rtk git log --grep 'git push'",
    ]

    def test_ask(self):
        for cmd in self.ASK:
            with self.subTest(cmd=cmd):
                res = run(cmd)
                self.assertEqual(decision(res), "ask", f"{cmd!r}: {res.stdout} {res.stderr}")

    def test_no_opinion(self):
        for cmd in self.NONE:
            with self.subTest(cmd=cmd):
                self.assertEqual(decision(run(cmd)), "none", cmd)


class ProjectAskCommands(unittest.TestCase):
    """A project lists its own consequential commands in .claude/factory.json → askCommands."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = self.tmp.name
        os.makedirs(os.path.join(self.project, ".claude"))
        with open(os.path.join(self.project, ".claude", "factory.json"), "w") as fh:
            json.dump({"askCommands": ["make deploy", "bundle exec cap production", "php artisan queue:restart"]}, fh)

    def tearDown(self):
        self.tmp.cleanup()

    def test_listed_prefixes_ask(self):
        for cmd in ("make deploy", "make deploy ENV=prod", "rtk make deploy", "bundle exec cap production deploy",
                    "php artisan queue:restart", "ls && make deploy"):
            with self.subTest(cmd=cmd):
                res = run(cmd, self.project)
                self.assertEqual(decision(res), "ask", f"{cmd!r}: {res.stdout} {res.stderr}")
                self.assertIn("askCommands", res.stdout)

    def test_other_commands_unaffected(self):
        for cmd in ("make test", "make deployment-docs", "bundle exec rspec", "php artisan queue:work"):
            with self.subTest(cmd=cmd):
                self.assertEqual(decision(run(cmd, self.project)), "none", cmd)

    def test_missing_or_broken_config_is_ignored(self):
        self.assertEqual(decision(run("make deploy", "/tmp")), "none")
        with open(os.path.join(self.project, ".claude", "factory.json"), "w") as fh:
            fh.write("{not json")
        self.assertEqual(decision(run("make deploy", self.project)), "none")
        self.assertEqual(decision(run("git push", self.project)), "ask")


class Robustness(unittest.TestCase):
    def test_non_bash_and_bad_input_pass_through(self):
        payload = {"tool_name": "Read", "tool_input": {"file_path": ".env"}}
        res = subprocess.run([sys.executable, "-I", HOOK], input=json.dumps(payload), capture_output=True, text=True)
        self.assertEqual(res.returncode, 0)
        res = subprocess.run([sys.executable, "-I", HOOK], input="garbage", capture_output=True, text=True)
        self.assertEqual(res.returncode, 0)

    def test_unbalanced_quotes_still_checked(self):
        self.assertEqual(decision(run("cat .env 'oops")), "deny")


if __name__ == "__main__":
    unittest.main()
