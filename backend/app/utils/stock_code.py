"""股票代码工具。"""

_PREFIX_MAP = {"6": "SH", "9": "SH", "0": "SZ", "1": "SZ", "2": "SZ", "3": "SZ", "4": "BJ", "8": "BJ"}


def normalize_code(code: str) -> str:
    """归一化代码为 600519.SH 格式，兼容 600519 / 600519.SH / sh600519。"""
    code = code.strip().upper()
    if code.lower().startswith(("sh", "sz", "bj")) and len(code) == 8:
        return f"{code[2:]}.{code[:2]}"
    if "." in code:
        num, suffix = code.split(".", 1)
        suffix = suffix.upper()
    else:
        num, suffix = code, ""
    if len(num) != 6 or not num.isdigit():
        raise ValueError(f"非法股票代码: {code}")
    exchange = suffix if suffix in ("SH", "SZ", "BJ") else _PREFIX_MAP.get(num[0], "SH")
    return f"{num}.{exchange}"


def is_valid_code(code: str) -> bool:
    """校验代码格式。"""
    try:
        normalize_code(code)
        return True
    except ValueError:
        return False
