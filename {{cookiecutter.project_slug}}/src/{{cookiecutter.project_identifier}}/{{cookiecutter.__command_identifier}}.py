import click
import numpy as np
import vpype as vp
import vpype_cli


@vpype_cli.cli.command("{{ cookiecutter.command_name }}", group="Plugins")
@click.option(
    "-n",
    "--count",
    type=vpype_cli.IntRangeType(min=1),
    metavar="N",
    default="5",
    show_default=True,
    help="Number of squares.",
)
@click.option(
    "-p",
    "--pitch",
    type=vpype_cli.LengthType(),
    default="5mm",
    show_default=True,
    help="Distance between consecutive squares.",
)
@vpype_cli.generator
def {{ cookiecutter.__command_identifier }}(count: int, pitch: float) -> vp.LineCollection:
    """Generate concentric squares centered on the origin.

    For example, draw 10 squares in the middle of an A5 page:

        vpype {{ cookiecutter.command_name }} -n 10 layout a5 write output.svg
    """
    # points are complex numbers, and the path is closed because it ends where it starts
    square = np.array([-1 - 1j, 1 - 1j, 1 + 1j, -1 + 1j, -1 - 1j])
    return vp.LineCollection([square * pitch * (i + 1) for i in range(count)])
