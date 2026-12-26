import string
import sys
from typing import TYPE_CHECKING, Any

from gongt.terminal import FileLink, LineColumn, TerminalStyle
from loguru import logger

from .global_env import app_env

if TYPE_CHECKING:
    from loguru import LoggedStr, Logger, Record

formatter = string.Formatter()


def vformat(
    format_string: Any, args: tuple[Any, ...], kwargs: dict[Any, Any]
) -> tuple[str, dict[Any, Any]]:
    used_args: set[str | int] = set()
    result, _ = formatter._vformat(format_string, args, kwargs, used_args, 2)

    used_pos: list[int] = []
    for key_or_pos in used_args:
        if isinstance(key_or_pos, int):
            used_pos.append(key_or_pos)
        else:
            del kwargs[key_or_pos]

    unused = ""
    for idx, arg in enumerate(args):
        if idx not in used_pos:
            unused += " " + str(arg)

    if unused:
        result += " #Invalid number of positional arguments# " + unused
    return result, kwargs


def patch_logger():
    """
    Monkey Patch

    原本 loguru 会立即格式化消息

    但控制台输出需要一些额外信息，这里将所有传入的东西放到一个单独字段里，在控制台输出的sink里会用到这个字段
    TODO: 希望是只有控制台输出才翻译，目前都是翻译了，这样比较简单

    默认多余的格式化参数会被丢弃，这里改成记录下来（放到 record.extra 里）
    """
    from gongt.locales.internal import _

    LoggerClass = type(logger)
    _orig_log = getattr(LoggerClass, "_log")
    if _orig_log is None:
        raise RuntimeError("loguru._log is missing")

    # def _log(self, level, from_decorator, options, message, args, kwargs):
    def monkey_patch_log(
        self: Logger,
        level: Any,
        from_decorator: Any,
        _options: Any,
        message: LoggedStr,
        args: Any,
        kwargs: Any,
    ):
        # print("monkey_patch_log: called", message)
        if type(message) is not str:
            message = str(message)  # TODO: 格式化模板字符串

        message = _(message)
        formatted, unused_kwargs = vformat(message, args, kwargs)

        r = self
        # Note: self.opt(depth=1) preserves any .bind() context on `self`

        exception, depth, record, lazy, colors, raw, capture, patchers, extra = _options
        options = (
            exception,
            depth + 1,
            record,
            lazy,
            colors,
            raw,
            capture,
            patchers,
            extra,
        )

        _orig_log(
            r,
            level,
            from_decorator,
            options,
            formatted,
            [],
            unused_kwargs,
        )

    # print("replaced log method")
    setattr(LoggerClass, "_log", monkey_patch_log)


def create_console_sink(logger: Logger, log_level: str, enqueue: bool):

    default_format = "[{level}] {message} {extra}\n{exception}"

    def formatter(record: Record) -> str:
        # print(record)
        lvl = record.get("level")
        if not lvl:
            return default_format
        lvlno = lvl.no

        color_wrapper = TerminalStyle()
        if lvlno <= 5:  # trace
            color_wrapper.foreground = (0x77, 0x77, 0x77)
        elif lvlno <= 10:  # debug
            color_wrapper.foreground = (0x7D, 0x7D, 0x7D)
        elif lvlno <= 20:  # info
            pass
        elif lvlno <= 30:  # warning
            if lvlno == 25:  # special - success
                color_wrapper.foreground = (0, 0xFF, 0)
            else:
                color_wrapper.foreground = (0xDD, 0xDD, 0)
        elif lvlno <= 40:  # error
            color_wrapper.foreground = (0xDD, 0, 0)
            color_wrapper.styles["bold"] = True
        elif lvlno <= 50:  # critical
            color_wrapper.foreground = (0xFF, 0, 0)
            color_wrapper.styles["bold"] = True
            color_wrapper.styles["blink"] = True

        file = record.get("file")
        if file and file.path:
            link = FileLink(file.path, "{level}")
            if lvlno > 10:
                link.render_display = lambda display: color_wrapper.wrap(display)
            line = record.get("line")
            if line:
                link.start = LineColumn(line)
            lvl_part = link.hyperlink()
        else:
            lvl_part = "[{level}]"

        r = f"[{lvl_part}] {{message}}\n"
        if record.get("extra"):
            r += " {extra}\n"

        if lvlno <= 10:
            r = color_wrapper.wrap(r)

        if record.get("exception"):
            r += "{exception}"

        return r

    logger.add(
        sys.stderr,
        format=formatter if app_env.COLOR else default_format,
        level=log_level,
        colorize=app_env.COLOR,
        enqueue=enqueue,
    )
