from typing import Literal, TypeAlias, TypedDict, Unpack

RGB: TypeAlias = tuple[int, int, int]
# 颜色类型，支持 #RRGGBB 和 (r,g,b)
Color: TypeAlias = str | RGB


StyleNames = Literal[
    "bold",  # 粗体
    "dim",  # 变暗
    "italic",  # 斜体
    "blink",  # 闪烁
    "blink_fast",  # 快闪
    "inverse",  # 反色
    "hidden",  # 隐藏
    "underline",  # 下划线
    "underline_double",  # 双下划线
    "underline_wavy",  # 波浪下划线
    "underline_dotted",  # 点下划线
    "underline_dashed",  # 虚线下划线
    "strike",  # 删除线
    "overline",  # 上划线
]


class StylesDict(TypedDict, total=False):
    bold: bool
    dim: bool
    italic: bool
    blink: bool
    blink_fast: bool
    inverse: bool
    hidden: bool
    underline: bool
    underline_double: bool
    underline_wavy: bool
    underline_dotted: bool
    underline_dashed: bool
    strike: bool
    overline: bool


escape_values: dict[str, str] = {
    "bold": "1",
    "dim": "2",
    "italic": "3",
    "blink": "5",
    "blink_fast": "6",
    "inverse": "7",
    "hidden": "8",
    "underline": "4",
    "underline_double": "4:2",
    "underline_wavy": "4:3",
    "underline_dotted": "4:4",
    "underline_dashed": "4:5",
    "strike": "9",
    "overline": "53",
}

reverse_values: dict[str, int] = {
    "bold": 22,
    "dim": 22,
    "italic": 23,
    "blink": 25,
    "blink_fast": 25,
    "inverse": 27,
    "hidden": 28,
    "underline": 24,
    "underline_double": 24,
    "underline_wavy": 24,
    "underline_dotted": 24,
    "underline_dashed": 24,
    "strike": 29,
    "overline": 55,
    "foreground": 39,
    "background": 49,
}


class TerminalStyle:
    """
    表示终端样式（CSI转义序列）
    包括几种基础样式和真彩色，不支持索引色
    """

    styles: StylesDict
    foreground: RGB | None = None
    background: RGB | None = None

    def __init__(
        self,
        foreground: Color | None = None,
        background: Color | None = None,
        **style: Unpack[StylesDict],
    ):
        self.styles = StylesDict(**style)
        self.foreground = to_rgb(foreground)
        self.background = to_rgb(background)

    def open(self) -> str:
        components = set[str]()
        for k, v in self.styles.items():
            if v:
                components.add(escape_values[k])
        if self.foreground:
            components.add(
                f"38;2;{self.foreground[0]};{self.foreground[1]};{self.foreground[2]}"
            )
        if self.background:
            components.add(
                f"48;2;{self.background[0]};{self.background[1]};{self.background[2]}"
            )

        if not components:
            return ""
        return f"\x1b[{';'.join(str(c) for c in components)}m"

    def close(self) -> str:
        components = set[int]()
        for k, v in self.styles.items():
            if v:
                components.add(reverse_values[k])
        if self.foreground:
            components.add(reverse_values["foreground"])
        if self.background:
            components.add(reverse_values["background"])
        if not components:
            return ""
        return f"\x1b[{';'.join(str(c) for c in components)}m"

    def is_empty(self) -> bool:
        return (
            not self.foreground
            and not self.background
            and not any(self.styles.values())
        )

    def wrap(self, text: str) -> str:
        open = self.open()
        if open:
            return open + text + self.close()
        else:
            return text


def to_rgb(c: Color | None) -> RGB | None:
    if c is None:
        return None
    if isinstance(c, str):
        if c.startswith("#"):
            c = c.lstrip("#")
        num = int(c, 16)
        return ((num >> 16) & 0xFF, (num >> 8) & 0xFF, num & 0xFF)
    return c
