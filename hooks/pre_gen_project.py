"""Validate the template variables, before anything is generated."""

import keyword
import re
import sys

PROJECT_SLUG = {{ cookiecutter.project_slug|jsonify }}
PROJECT_IDENTIFIER = {{ cookiecutter.project_identifier|jsonify }}
COMMAND_NAME = {{ cookiecutter.command_name|jsonify }}
COMMAND_IDENTIFIER = {{ cookiecutter.__command_identifier|jsonify }}
VERSION = {{ cookiecutter.version|jsonify }}
AUTHOR_GITHUB_ID = {{ cookiecutter.author_github_id|jsonify }}
FREE_TEXT = {
    "project_name": {{ cookiecutter.project_name|jsonify }},
    "project_description": {{ cookiecutter.project_description|jsonify }},
    "author_name": {{ cookiecutter.author_name|jsonify }},
}

# A plug-in command silently replaces the built-in command of the same name. CI checks that this
# list is up to date.
BUILT_IN_COMMANDS = set(
    """
    alpha arc begin circle circlecrop color crop dbdump dbsample ellipse end eval filter
    forfile forlayer frame grid interpolate layout lcopy ldelete line linemerge lineshuffle
    linesimplify linesort lmove lreverse lswap multipass name pagerotate pagesize pens penwidth
    propclear propdel propget proplist propset random read rect reloop repeat reverse rotate
    scale scaleto script show skew snap splitall splitdist squiggles stat text translate trim
    write
    """.split()
)

# Names used by the example command, which its function must not shadow.
NAMES_IN_CODE = {"click", "float", "int", "np", "range", "vp", "vpype_cli"}

errors = []

if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", PROJECT_SLUG):
    errors.append(
        f"project_slug {PROJECT_SLUG!r} must be made of lowercase letters, digits, and single "
        "hyphens (it is derived from project_name by default)"
    )

if not re.fullmatch(r"[a-z][a-z0-9_]*", PROJECT_IDENTIFIER) or keyword.iskeyword(
    PROJECT_IDENTIFIER
):
    errors.append(
        f"project_identifier {PROJECT_IDENTIFIER!r} must be a valid lowercase Python identifier "
        "(it is derived from project_slug by default)"
    )
elif PROJECT_IDENTIFIER in {"click", "numpy", "vpype", "vpype_cli", "vpype_viewer"}:
    errors.append(
        f"project_identifier {PROJECT_IDENTIFIER!r} is the name of a package used by the plug-in"
    )

if not re.fullmatch(r"[a-z][a-z0-9]*([-_][a-z0-9]+)*", COMMAND_NAME) or len(COMMAND_NAME) > 30:
    errors.append(
        f"command_name {COMMAND_NAME!r} must start with a lowercase letter, be made of lowercase "
        "letters, digits, and single hyphens, and have at most 30 characters"
    )
elif COMMAND_NAME in BUILT_IN_COMMANDS:
    errors.append(f"command_name {COMMAND_NAME!r} is already a built-in vpype command")
elif keyword.iskeyword(COMMAND_IDENTIFIER) or COMMAND_IDENTIFIER in NAMES_IN_CODE:
    errors.append(f"command_name {COMMAND_NAME!r} conflicts with a name used in the Python code")

if not re.fullmatch(r"(0|[1-9]\d*)(\.(0|[1-9]\d*))+((a|b|rc)\d+)?", VERSION):
    errors.append(f"version {VERSION!r} must look like 0.1.0 or 1.0.0rc1")

if not re.fullmatch(r"[A-Za-z0-9]+(-[A-Za-z0-9]+)*", AUTHOR_GITHUB_ID):
    errors.append(f"author_github_id {AUTHOR_GITHUB_ID!r} is not a valid GitHub user name")

for name, value in FREE_TEXT.items():
    if not value.strip() or re.search(r'["\\\x00-\x1f\x7f]', value):
        errors.append(
            f"{name} {value!r} must be a non-empty single line, without double quotes or "
            "backslashes"
        )

if errors:
    sys.exit("\n".join(f"ERROR: {error}" for error in errors))
