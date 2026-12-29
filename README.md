# cookiecutter-vpype-plugin

[Cookiecutter](https://github.com/cookiecutter/cookiecutter) template for [*vpype*](https://github.com/abey79/vpype) plug-ins.

The generated project contains a working example command, tests, linting, type checking, a GitHub Actions workflow, and an `AGENTS.md` file which teaches coding agents how to write *vpype* commands. The only requirement is [uv](https://docs.astral.sh/uv/getting-started/installation/).

## With a coding agent

The [`create-vpype-plugin`](https://github.com/abey79/vpype/tree/master/skills/create-vpype-plugin) skill in the *vpype* repository guides an agent from the idea to the published repository. Without it, a prompt like this one works too:

> Create a vpype plug-in which [...]. Generate the project with `uvx cookiecutter gh:abey79/cookiecutter-vpype-plugin --no-input project_name=vpype-foo command_name=foo project_description="..." author_name="..." author_github_id=...` with my details, then read its AGENTS.md and replace the example command.

## Manually

Answer the questions asked by:

```bash
uvx cookiecutter gh:abey79/cookiecutter-vpype-plugin
```

Then check that everything works, and look at the example command:

```bash
cd vpype-my-plugin
uv sync
uv run just check
uv run vpype my-plugin show
```

Next, edit the command in `src/` and its tests in `tests/`. `AGENTS.md` is a good introduction for humans too. The project is not a git repository yet: run `git init -b main`, and commit all the files, including `uv.lock`.

## Variables

| Variable | Description | Default |
|---|---|---|
| `project_name` | Name of the project, usually `vpype-something` | `vpype-my-plugin` |
| `project_slug` | Name of the package and of the GitHub repository | from `project_name` |
| `project_identifier` | Name of the Python package | from `project_slug` |
| `project_description` | One-line description | `My vpype plug-in` |
| `command_name` | Name of the command, as typed in the CLI (may contain hyphens) | from `project_slug`, without `vpype-` |
| `version` | Initial version | `0.1.0` |
| `author_name` | Your name, for the license and the package metadata | `John Doe` |
| `author_github_id` | Your GitHub user name | `jdoe` |
| `publish_to_pypi` | `yes` to include a workflow which publishes tagged versions to PyPI | `no` |

Texts must be on a single line, without double quotes or backslashes.
