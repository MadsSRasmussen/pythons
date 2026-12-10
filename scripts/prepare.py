import os
import re
import sys
import tomllib
import pathlib
import typing

NAMESPACE = "studsgaard"
NAME_RE = re.compile(r"[a-z0-9][a-z0-9-]*")
VERSION_RE = re.compile(r"\d+\.\d+\.\d+")

VERSION_LINE_RE = re.compile(r"^(version[ \t]*=[ \t]*)([\"'])[^\"'\n]*\2", re.MULTILINE)

def fail(message: str) -> typing.NoReturn:
    print(f"error: {message}")
    sys.exit(1)

def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: release.py <tag>")
    
    name, separator, version = sys.argv[1].rpartition("@v")
    if not (separator and NAME_RE.fullmatch(name) and VERSION_RE.fullmatch(version)):
        fail("invalid tag")

    pyproject = pathlib.Path("packages") / name / "pyproject.toml"
    if not pyproject.is_file():
        fail(f"package not found: {pyproject}")
    
    old_content = pyproject.read_text()
    project = tomllib.loads(old_content).get("project")
    if project is None:
        fail(f"no project table:{pyproject}")
    dist = project.get("name")
    if not dist:
        fail(f"no name in project table: {pyproject}")


    old_version = project.get("version")
    new_content, count = VERSION_LINE_RE.subn(
        rf"\g<1>\g<2>{version}\g<2>", old_content, count=1,
    )
    if not count:
        fail(f"no version line: {pyproject}")

    pyproject.write_text(new_content)

    if github_output := os.environ.get("GITHUB_OUTPUT"):
        with open(github_output, "a") as f:
            f.write(f"dist={dist}\n")

    print(f"{name}: {old_version} -> {version}")

if __name__ == "__main__":
    main()
