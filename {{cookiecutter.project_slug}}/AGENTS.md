# Agent guidelines

{{ cookiecutter.project_name }} is a plug-in for [*vpype*](https://github.com/abey79/vpype), a command-line tool to create, process, and export vector graphics for pen plotters. Documentation: [concepts](https://vpype.readthedocs.io/en/latest/fundamentals.html), [API](https://vpype.readthedocs.io/en/latest/api.html).

## Commands

- `uv run just check` runs all the checks (lint, format, types, tests). It must pass before each commit. `uv run just format` fixes what can be fixed automatically.
- `uv run vpype {{ cookiecutter.command_name }} --help` runs the working tree. A bare `vpype` may be another installation, without this plug-in.
- Add runtime dependencies with `uv add`, and commit `uv.lock`. The dev environment includes `vpype[all]`, but users may not have the viewer: do not import matplotlib, PySide6, or Pillow unless you add them.

To add a command, create a module in `src/{{ cookiecutter.project_identifier }}/`, add a line to `[project.entry-points."vpype.plugins"]` in `pyproject.toml`, and run `uv sync`. Without the entry point, *vpype* does not see the command. If the module fails to import, `vpype COMMAND --help` shows the traceback.

## Choosing the command type

Commands are chained in a pipeline: `vpype read in.svg mycommand linesort write out.svg`. The decorator from `vpype_cli` sets what the function receives and returns:

| Decorator | Use it to | Function |
|---|---|---|
| `@generator` | create geometry | `f(...) -> LineCollection`, added to the target layer |
| `@layer_processor` | transform each layer independently | `f(lines, ...) -> LineCollection`, called once per layer |
| `@global_processor` | work across layers, or on the page size | `f(document, ...) -> Document` |
| `@block_processor` | run the commands nested in `begin ... end` several times or in a modified context | `f(state, processors, ...) -> None`, calls `execute_processors(processors, state)` |

Prefer the first two: they get a `--layer` option automatically, so do not add one. The type decorator goes below the `click` options.

**Do one thing, and leave the rest to the built-in commands.** Do not add options for reading or writing files, page size and centering (`layout`), transforms (`translate`, `scale`, `rotate`), cropping (`crop`), colors and pens (`color`, `penwidth`, `pens`), or plotting optimization (`linemerge`, `linesort`, `linesimplify`, `reloop`). See `uv run vpype --help` for the full list.

## Geometry

- A `vpype.LineCollection` is one layer: a sequence of paths. Each path is a 1D numpy array of complex numbers (`x + 1j * y`), so a translation is an addition, and a rotation is a multiplication by `np.exp(1j * angle)`.
- There are only polylines. Approximate curves with segments, about 0.1mm long (`vpype.convert_length("0.1mm")`). A path is closed if its last point equals its first one.
- Paths with fewer than two points are silently dropped. A dot is a path with two identical points.
- Coordinates are floats in CSS pixels (1/96 inch), with the **y axis pointing down**. Never expose pixels to users: use `LengthType`, and defaults with units (`"5mm"`).
- A `vpype.Document` contains the layers (`document.layers`, a `dict` of layer ID to `LineCollection`, starting at 1) and the page size (`document.page_size`, which may be `None`).

Layers also carry metadata: color, pen width, name... **A layer processor which returns a plain `LineCollection()` loses it.** Build the result with `lines.clone()`, which creates an empty collection with the same metadata:

```python
import click
import vpype as vp
import vpype_cli


@vpype_cli.cli.command("shift-odd", group="Plugins")
@click.argument("offset", type=vpype_cli.LengthType())
@vpype_cli.layer_processor
def shift_odd(lines: vp.LineCollection, offset: float) -> vp.LineCollection:
    """Move every other path to the right by OFFSET."""
    result = lines.clone()
    for i, line in enumerate(lines):
        result.append(line + offset if i % 2 else line)
    return result
```

A global processor can modify `document` in place and return it. Use `document.replace(new_lines, layer_id)` to change the geometry of a layer and keep its metadata. To start from an empty copy, use `document.clone(keep_layers=True)`, which keeps the page size and the metadata of the document and of its layers.

## Command-line interface

- Use the parameter types of `vpype_cli` instead of those of `click`: `LengthType`, `AngleType` (gives degrees), `IntegerType`, `FloatType`, `TextType`, `PageSizeType`, `ChoiceType`, `IntRangeType`, `FloatRangeType`, `PathType`, `FileType`. They let users pass expressions (`--pitch "%2*cm%"`) and properties (`"{vp_name}"`). Write defaults as strings, which are converted like user input.
- The docstring is the help displayed to users: explain what the command does and include an example. Describe every option with `help=`. `click` rewraps paragraphs, so separate them with blank lines, and check the result with `--help`.
- For errors caused by user input, raise `click.BadParameter` or `click.UsageError`. Use `logging` for diagnostics (`logging.info()` is only displayed with `vpype -v`), and `click.echo()` if the purpose of the command is to print something.
- For randomness, use the global generators (`np.random.uniform()`, `random.random()`...), without seeding them. *vpype* seeds them, and `vpype --seed 42 ...` must give reproducible results. `np.random.default_rng()` ignores this seed.

## Testing

`vpype_cli.execute("mycommand --option 1cm")` runs a pipeline and returns the resulting `Document`. Pass an input document as second argument to test processors, and `global_opt="--seed 42"` to test randomness. Check exact coordinates rather than only counts, and cover the edge cases: empty layers, dots, closed paths. For processors, also check that metadata is preserved.

Passing tests do not show that a drawing looks right. **Render the result to an image and look at it:**

```bash
mkdir -p output
uv run vpype {{ cookiecutter.command_name }} layout a5 write output/result.svg
uv run --with resvg-py python -c "import resvg_py; open('output/result.png', 'wb').write(resvg_py.svg_to_bytes(svg_path='output/result.svg', background='white', dpi=192))"
```

Keep the `dpi` argument: without it, rendering fails with "SVG has an invalid size", because *vpype* writes sizes in cm. `output/` is ignored by git. `show` opens a window and blocks: only use it if the user asks. To check numbers instead, end a pipeline with `stat`.

## Installation by users

Plug-ins must be installed in the same environment as *vpype*:

```bash
uv tool install --python 3.13 "vpype[all]" --with git+https://github.com/{{ cookiecutter.author_github_id }}/{{ cookiecutter.project_slug }}
```

Replace `git+https://...` with a PyPI name for a published plug-in, or with a local path. **`uv tool install` removes the plug-ins which are not listed again.** Before running it for a user, run `uv tool list --show-with`, and add a `--with` option for each plug-in to keep.

When the options or the behavior change, update `README.md` and `CHANGELOG.md`.
{%- if cookiecutter.publish_to_pypi == "yes" %} Pushing a version tag publishes to PyPI, which cannot be undone: never do it without the user's explicit go-ahead.
{%- endif %}
