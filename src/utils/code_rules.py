"""The comment rule of this repo, as code: a comment has at most 2 lines, a file or class text at most 5.

Ruff checks the rest: long lines, TODOs and switched-off code. See `ruff.toml`.
"""

import ast
import io
import tokenize
from collections.abc import Iterator

MAX_LINES = 2
MAX_HEADER_LINES = 5


def long_comments(file: str, code: str) -> list[str]:
    """One message for each comment or docstring that is too long."""
    return [
        f"{file}:{line} has a comment of {length} lines, the limit is {limit}"
        for line, length, limit in [*_comment_blocks(code), *_docstrings(code)]
        if length > limit
    ]


def _comment_blocks(code: str) -> Iterator[tuple[int, int, int]]:
    """Comments on lines next to each other are one block."""
    tokens = tokenize.generate_tokens(io.StringIO(code).readline)
    lines = [token.start[0] for token in tokens if token.type == tokenize.COMMENT]
    starts = [line for line in lines if line - 1 not in lines]
    for start in starts:
        length = next(size for size in range(1, len(lines) + 1) if start + size not in lines)
        yield start, length, MAX_HEADER_LINES if start == 1 else MAX_LINES


def _docstrings(code: str) -> Iterator[tuple[int, int, int]]:
    for node in ast.walk(ast.parse(code)):
        if not isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef):
            continue
        text = ast.get_docstring(node)
        if text:
            limit = MAX_HEADER_LINES if isinstance(node, ast.Module | ast.ClassDef) else MAX_LINES
            yield node.body[0].lineno, len(text.splitlines()), limit
