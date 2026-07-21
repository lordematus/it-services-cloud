from invoke import task


@task
def fmt(ctx):
    ctx.run("uvx ruff check --select I --fix")
    ctx.run("uvx ruff format")


@task
def qa(ctx):
    ctx.run("uvx ruff check")
    ctx.run("uv run python cloud/manage.py test")
