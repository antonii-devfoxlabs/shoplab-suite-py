import ast
import tokenize
from pathlib import Path

# Three rules of the TypeScript suite's .oxlintrc.json that neither Ruff
# nor mypy can check here (lesson A1.15). These tests read the code of
# the suite. They open no browser.
SUITE_FOLDER = Path(__file__).parent.parent
SILENCERS = ["type: ignore", "noqa"]


def code_files() -> list[Path]:
    return [
        path
        for path in sorted(SUITE_FOLDER.rglob("*.py"))
        if ".venv" not in path.parts
    ]


# Where a rule is broken: the file from the suite's folder, and the line
def place(path: Path, line: int) -> str:
    return f"{path.relative_to(SUITE_FOLDER).as_posix()}:{line}"


# page.pause() anywhere, and wait_for_timeout() outside a while loop:
# the one place for a fixed pause is between two reads of a poll
def banned_calls(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    in_a_loop: list[ast.AST] = []
    for loop in ast.walk(tree):
        if isinstance(loop, ast.While):
            in_a_loop += ast.walk(loop)
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not isinstance(node.func, ast.Attribute):
            continue
        method = node.func.attr
        a_sleep = method == "wait_for_timeout" and node not in in_a_loop
        if method == "pause" or a_sleep:
            found.append(f"{place(path, node.lineno)} {method}()")
    return found


# Comments that tell mypy or Ruff to say nothing about a line
def silencing_comments(path: Path) -> list[str]:
    found = []
    with path.open("rb") as file:
        for token in tokenize.tokenize(file.readline):
            if token.type == tokenize.COMMENT and any(
                words in token.string for words in SILENCERS
            ):
                found.append(f"{place(path, token.start[0])} {token.string}")
    return found


def test_no_fixed_sleep_and_no_pause() -> None:
    found = [call for path in code_files() for call in banned_calls(path)]
    assert found == []


def test_no_comment_silences_a_check() -> None:
    found = [
        comment
        for path in code_files()
        for comment in silencing_comments(path)
    ]
    assert found == []
