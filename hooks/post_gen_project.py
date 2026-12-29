"""Remove the unused files and create the lock file."""

import subprocess
import sys
from pathlib import Path

if "{{ cookiecutter.publish_to_pypi }}" != "yes":
    Path(".github/workflows/release.yml").unlink()

# The lock file contains the project's name, so it cannot be part of the template. The project is
# usable without it, so failing here (e.g. when offline) must not discard the generated files.
try:
    subprocess.run(["uv", "lock", "--quiet"], check=True)
except (OSError, subprocess.CalledProcessError) as exc:
    print(
        f"WARNING: could not create uv.lock ({exc}).\n"
        "Run `uv lock` in the project and commit uv.lock: the CI workflow requires it.",
        file=sys.stderr,
    )
