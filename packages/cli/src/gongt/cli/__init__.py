import argparse
import logging
from enum import Enum
from pathlib import Path
from typing import override

from gongt.cli.global_env import app_env
from loguru import logger as _logger

from .logger import create_console_sink, patch_logger

__cache: Path | None = None


class MyLogLevels(list[str]):
    @override
    def __contains__(self, other: object):
        return super().__contains__(str(other).upper())


argparser = argparse.ArgumentParser()

# this file is internal/cli/src/gongt/cli/__init__.py
REPO_ROOT = Path(__file__).parent.parent.parent.parent.parent.parent
INITIAL_CWD = Path.cwd()

patch_logger()


def is_development_mode() -> bool:
    return REPO_ROOT.joinpath(".git").exists()


def get_nearest_project() -> Path | None:
    global __cache
    if __cache is not None:
        return __cache
    path = INITIAL_CWD
    while not (path / "pyproject.toml").exists():
        if path.parent == path:
            __cache = None
            return None
        path = path.parent
    __cache = path
    return __cache


class BinaryType(Enum):
    # 用于本仓库内部开发的工具
    DEVELOPMENT = "development"
    # 用于对指定代码进行操作的工具
    TARGET = "target"
    # 普通工具
    SELF = "self"


def initialize(
    *,
    binary_type: BinaryType = BinaryType.SELF,
    multi_thread: bool = False,  # loguru的stderr使用enqueue
) -> tuple[argparse.Namespace,]:
    """
    应该在CLI的main中调用（紧挨着设置argparser之后）
    如果脚本用于本项目内部使用，添加参数 internal=True
    """
    from stackfmt import register, set_project_local

    register()

    from gongt.locales.internal import _

    if binary_type is BinaryType.DEVELOPMENT:
        if not is_development_mode():
            raise RuntimeError(_("this script must run inside my repo"))
        if REPO_ROOT != INITIAL_CWD and REPO_ROOT not in INITIAL_CWD.parents:
            raise RuntimeError(f"开发环境错误: {REPO_ROOT} 必须是本项目仓库根目录")
        p = REPO_ROOT
    elif binary_type is BinaryType.TARGET:
        p = get_nearest_project()
        if p is None:
            raise RuntimeError(_("no project found"))
    else:
        import __main__

        script = getattr(__main__, "__file__", None)
        if script is None:
            raise RuntimeError(_("cannot determine script path"))
        p = Path(script).resolve()
        if not p.exists():
            raise RuntimeError(_("cannot determine script path"))

    ps = str(p)
    set_project_local(lambda f: str(f).startswith(ps))

    log_group = argparser.add_mutually_exclusive_group()
    log_group.add_argument(
        "--log-level",
        default="INFO",
        help=_("set log level"),
        choices=MyLogLevels(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]),
    )
    log_group.add_argument("--verbose", "-v", action="count", help=argparse.SUPPRESS)
    log_group.add_argument("--debug", "-d", action="count", help=argparse.SUPPRESS)

    args = argparser.parse_args()
    if args.verbose:
        args.log_level = "TRACE"
    elif args.debug:
        args.log_level = "DEBUG" if args.debug == 1 else "TRACE"
    args.log_level = args.log_level.upper()
    app_env.LOG_LEVEL = args.log_level

    _logger.remove()
    create_console_sink(_logger, log_level=args.log_level, enqueue=multi_thread)

    if args.log_level == "TRACE":
        _logger.trace("log level is: {0}", args.log_level)
    else:
        _logger.debug("log level is: {0}", args.log_level)

    setup_logging_bridge()
    return (args,)


def setup_logging_bridge():
    class InterceptHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            # Get corresponding Loguru level if it exists.
            try:
                level: str | int = _logger.level(record.levelname).name
            except ValueError:
                level = record.levelno

            _logger.log(level, record.getMessage())

    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)


__all__ = [
    "argparser",
    "REPO_ROOT",
    "INITIAL_CWD",
    "is_development_mode",
    "get_nearest_project",
    "initialize",
    "logger",
]
