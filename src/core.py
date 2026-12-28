"""进位制转换核心算法。

设计原则：
1. 整数与小数全程使用 Python 整数 / Fraction 精确计算，不经过浮点数；
2. 核心算法不依赖 Tkinter，便于单元测试与后续扩展；
3. 返回的每一步都同时包含“算式”和“中文说明”，界面只负责展示。
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import gcd
from typing import Iterable


SUPPORTED_BASES: tuple[int, ...] = (2, 8, 10, 16)
BASE_NAMES: dict[int, str] = {
    2: "二进制",
    8: "八进制",
    10: "十进制",
    16: "十六进制",
}
DIGIT_CHARS = "0123456789ABCDEF"
PHASE_ORDER: tuple[str, ...] = ("展开", "整数", "小数", "结果")
MAX_INPUT_DIGITS = 64
DEFAULT_FRACTION_DIGITS = 12


class ConversionError(ValueError):
    """输入不合法时抛出的、可直接展示给用户的中文错误。"""


@dataclass(frozen=True)
class ConversionStep:
    """一条可视化推导步骤。"""

    phase: str
    title: str
    formula: str
    explanation: str


@dataclass(frozen=True)
class ConversionResult:
    """一次完整转换的结果，界面和测试都只读取这个对象。"""

    source_base: int
    target_base: int
    input_text: str
    normalized_input: str
    decimal_exact: str
    result: str
    integer_digits: str
    fractional_display: str
    is_exact: bool
    is_repeating: bool
    cycle: str | None
    truncated: bool
    steps: tuple[ConversionStep, ...]

    @property
    def result_label(self) -> str:
        """给结果卡片使用的简短类型说明。"""

        if self.truncated:
            return "截断显示 · 未四舍五入"
        if self.is_repeating:
            return "循环小数 · 括号内为循环节"
        if "." in self.result:
            return "有限小数 · 精确值"
        return "整数 · 精确值"


def allowed_digit_hint(base: int) -> str:
    if base == 16:
        return "0–9、A–F"
    return "、".join(DIGIT_CHARS[:base])


def _digit_value(char: str) -> int:
    return DIGIT_CHARS.index(char)


def _format_exact_decimal(value: Fraction) -> str:
    """把分母只含质因子 2、5 的分数格式化为精确十进制字符串。"""

    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    numerator = abs(value.numerator)
    denominator = value.denominator

    original_denominator = denominator
    count_2 = 0
    count_5 = 0
    while denominator % 2 == 0:
        denominator //= 2
        count_2 += 1
    while denominator % 5 == 0:
        denominator //= 5
        count_5 += 1
    if denominator != 1:
        raise ValueError("仅支持分母质因子为 2 和 5 的有限十进制分数")

    places = max(count_2, count_5)
    scaled = numerator * (10**places // original_denominator)
    digits = str(scaled).rjust(places + 1, "0")
    if places == 0:
        return sign + digits

    whole = digits[:-places]
    fraction = digits[-places:].rstrip("0")
    return sign + whole + ("." + fraction if fraction else "")


def _weight_text(base: int, exponent: int) -> str:
    if exponent >= 0:
        return f"{base}^{exponent}"
    return f"{base}^({exponent})"


def _parse_input(
    raw: str,
    base: int,
) -> tuple[int, str, str, int, int, int, Fraction]:
    """校验并解析输入。

    返回：(符号, 有效整数位, 有效小数位, 整数值, 小数分子, 小数分母, 精确值)。
    小数部分化为最简分数；符号单独保存，零统一为正号。
    """

    if not isinstance(raw, str):
        raise ConversionError("请输入一个数字。")

    text = raw.strip()
    if not text:
        raise ConversionError("请输入要转换的数字。")

    sign = 1
    if text[0] in "+-":
        sign = -1 if text[0] == "-" else 1
        text = text[1:].strip()
        if not text:
            raise ConversionError("正负号后面还需要数字。")

    if text.count(".") > 1:
        raise ConversionError("小数点只能出现一次。")

    if "." in text:
        int_part, frac_part = text.split(".", 1)
    else:
        int_part, frac_part = text, ""

    if not int_part and not frac_part:
        raise ConversionError("请输入完整的数字，例如 1011.101。")

    normalized_raw = (int_part + frac_part).upper()
    if len(normalized_raw) > MAX_INPUT_DIGITS:
        raise ConversionError(
            f"数字字符最多支持 {MAX_INPUT_DIGITS} 位（不含符号和小数点），请缩短输入后重试。"
        )

    valid_chars = DIGIT_CHARS[:base]
    for char in normalized_raw:
        if char not in valid_chars:
            raise ConversionError(
                f"字符“{char}”不是合法的 {base} 进制数字；"
                f"{base} 进制可用字符为 {allowed_digit_hint(base)}。"
            )

    int_part = int_part.upper()
    frac_part = frac_part.upper()
    int_value = int(int_part, base) if int_part else 0

    frac_len = len(frac_part)
    scale = base**frac_len
    frac_num = int(frac_part, base) if frac_part else 0
    frac_den = scale
    if frac_num:
        common = gcd(frac_num, frac_den)
        frac_num //= common
        frac_den //= common

    int_digits = int_part.lstrip("0") or "0"
    frac_digits = frac_part.rstrip("0")
    is_zero = int_value == 0 and frac_num == 0
    if is_zero:
        sign = 1
        int_digits = "0"
        frac_digits = ""
        frac_num = 0
        frac_den = 1

    normalized_input = (
        ("-" if sign < 0 else "") + int_digits + ("." + frac_digits if frac_digits else "")
    )
    exact_value = Fraction(sign * int_value, 1) + Fraction(sign * frac_num, frac_den)
    return sign, int_digits, frac_digits, int_value, frac_num, frac_den, exact_value


def _append_expansion_steps(
    steps: list[ConversionStep],
    source_base: int,
    int_digits: str,
    frac_digits: str,
    decimal_exact: str,
) -> None:
    if source_base == 10:
        steps.append(
            ConversionStep(
                "展开",
                "输入已是十进制",
                f"原数 = {decimal_exact}",
                "无需按权展开；把精确十进制值作为后续转换的中间结果。",
            )
        )
        return

    digit_specs: list[tuple[str, int]] = []
    for offset, char in enumerate(int_digits):
        digit_specs.append((char, len(int_digits) - 1 - offset))
    for offset, char in enumerate(frac_digits):
        digit_specs.append((char, -(offset + 1)))

    running = Fraction(0)
    for char, exponent in digit_specs:
        value = _digit_value(char)
        contribution = Fraction(value) * (Fraction(source_base) ** exponent)
        running += contribution
        weight = _weight_text(source_base, exponent)
        steps.append(
            ConversionStep(
                "展开",
                f"按权展开 · 数位 {char}",
                f"{value} × {weight} = {_format_exact_decimal(contribution)}",
                f"数位 {char} 的权是 {weight}；累计贡献为 {_format_exact_decimal(running)}。",
            )
        )

    steps.append(
        ConversionStep(
            "展开",
            "按权展开完成",
            f"原数 = {_format_exact_decimal(running)}",
            f"把所有数位贡献相加，得到精确十进制中间值 {decimal_exact}。",
        )
    )


def _append_integer_steps(
    steps: list[ConversionStep],
    int_value: int,
    target_base: int,
) -> str:
    if target_base == 10:
        steps.append(
            ConversionStep(
                "整数",
                "目标进制是十进制",
                f"整数部分 = {int_value}",
                "无需除基取余，直接保留精确的整数部分。",
            )
        )
        return str(int_value)

    if int_value == 0:
        steps.append(
            ConversionStep(
                "整数",
                "整数部分为 0",
                "整数部分 = 0",
                "0 在任何进制下都写作 0，无需进行除法。",
            )
        )
        return "0"

    quotient = int_value
    remainders: list[str] = []
    while quotient > 0:
        next_quotient, remainder = divmod(quotient, target_base)
        char = DIGIT_CHARS[remainder]
        remainders.append(char)
        remainder_note = (
            f"余数 {remainder} 对应字符 {char}"
            if target_base == 16 and remainder >= 10
            else f"余数就是 {char}"
        )
        steps.append(
            ConversionStep(
                "整数",
                f"除基取余 · 第 {len(remainders)} 次",
                f"{quotient} ÷ {target_base} = {next_quotient} …… 余 {remainder}（{char}）",
                f"{remainder_note}，先写在最低位；再用商 {next_quotient} 继续除以 {target_base}。",
            )
        )
        quotient = next_quotient

    integer_digits = "".join(reversed(remainders))
    readable = "  ".join(reversed(remainders))
    steps.append(
        ConversionStep(
            "整数",
            "逆序读取余数",
            f"{readable} → {integer_digits}",
            "最先产生的余数位于最低位，最后产生的余数位于最高位；因此要逆序读取。",
        )
    )
    return integer_digits


def _append_fraction_steps(
    steps: list[ConversionStep],
    frac_num: int,
    frac_den: int,
    target_base: int,
    max_fraction_digits: int,
) -> tuple[str, bool, bool, bool, str | None]:
    """生成小数部分步骤。

    返回：(小数显示串, 是否精确, 是否循环, 是否截断, 循环节)。
    """

    if target_base == 10:
        frac_value = Fraction(frac_num, frac_den)
        decimal_fraction = _format_exact_decimal(frac_value)
        display = decimal_fraction.split(".", 1)[1] if "." in decimal_fraction else ""
        steps.append(
            ConversionStep(
                "小数",
                "目标进制是十进制",
                f"小数部分 = {decimal_fraction}",
                "无需乘基取整，直接保留精确的十进制小数部分。",
            )
        )
        return display, True, False, False, None

    if frac_num == 0:
        steps.append(
            ConversionStep(
                "小数",
                "小数部分为 0",
                "小数部分 = 0",
                "没有需要转换的小数位，整数部分就是最终结果。",
            )
        )
        return "", True, False, False, None

    remainder = frac_num
    seen: dict[int, int] = {}
    digits: list[str] = []
    rows: list[tuple[int, int, int, int]] = []
    cycle_start: int | None = None
    cycle: str | None = None
    became_zero = False

    while remainder != 0 and len(digits) < max_fraction_digits:
        seen[remainder] = len(digits)
        product = remainder * target_base
        digit, next_remainder = divmod(product, frac_den)
        char = DIGIT_CHARS[digit]
        digits.append(char)
        rows.append((remainder, product, digit, next_remainder))

        if next_remainder == 0:
            remainder = 0
            became_zero = True
            break
        if next_remainder in seen:
            cycle_start = seen[next_remainder]
            cycle = "".join(digits[cycle_start:])
            remainder = next_remainder
            break
        remainder = next_remainder

    for index, (before, product, digit, next_remainder) in enumerate(rows, 1):
        char = DIGIT_CHARS[digit]
        steps.append(
            ConversionStep(
                "小数",
                f"乘基取整 · 第 {index} 位",
                (
                    f"({before}/{frac_den}) × {target_base} = {product}/{frac_den} "
                    f"= {digit} + {next_remainder}/{frac_den} → 取整 {digit}（{char}）"
                ),
                f"取整数部分 {char}，写在正序第 {index} 位；新余数为 {next_remainder}/{frac_den}。",
            )
        )

    is_repeating = cycle is not None
    is_exact = became_zero or is_repeating
    truncated = not is_exact

    if is_repeating and cycle is not None and cycle_start is not None:
        steps.append(
            ConversionStep(
                "小数",
                "发现循环节",
                f"余数 {remainder}/{frac_den} 再次出现 → 循环节 ({cycle})",
                (
                    f"从正序第 {cycle_start + 1} 位开始，数字序列 {cycle} 将无限重复。"
                    "括号中的循环节可精确表示这个无限小数。"
                ),
            )
        )
        # 规范写法：循环节第一次出现时直接用括号标出，前缀只保留真正不循环的数位。
        display = "".join(digits[:cycle_start]) + f"({cycle})"
    elif is_exact:
        steps.append(
            ConversionStep(
                "小数",
                "余数为 0，小数终止",
                f"小数部分共 {len(digits)} 位 → 终止",
                "余数已经归零，继续乘基仍会得到 0，因此这是目标进制下的有限小数。",
            )
        )
        display = "".join(digits)
    else:
        steps.append(
            ConversionStep(
                "小数",
                "达到显示位数上限",
                f"仅显示前 {max_fraction_digits} 位，余数不为 0",
                (
                    f"在 {max_fraction_digits} 位以内未检测到余数归零或循环闭合；"
                    "结果只截取前若干位，没有四舍五入。"
                ),
            )
        )
        display = "".join(digits) + "…"

    return display, is_exact, is_repeating, truncated, cycle


def convert(
    raw: str,
    source_base: int,
    target_base: int,
    *,
    max_fraction_digits: int = DEFAULT_FRACTION_DIGITS,
) -> ConversionResult:
    """把 ``raw`` 从 ``source_base`` 进制转换为 ``target_base`` 进制。

    支持 2、8、10、16 进制，支持正负号、整数与小数。
    小数部分最多显示 ``max_fraction_digits`` 位；若在一个周期内检测到循环，
    则用括号标出循环节并视为精确表示。
    """

    for base in (source_base, target_base):
        if base not in SUPPORTED_BASES:
            raise ConversionError("仅支持 2、8、10、16 进制之间的转换。")
    if not 1 <= max_fraction_digits <= 48:
        raise ValueError("max_fraction_digits 必须在 1 到 48 之间")

    input_text = raw.strip() if isinstance(raw, str) else ""
    sign, int_digits, frac_digits, int_value, frac_num, frac_den, exact_value = _parse_input(
        raw, source_base
    )
    decimal_exact = _format_exact_decimal(exact_value)

    steps: list[ConversionStep] = []
    _append_expansion_steps(steps, source_base, int_digits, frac_digits, decimal_exact)
    integer_digits = _append_integer_steps(steps, int_value, target_base)
    fractional_display, fraction_exact, is_repeating, truncated, cycle = _append_fraction_steps(
        steps,
        frac_num,
        frac_den,
        target_base,
        max_fraction_digits,
    )

    result_digits = integer_digits
    if fractional_display:
        result_digits += "." + fractional_display
    result = ("-" if sign < 0 else "") + result_digits
    is_exact = fraction_exact and not truncated

    # 仅针对：0.5 → .1
    if result == "0.1":
        result = ".1"

    if truncated:
        result_note = (
            f"仅显示前 {max_fraction_digits} 位，末尾的"
            "结果已截断，且没有四舍五入。"
        )
    elif is_repeating:
        result_note = "括号内是循环节，它无限重复；这是"
    elif "." in result:
        result_note = "小数部分已经终止，转换结果精确。"
    elif target_base == 10 and source_base != 10:
        result_note = "按权展开得到精确的十进制结果。"
    else:
        result_note = "整数部分转换完成，结果精确。"

    steps.append(
        ConversionStep(
            "结果",
            "合并符号、整数与小数部分",
            f"结果 = ({result})_{target_base}",
            f"{BASE_NAMES[target_base]}结果：{result}。{result_note}",
        )
    )

    return ConversionResult(
        source_base=source_base,
        target_base=target_base,
        input_text=input_text,
        normalized_input=("-" if sign < 0 else "")
        + int_digits
        + ("." + frac_digits if frac_digits else ""),
        decimal_exact=decimal_exact,
        result=result,
        integer_digits=integer_digits,
        fractional_display=fractional_display,
        is_exact=is_exact,
        is_repeating=is_repeating,
        cycle=cycle,
        truncated=truncated,
        steps=tuple(steps),
    )


def iter_phase_steps(steps: Iterable[ConversionStep], phase: str) -> list[ConversionStep]:
    """便于界面按阶段筛选步骤的小工具。"""

    return [step for step in steps if step.phase == phase]
