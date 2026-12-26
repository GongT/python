import sys

from gongt.locales.internal import _

from .stack_trace import (
    DEFAULT_COLORIZE,
    format_exception,
    format_stack_summary,
    print_exception,
    set_project_local,
    writeln,
)


def register(force: bool = False):
    if force:
        sys.excepthook = lambda exc_type, exc_value, exc_tb: writeln(
            f"\n\x1b[48;5;9;5;1m {_("Unhandled Exception")} \x1b[0m 💥 "
            + format_exception(exc_type, exc_value, exc_tb, colorize=True)
            + "\n"
        )
    elif DEFAULT_COLORIZE:
        sys.excepthook = lambda exc_type, exc_value, exc_tb: writeln(
            f"\n\x1b[48;5;9;5;1m {_("Unhandled Exception")} \x1b[0m 💥 "
            + format_exception(exc_type, exc_value, exc_tb)
            + "\n"
        )


__all__ = [
    "format_exception",
    "format_stack_summary",
    "print_exception",
    "set_project_local",
]
