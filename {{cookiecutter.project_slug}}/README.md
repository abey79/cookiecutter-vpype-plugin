# {{ cookiecutter.project_name }}

{{ cookiecutter.project_description }}

This is a plug-in for [*vpype*](https://github.com/abey79/vpype), the Swiss Army knife of vector graphics for pen plotters.

## Usage

```bash
vpype {{ cookiecutter.command_name }} --count 10 --pitch 3mm layout a5 write output.svg
```

Run `vpype {{ cookiecutter.command_name }} --help` for the list of options.

## Installation

With [uv](https://docs.astral.sh/uv/):

```bash
{%- if cookiecutter.publish_to_pypi == "yes" %}
uv tool install --python 3.13 "vpype[all]" --with {{ cookiecutter.project_slug }}
{%- else %}
uv tool install --python 3.13 "vpype[all]" --with git+https://github.com/{{ cookiecutter.author_github_id }}/{{ cookiecutter.project_slug }}
{%- endif %}
```

This replaces any existing *vpype* installation made with uv, **including its plug-ins**. List your current plug-ins with `uv tool list --show-with`, and add a `--with` option for each one you want to keep.

## Development

```bash
git clone https://github.com/{{ cookiecutter.author_github_id }}/{{ cookiecutter.project_slug }}
cd {{ cookiecutter.project_slug }}
uv sync
uv run vpype {{ cookiecutter.command_name }} show
uv run just check
```

Run `uv run just` for the list of development commands.
{%- if cookiecutter.publish_to_pypi == "yes" %}

## Releasing

One-time setup, which lets GitHub Actions publish without an API token: on PyPI, add a [pending trusted publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) with project name `{{ cookiecutter.project_slug }}`, owner `{{ cookiecutter.author_github_id }}`, repository `{{ cookiecutter.project_slug }}`, workflow `release.yml`, and environment `pypi`.

For each release:

1. Set the version with `uv version X.Y.Z`, update `CHANGELOG.md`, commit, and push.
2. Once CI passes, push the tag: `git tag X.Y.Z && git push origin X.Y.Z`. This publishes to PyPI, which cannot be undone.
{%- endif %}

## License

MIT, see [LICENSE](LICENSE).
