"""Check dependency boundaries in every backend package."""

import ast
from pathlib import Path

SERVER = Path(__file__).parent.parent / "nextcour"


def imports(path):
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name
        elif isinstance(node, ast.ImportFrom):
            assert not node.level, f"Use absolute imports in {path.name}"
            for alias in node.names:
                yield f"{node.module}.{alias.name}"


def test_web_and_internet_code_stay_in_their_own_files():
    for path in SERVER.rglob("*.py"):
        file = path.relative_to(SERVER).as_posix()
        for name in imports(path):
            package = name.split(".")[0]
            if package in {"flask", "flask_limiter", "werkzeug"}:
                assert file in {"__init__.py", "api/routes.py", "api/security.py"}, file
            if package == "requests":
                assert file in {"data/mal_client.py", "data/llm_client.py"}, file


def test_domain_only_depends_on_domain_and_standard_library():
    import sys

    for path in (SERVER / "domain").rglob("*.py"):
        for name in imports(path):
            if name.split(".")[0] not in sys.stdlib_module_names:
                assert name.startswith("nextcour.domain."), (path.name, name)
