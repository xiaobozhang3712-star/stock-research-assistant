"""股票代码工具。"""

_PREFIX_MAP = {"6": "SH", "9": "SH", "0": "SZ", "1": "SZ", "2": "SZ", "3": "SZ", "4": "BJ", "8": "BJ"}


def normalize_code(code: str) -> str:
    """归一化代码为 600519.SH 格式。"""
    code = code.strip().upper().replace(".", "")
    if len(code) != 6 or not code.isdigit():
        raise ValueError(f"非法股票代码: {code}")
    exchange = _PREFIX_MAP.get(code[0], "SH")
    return f"{code}.{exchange}"


def is_valid_code(code: str) -> bool:
    """校验代码格式。"""
    try:
        normalize_code(code)
        return True
    except ValueError:
        return False
