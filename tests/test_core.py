from __future__ import annotations

from fractions import Fraction
import random
import unittest

from src.core import (
    ConversionError,
    ConversionResult,
    PHASE_ORDER,
    convert,
)


def result_as_fraction(result: ConversionResult, base: int) -> Fraction:
    """把不含循环节/省略号的转换结果独立解析回有理数。"""

    text = result.result
    sign = -1 if text.startswith("-") else 1
    text = text.lstrip("+-")
    if "." in text:
        whole, frac = text.split(".", 1)
    else:
        whole, frac = text, ""
    numerator = int((whole or "0") + frac, base)
    return Fraction(sign * numerator, base ** len(frac))


class TestIntegerConversions(unittest.TestCase):
    def test_binary_to_decimal_with_fraction(self):
        result = convert("1011.101", 2, 10)
        self.assertEqual(result.result, "11.625")
        self.assertEqual(result.decimal_exact, "11.625")
        self.assertTrue(result.is_exact)
        self.assertFalse(result.is_repeating)
        self.assertFalse(result.truncated)
        self.assertEqual(result.result_label, "有限小数 · 精确值")

    def test_decimal_to_binary_with_fraction(self):
        result = convert("11.625", 10, 2)
        self.assertEqual(result.result, "1011.101")
        self.assertTrue(result.is_exact)
        self.assertEqual(result.integer_digits, "1011")
        self.assertEqual(result.fractional_display, "101")

    def test_hex_to_binary(self):
        self.assertEqual(convert("A.8", 16, 2).result, "1010.1")
        self.assertEqual(convert("ff.8", 16, 2).result, "11111111.1")

    def test_binary_to_hex(self):
        self.assertEqual(convert("1010.1", 2, 16).result, "A.8")

    def test_octal_and_decimal(self):
        self.assertEqual(convert("17.4", 8, 10).result, "15.5")
        self.assertEqual(convert("15.5", 10, 8).result, "17.4")

    def test_decimal_to_hex(self):
        self.assertEqual(convert("255", 10, 16).result, "FF")
        self.assertEqual(convert("4095", 10, 16).result, "FFF")

    def test_invalid_hex_digits_are_uppercased(self):
        result = convert("aF", 16, 2)
        self.assertEqual(result.result, "10101111")
        self.assertEqual(result.normalized_input, "AF")

    def test_leading_and_trailing_zeros_are_normalized(self):
        result = convert("000101.0100", 2, 10)
        self.assertEqual(result.result, "5.25")
        self.assertEqual(result.normalized_input, "101.01")
        self.assertEqual(result.decimal_exact, "5.25")


class TestSignsAndSpecialForms(unittest.TestCase):
    def test_negative_binary_to_decimal(self):
        self.assertEqual(convert("-101.01", 2, 10).result, "-5.25")
        self.assertEqual(convert("-101.01", 2, 10).decimal_exact, "-5.25")

    def test_negative_decimal_to_binary(self):
        result = convert("-5.25", 10, 2)
        self.assertEqual(result.result, "-101.01")
        self.assertEqual(result.integer_digits, "101")

    def test_negative_zero_is_zero(self):
        result = convert("-0.000", 10, 2)
        self.assertEqual(result.result, "0")
        self.assertEqual(result.decimal_exact, "0")
        self.assertEqual(result.normalized_input, "0")

    def test_positive_sign_and_omitted_leading_zero(self):
        self.assertEqual(convert("+101", 2, 10).result, "5")
        self.assertEqual(convert(".5", 10, 2).result, "0.1")
        self.assertEqual(convert("5.", 10, 2).result, "101")
        self.assertEqual(convert(".101", 2, 10).result, "0.625")

    def test_same_base_still_gives_steps(self):
        result = convert("1A.F", 16, 16)
        self.assertEqual(result.result, "1A.F")
        self.assertTrue(any("除基取余" in s.title for s in result.steps))
        self.assertTrue(any("乘基取整" in s.title for s in result.steps))

    def test_zero_has_no_division_rows(self):
        result = convert("0", 10, 16)
        self.assertEqual(result.result, "0")
        self.assertTrue(any("整数部分为 0" in s.title for s in result.steps))
        self.assertTrue(any("小数部分为 0" in s.title for s in result.steps))

    def test_source_decimal_skips_positional_expansion(self):
        result = convert("11.625", 10, 2)
        self.assertIn("输入已是十进制", [s.title for s in result.steps])
        self.assertTrue(result.steps[0].title == "输入已是十进制")

    def test_target_decimal_skips_division_and_multiplication(self):
        result = convert("1011.101", 2, 10)
        titles = [s.title for s in result.steps]
        self.assertIn("目标进制是十进制", titles)
        self.assertFalse(any("除基取余" in title for title in titles))
        self.assertFalse(any("乘基取整" in title for title in titles))

    def test_spacing_only_around_input_is_ignored(self):
        self.assertEqual(convert("   +101.01 \t", 2, 10).result, "5.25")


class TestRepeatingDecimals(unittest.TestCase):
    def test_one_tenth_decimal_to_binary(self):
        result = convert("0.1", 10, 2)
        self.assertEqual(result.result, "0.0(0011)")
        self.assertEqual(result.cycle, "0011")
        self.assertTrue(result.is_repeating)
        self.assertTrue(result.is_exact)
        self.assertFalse(result.truncated)
        self.assertEqual(result.result_label, "循环小数 · 括号内为循环节")
        self.assertTrue(any(s.title == "发现循环节" for s in result.steps))

    def test_one_fifth_decimal_to_binary_is_purely_repeating(self):
        result = convert("0.2", 10, 2)
        self.assertEqual(result.result, "0.(0011)")
        self.assertEqual(result.cycle, "0011")

    def test_one_fifth_decimal_to_octal(self):
        result = convert("0.2", 10, 8)
        self.assertEqual(result.result, "0.(1463)")
        self.assertEqual(result.cycle, "1463")

    def test_repeating_binary_to_decimal_is_not_supported_as_input(self):
        with self.assertRaises(ConversionError):
            convert("0.0(0011)", 2, 10)

    def test_long_cycle_is_truncated_honestly(self):
        result = convert("0.00001", 10, 2, max_fraction_digits=12)
        self.assertTrue(result.truncated)
        self.assertFalse(result.truncated is False)
        self.assertFalse(result.is_repeating)
        self.assertFalse(result.is_exact)
        self.assertTrue(result.result.endswith("…"))
        self.assertEqual(result.result_label, "截断显示 · 未四舍五入")
        self.assertTrue(any(s.title == "达到显示位数上限" for s in result.steps))

    def test_cycle_not_closed_within_small_limit_is_truncated(self):
        result = convert("0.2", 10, 2, max_fraction_digits=3)
        self.assertEqual(result.result, "0.001…")
        self.assertTrue(result.truncated)
        self.assertFalse(result.is_repeating)
        self.assertIsNone(result.cycle)

    def test_finite_conversion_beyond_limit_is_marked_truncated(self):
        # 1 / 2^13 = 0.0000000000001₂，需要 13 位小数，超过默认的 12 位。
        result = convert("0.0001220703125", 10, 2)
        self.assertEqual(result.decimal_exact, "0.0001220703125")
        self.assertTrue(result.truncated)
        self.assertEqual(result.result, "0." + "0" * 12 + "…")

    def test_cycle_detected_exactly_at_limit(self):
        result = convert("0.2", 10, 2, max_fraction_digits=4)
        self.assertEqual(result.result, "0.(0011)")
        self.assertTrue(result.is_repeating)
        self.assertTrue(result.is_exact)
        self.assertFalse(result.truncated)


class TestPrecisionAndRandomProperties(unittest.TestCase):
    def test_integer_beyond_float_precision(self):
        # 2^53 + 1，超出 IEEE-754 双精度能连续表示的整数范围。
        result = convert("9007199254740993", 10, 16)
        self.assertEqual(result.result, "20000000000001")
        back = convert(result.result, 16, 10)
        self.assertEqual(back.result, "9007199254740993")

    def test_very_large_binary_integer(self):
        text = "1" + "0" * 62 + "1"
        result = convert(text, 2, 16)
        self.assertEqual(result.result, "8000000000000001")
        self.assertEqual(convert(result.result, 16, 2).result, text)

    def test_random_exact_conversions_round_trip(self):
        rng = random.Random(2026)
        digit_chars = "0123456789ABCDEF"
        bases = (2, 8, 10, 16)
        checked = 0
        for _ in range(250):
            source = rng.choice(bases)
            target = rng.choice(bases)
            whole = "".join(
                rng.choice(digit_chars[:source])
                for _ in range(rng.randint(1, 8))
            )
            whole = whole.lstrip("0") or "0"
            frac_len = rng.randint(0, 4)
            frac = "".join(
                rng.choice(digit_chars[:source]) for _ in range(frac_len)
            ).rstrip("0")
            raw = whole + ("." + frac if frac else "")
            sign = rng.choice(("", "-"))
            if whole == "0" and not frac:
                sign = ""
            result = convert(sign + raw, source, target)

            # 给定随机种子的普通样本不应触发长周期截断；若精确则做独立数值校验。
            if result.truncated or result.is_repeating:
                continue
            digits = (whole + frac)
            expected = Fraction(int(digits, source), source ** len(frac))
            if sign:
                expected = -expected
            self.assertEqual(result_as_fraction(result, target), expected)
            checked += 1
        self.assertGreater(checked, 150)


class TestValidation(unittest.TestCase):
    def test_empty_inputs(self):
        for raw in ("", "   ", "+", "-", ".", "+.", "-."):
            with self.subTest(raw=raw):
                with self.assertRaises(ConversionError):
                    convert(raw, 10, 2)

    def test_multiple_points(self):
        with self.assertRaisesRegex(ConversionError, "小数点只能出现一次"):
            convert("1.2.3", 10, 2)

    def test_invalid_digit_for_base(self):
        samples = (("102", 2), ("19", 8), ("A", 10), ("G", 16))
        for raw, base in samples:
            with self.subTest(raw=raw, base=base):
                with self.assertRaisesRegex(ConversionError, "不是合法"):
                    convert(raw, base, 10)

    def test_internal_space_is_rejected(self):
        with self.assertRaisesRegex(ConversionError, "不是合法"):
            convert("1 01", 2, 10)

    def test_digit_limit(self):
        with self.assertRaisesRegex(ConversionError, "最多支持 64 位"):
            convert("1" * 65, 2, 10)
        # 限制按数字字符数计算：即使前面都是 0，第 65 个数字字符也应被拒绝。
        with self.assertRaisesRegex(ConversionError, "最多支持 64 位"):
            convert("0" * 64 + "1", 2, 10)
        # 恰好 64 位应当允许。
        self.assertEqual(convert("0" * 63 + "1", 2, 10).result, "1")

    def test_unsupported_base(self):
        with self.assertRaisesRegex(ConversionError, "仅支持"):
            convert("10", 3, 10)
        with self.assertRaisesRegex(ConversionError, "仅支持"):
            convert("10", 10, 36)

    def test_invalid_fraction_limit(self):
        for value in (0, 49, -1):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    convert("1", 10, 2, max_fraction_digits=value)


class TestSteps(unittest.TestCase):
    def test_phase_order_and_final_step(self):
        for raw, source, target in (
            ("1011.101", 2, 10),
            ("11.625", 10, 2),
            ("0.1", 10, 2),
            ("-A.8", 16, 8),
            ("0", 16, 2),
        ):
            with self.subTest(raw=raw, source=source, target=target):
                result = convert(raw, source, target)
                phase_indices = [PHASE_ORDER.index(step.phase) for step in result.steps]
                self.assertEqual(phase_indices, sorted(phase_indices))
                self.assertEqual(result.steps[-1].phase, "结果")
                self.assertIn(f"_{target}", result.steps[-1].formula)
                self.assertTrue(all(step.title and step.formula and step.explanation
                                    for step in result.steps))

    def test_expected_step_count_for_binary_fraction(self):
        # 1 步“输入已是十进制” + 4 次除法 + 1 步逆序 + 3 次乘法 + 1 步终止 + 1 步结果
        result = convert("11.625", 10, 2)
        self.assertEqual(len(result.steps), 11)
        titles = [step.title for step in result.steps]
        self.assertEqual(titles[1], "除基取余 · 第 1 次")
        self.assertEqual(titles[5], "逆序读取余数")
        self.assertEqual(titles[6], "乘基取整 · 第 1 位")
        self.assertEqual(titles[-2], "余数为 0，小数终止")
        self.assertEqual(titles[-1], "合并符号、整数与小数部分")

    def test_hex_digit_explanations_show_letter_mapping(self):
        result = convert("255", 10, 16)
        titles_and_formulas = "\n".join(s.title + "\n" + s.formula for s in result.steps)
        self.assertIn("余 15（F）", titles_and_formulas)
        self.assertIn("逆序读取余数", titles_and_formulas)

    def test_positional_expansion_contains_weights_and_exact_values(self):
        result = convert("101.1", 2, 10)
        formulas = [s.formula for s in result.steps if s.phase == "展开"]
        self.assertTrue(any("2^2" in formula for formula in formulas))
        self.assertTrue(any("2^(-1)" in formula for formula in formulas))
        self.assertIn("原数 = 5.5", formulas)

    def test_normal_integer_conversion(self):
        """正常输入：十进制整数转二进制"""
        result = convert("42", 10, 2)
        self.assertEqual(result.result, "101010")
        self.assertTrue(result.is_exact)

    def test_zero_boundary(self):
        """边界情况：数字 0"""
        result = convert("0", 10, 2)
        self.assertEqual(result.result, "0")
        self.assertTrue(result.is_exact)

    def test_normal_fraction_conversion(self):
        """正常输入：十进制小数转二进制"""
        result = convert("0.5", 10, 2)
        self.assertEqual(result.result, "0.1")
        self.assertTrue(result.is_exact)

    def test_invalid_input_raises_error(self):
        """异常输入：非法数字应抛出 ConversionError"""
        with self.assertRaises(ConversionError):
            convert("123", 2, 10)

if __name__ == "__main__":
    unittest.main(verbosity=2)
