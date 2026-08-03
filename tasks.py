from invoke import task


@task
def fmt(ctx):
    ctx.run("uvx ruff check --fix", pty=True)
    ctx.run("uvx ruff check --select I --fix", pty=True)
    ctx.run("uvx ruff format", pty=True)
    ctx.run("git ls-files -z -- '*.html' | xargs -0r djade", pty=True)


@task
def qa(ctx):
    ctx.run("uvx ruff check", pty=True)
    ctx.run("git ls-files -z -- '*.html' | xargs -0r djade --check", pty=True)
    ctx.run("uv run python cloud/manage.py check", pty=True)
    ctx.run("uv run python cloud/manage.py makemigrations --check --dry-run", pty=True)
    ctx.run("uv run pytest", pty=True)


@task
def gen_secret_key(ctx):
    ctx.run('python -c "import secrets; print(secrets.token_urlsafe(50))"', pty=True)


@task
def setup_ci(ctx):
    ctx.run("git config core.hooksPath automation", pty=True)
