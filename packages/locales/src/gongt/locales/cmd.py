import os
import subprocess
from collections.abc import Callable
from pathlib import Path

from gongt.types import PathLike
from loguru import logger

DEFAULT_KEYWORDS = [
    "_",  # gettext(...)
    "n_:1,2",  # ngettext(singular, plural, n)
    "p_:1c,2",  # pgettext(context, msgid)
    "pn_:1c,2,3",  # npgettext(context, singular, plural, n)
    # loguru
    "log:2",  # logger.log("SNAKE", "...msg...")
    "trace",
    "debug",
    "info",
    "success",
    "warning",
    "error",
    "critical",
    "format_exception",
]


class TranslateCompiler:
    env: dict[str, str]
    supported_languages: list[str]
    domains: list[str]
    path: Path
    locales_folder: Path
    source_folders: list[Path]
    keywords: list[str]

    # walk回调: 传入路径和是否是目录，返回false忽略它，如果是目录则不进入遍历。默认不过滤
    blacklist: Callable[[Path, bool], bool]

    def __init__(
        self,
        ipath: PathLike,
        locales_folder: PathLike = "locales",
        source_folders: list[PathLike] | None = None,
        supported_languages: list[str] | None = None,
        domains: list[str] | None = None,
    ):
        self.env = os.environ.copy()
        self.env["LANG"] = "C.UTF-8"
        self.path = Path(ipath)
        self.supported_languages = supported_languages or []
        self.domains = domains or []
        lf = Path(locales_folder)
        if not lf.is_absolute():
            lf = self.path / lf
        self.locales_folder = lf

        self.source_folders = []
        for f in source_folders or ["src"]:
            p = Path(f)
            if not p.is_absolute():
                p = self.path / p
            self.source_folders.append(p)

        self.blacklist = lambda _1, _2: False
        self.keywords = [*DEFAULT_KEYWORDS]

    def add_keyword(
        self, fn_name: str, context: int = -1, msg_id: int = -1, plural_id: int = -1
    ):
        name = fn_name
        extra: list[str] = []
        if context >= 0:
            extra.append(f"{context}c")
            if msg_id < 0:
                raise ValueError("msg_id required with context")
        if msg_id >= 0:
            extra.append(f"{msg_id}")
            if plural_id < 0:
                pass
            elif plural_id > msg_id:
                extra.append(f"{plural_id}")
            else:
                raise ValueError("plural_id must be greater than msg_id")

        if extra:
            name += ":" + ",".join(extra)

        self.keywords.append(name)
        return self

    def _run(self, command: list[str], *, cwd: Path) -> None:
        subprocess.run(command, cwd=cwd, env=self.env, check=True)

    def set_blacklist(self, func: Callable[[Path, bool], bool]):
        self.blacklist = func

    def add_source_dirs(self, *dirs: PathLike):
        for d in dirs:
            p = Path(d)
            if not p.is_absolute():
                p = self.path / p
            self.source_folders.append(p)

    def add_languages(self, *lang: str):
        self.supported_languages.extend(lang)

    def add_domains(self, *domain: str):
        self.domains.extend(domain)

    def extract(self) -> None:
        logger.info("scanning Python source files...")

        python_files: list[Path] = []
        for path in self.source_folders:
            logger.debug("read {}", path)
            python_files.extend(path.rglob("*.py"))

        logger.debug("found {} files", len(python_files))
        if len(python_files) == 0:
            raise RuntimeError(f"No Python files found in {self.path}")

        rel_paths: list[str] = sorted(
            p.relative_to(self.path).as_posix() for p in python_files
        )
        output = self.locales_folder / "i18n.pot"

        keywords: list[str] = []
        for k in self.keywords:
            keywords.append(f"--keyword={k}")

        r = subprocess.run(
            [
                "xgettext",
                "--files-from=-",
                "--no-wrap",
                *keywords,
                "--from-code=utf-8",
                "--output=-",
            ],
            cwd=self.path,
            env=self.env,
            input="\n".join(rel_paths) + "\n",
            check=True,
            capture_output=True,
            encoding="utf-8",
        )
        text = r.stdout.replace("charset=CHARSET", "charset=UTF-8")
        output.write_text(text)
        
        logger.success(output)

    def assert_values(self):
        if not self.supported_languages:
            raise ValueError(
                "No supported languages specified, call support_languages first"
            )
        if not self.domains:
            raise ValueError("No domains specified, call add_domains first")

    def update(self) -> None:
        self.assert_values()

        logger.info("updating translations...")
        for lang_name in self.supported_languages:
            wd = self.locales_folder.joinpath(lang_name, "LC_MESSAGES")
            for domain_name in self.domains:
                po_name = f"{domain_name}.po"
                po_file = wd.joinpath(po_name)

                logger.trace(po_file)
                if not po_file.is_file():
                    logger.debug("create new language: {0}", lang_name)
                    po_file.parent.mkdir(parents=True, exist_ok=True)
                    self._run(
                        [
                            "msginit",
                            f"--locale={lang_name}.UTF-8",
                            f"--input={self.locales_folder.joinpath('i18n.pot')}",
                            f"--output={po_name}",
                            "--no-translator",
                        ],
                        cwd=wd,
                    )
                else:
                    logger.debug("merge existing language: {0}", lang_name)
                    self._run(
                        [
                            "msgmerge",
                            "--update",
                            "--backup=none",
                            str(po_name),
                            str(self.locales_folder.joinpath("i18n.pot")),
                        ],
                        cwd=wd,
                    )

    def compile(self) -> None:
        self.assert_values()

        logger.info("compiling mo files...")
        for lang_name in self.supported_languages:
            wd = self.locales_folder.joinpath(lang_name, "LC_MESSAGES")
            for domain_name in self.domains:
                logger.debug(f"  - {wd}/{domain_name}.mo")
                self._run(
                    [
                        "msgfmt",
                        f"{domain_name}.po",
                        "-o",
                        f"{domain_name}.mo",
                    ],
                    cwd=wd,
                )


__all__ = ["TranslateCompiler"]
