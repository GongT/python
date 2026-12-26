import gettext
import weakref
from typing import Protocol, TypedDict

from gongt.types import PathLike

translators: weakref.WeakValueDictionary[str, gettext.NullTranslations] = (
    weakref.WeakValueDictionary()
)

# locales_dir = Path(__file__).parent.parent


class gettextCall(Protocol):
    def __call__(self, message: str, /) -> str: ...


class ngettextCall(Protocol):
    def __call__(self, singular: str, plural: str, /, n: int) -> str: ...


class pgettextCall(Protocol):
    def __call__(self, context: str, message: str, /) -> str: ...


class npgettextCall(Protocol):
    def __call__(self, context: str, singular: str, plural: str, /, n: int) -> str: ...


class methods(TypedDict):
    # 基本翻译函数
    _: gettextCall
    # 带复数的翻译函数: 单数, 复数, 数量
    n_: ngettextCall
    # 带上下文的翻译: 上下文, 内容
    p_: pgettextCall
    # 带上下文复数的翻译: 上下文, 单数, 复数, 数量
    pn_: npgettextCall


def make_translator(locales_dir: PathLike, domain: str) -> methods:
    instance = translators.get(domain)
    if not instance:
        instance = gettext.translation(domain, localedir=locales_dir, fallback=True)
        translators[domain] = instance
    return {
        "_": instance.gettext,
        "n_": instance.ngettext,
        "p_": instance.pgettext,
        "pn_": instance.npgettext,
    }


def make_translate_func(
    locales_dir: PathLike, domain: str
) -> tuple[gettextCall, ngettextCall, pgettextCall, npgettextCall]:
    instance = translators.get(domain)
    if not instance:
        instance = gettext.translation(domain, localedir=locales_dir, fallback=True)
        translators[domain] = instance
    return (instance.gettext, instance.ngettext, instance.pgettext, instance.npgettext)
