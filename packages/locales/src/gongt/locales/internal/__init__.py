"""
内部翻译模块，专用于本repo中的所有项目，不对外使用
"""

import pprint
from pathlib import Path

from loguru import logger

from ..cmd import TranslateCompiler
from ..translator import make_translate_func

locales_dir = Path(__file__).parent.parent
_, n_, p_, pn_ = make_translate_func(locales_dir, "gongt")


# 这是 uv run i18n
def main() -> None:
    from gongt.cli import REPO_ROOT, BinaryType, argparser, initialize

    argparser.add_argument("--compile-only", action="store_true")
    (args,) = initialize(binary_type=BinaryType.DEVELOPMENT)

    compiler = TranslateCompiler(REPO_ROOT, locales_dir)
    compiler.add_source_dirs("internal", "packages", "scripts", "tools")
    compiler.add_languages("zh", "en")
    compiler.add_domains("gongt")
    if not args.compile_only:
        compiler.extract()
        compiler.update()
    compiler.compile()
    logger.success("operation done")


__all__ = ["_", "n_", "p_", "pn_"]
