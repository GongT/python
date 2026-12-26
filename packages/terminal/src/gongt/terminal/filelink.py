from pathlib import Path
from typing import override

from gongt.types import PathLike


class LineColumn:
    line: int | None
    col: int | None

    def __init__(self, line: int | None, col: int | None = None):
        self.line = line
        self.col = col

    def colon(self):
        if self.line is None:
            return ""
        if self.col is None:
            return f"{self.line}"
        else:
            return f"{self.line}:{self.col}"

    def fs(self):
        if self.line is None:
            return ""
        return f":{self.line}"

    def comma(self):
        if self.line is None:
            return ""
        if self.col is None:
            return f"{self.line}"
        else:
            return f"{self.line},{self.col}"

    def hash(self):
        if self.line is None:
            return ""
        return "#L" + self.comma()


class FileLink:
    """
    Helper for create file:// hyperlinks in terminal
    """

    path: Path
    text: str | None
    start: LineColumn

    def __init__(
        self,
        path: PathLike,
        display: str | None = None,
        start: LineColumn | None = None,
    ):
        self.path = Path(path).resolve()
        self.text = display
        self.start = start if start else LineColumn(None)

    # 返回默认显示文本，即文件名加行号
    def default_display(self):
        return self.path.name + self.start.fs()

    # 返回显示文本
    def display(self):
        return self.text or self.default_display()

    # 用户应修改此方法，以在终端渲染显示文本
    def render_display(self, display: str) -> str:
        return display

    # 返回文件链接
    def url(self):
        return f"file://{self.path.as_posix()}" + self.start.hash()

    # 返回markdown链接
    def markdown(self):
        return f"[{self.display()}]({self.url()})"

    # 返回html链接
    def anchor(self):
        return f'<a href="{self.url()}">{self.display()}</a>'

    # 返回终端超链接
    def hyperlink(self):
        return f"\x1b]8;;{self.url()}\x1b\\{self.render_display(self.display())}\x1b]8;;\x1b\\"

    @override
    def __str__(self):
        return self.hyperlink()
