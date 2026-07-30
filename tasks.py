from invoke import task


@task
def fmt(ctx):
    ctx.run("uvx ruff check --fix")
    ctx.run("uvx ruff check --select I --fix")
    ctx.run("uvx ruff format")
    ctx.run("git ls-files -z -- '*.html' | xargs -0r djade")


@task
def qa(ctx):
    ctx.run("uvx ruff check")
    ctx.run("git ls-files -z -- '*.html' | xargs -0r djade --check")
    ctx.run("uv run python cloud/manage.py check")
    ctx.run("uv run python cloud/manage.py makemigrations --check --dry-run")
    ctx.run("uv run pytest")


@task
def gen_secret_key(ctx):
    ctx.run('python -c "import secrets; print(secrets.token_urlsafe(50))"')


@task
def setup_ci(ctx):
    ctx.run("git config core.hooksPath automation")
