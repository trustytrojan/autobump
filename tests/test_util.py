import unittest

from src.util import (
    calculate_expression,
    challenge_expression,
    clean_challenge_text,
    millis_from,
)


class UtilTests(unittest.TestCase):
    def test_millis_from_combines_units(self) -> None:
        self.assertEqual(millis_from(hours=1, minutes=2, seconds=3), 3_723_000)

    def test_challenge_expression_normalizes_unicode_operators(self) -> None:
        challenge = "Please answer the question below\n\n**2 ✖️ 3 ➕ 4**"
        expression = challenge_expression(challenge)
        self.assertEqual(expression, "2 * 3 + 4")
        self.assertEqual(calculate_expression(expression), 10)

    def test_challenge_expression_removes_invisible_format_chars(self) -> None:
        self.assertEqual(clean_challenge_text("2\u200b+3"), "2+3")

    def test_calculator_rejects_non_arithmetic_syntax(self) -> None:
        with self.assertRaises(ValueError):
            calculate_expression("__import__('os').system('false')")

    def test_calculator_rejects_large_expressions(self) -> None:
        with self.assertRaises(ValueError):
            calculate_expression("9" * 129)


if __name__ == "__main__":
    unittest.main()
