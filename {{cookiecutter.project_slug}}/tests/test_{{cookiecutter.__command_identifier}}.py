from pathlib import Path

import click
import numpy as np
import pytest
import vpype as vp
import vpype_cli
from click.testing import CliRunner


def test_geometry() -> None:
    # `execute()` runs a pipeline like the CLI does, and returns the resulting document
    doc = vpype_cli.execute("{{ cookiecutter.command_name }} --count 2 --pitch 1in")

    assert list(doc.layers) == [1]
    inner, outer = doc.layers[1]
    np.testing.assert_allclose(inner, [-96 - 96j, 96 - 96j, 96 + 96j, -96 + 96j, -96 - 96j])
    np.testing.assert_allclose(outer, 2 * inner)


def test_invalid_count() -> None:
    with pytest.raises(click.BadParameter):
        vpype_cli.execute("{{ cookiecutter.command_name }} --count 0")


def test_write_svg(tmp_path: Path) -> None:
    path = tmp_path / "output.svg"
    args = ["{{ cookiecutter.command_name }}", "layout", "10cmx10cm", "write", str(path)]
    result = CliRunner().invoke(vpype_cli.cli, args)

    assert result.exit_code == 0, result.output
    lines, width, height = vp.read_svg(str(path), quantization=1)
    assert len(lines) == 5
    cm = vp.convert_length("1cm")
    assert (width, height) == pytest.approx((10 * cm, 10 * cm))
    assert lines.bounds() == pytest.approx((2.5 * cm, 2.5 * cm, 7.5 * cm, 7.5 * cm), abs=0.01)
