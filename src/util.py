import ast
import logging
import math
import operator
import re
import unicodedata
from typing import Any


_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
_UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def log(message: Any) -> None:
    logging.info("%s", message, stacklevel=2)


def millis_from(*, hours: int = 0, minutes: int = 0, seconds: int = 0) -> int:
    return (hours * 3_600 + minutes * 60 + seconds) * 1_000


def clean_challenge_text(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text)
    return "".join(char for char in normalized if unicodedata.category(char) != "Cf")


def calculate_expression(expression: str) -> int | float:
    if len(expression) > 128:
        raise ValueError("Math challenge expression is too long")

    tree = ast.parse(expression, mode="eval")

    def evaluate(node: ast.AST) -> int | float:
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and type(node.value) is int:
            if abs(node.value) > 1_000_000_000:
                raise ValueError("Math challenge number is too large")
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
            left = evaluate(node.left)
            right = evaluate(node.right)
            result = _BINARY_OPERATORS[type(node.op)](left, right)
            if abs(result) > 1_000_000_000 or (
                isinstance(result, float) and not math.isfinite(result)
            ):
                raise ValueError("Math challenge result is out of range")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
            return _UNARY_OPERATORS[type(node.op)](evaluate(node.operand))
        raise ValueError("Math challenge contains unsupported syntax")

    return evaluate(tree)


def challenge_expression(content: str) -> str:
    lines = clean_challenge_text(content).splitlines()
    if len(lines) < 3:
        raise ValueError("Math challenge expression is missing")

    expression = lines[2].replace("**", "").replace("\ufe0f", "").strip()
    for symbol, replacement in (
        ("x", "*"),
        ("×", "*"),
        ("✖", "*"),
        ("➕", "+"),
        ("＋", "+"),
        ("➖", "-"),
        ("－", "-"),
        ("−", "-"),
    ):
        expression = expression.replace(symbol, replacement)

    if not re.fullmatch(r"[0-9+\-*/().\s]+", expression):
        raise ValueError(f"Invalid math expression: {expression!r}")
    return expression
