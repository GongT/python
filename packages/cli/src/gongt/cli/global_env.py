# pyright: reportConstantRedefinition=false, reportUninitializedInstanceVariable=false

import os
import sys
from typing import Any, final


def truthy(val: str) -> bool:
    return val.lower() in ("1", "true", "yes", "y", "on")


def falsy(val: str) -> bool:
    return val.lower() in ("0", "false", "no", "n", "off", "")


@final
class Calculator:
    def NO_COLOR(self) -> bool:
        if os.environ.get("NO_COLOR"):
            return True
        return False

    def FORCE_COLOR(self) -> bool:
        if truthy(os.environ.get("FORCE_COLOR", "")):
            return True
        return False

    def COLOR(self) -> bool:
        if app_env.NO_COLOR:
            return False
        if app_env.FORCE_COLOR:
            return True
        return sys.stderr.isatty()
    
    def LOG_LEVEL(self) -> str:
        raise ValueError("log level not set")


@final
class ApplicationEnvironment:
    NO_COLOR: bool
    FORCE_COLOR: bool
    COLOR: bool
    LOG_LEVEL: str # 需要提前设置才能读取，相当于一个全局变量

    _calc: Calculator

    def __init__(self):
        self._calc = Calculator()

    def __getattr__(self, name: str, /) -> Any:
        value = getattr(self._calc, name)()
        setattr(self, name, value)
        return value


app_env = ApplicationEnvironment()
__all__ = ["app_env"]
