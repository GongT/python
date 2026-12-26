import re
from pathlib import Path

from loguru import logger


def main() -> None:
    from gongt.cli import initialize

    from .cmd import compile, extract, support_languages, update

    (parser,) = initialize()
    parser.add_argument("--domain", "-d", help="domain name", required=True)
    parser.add_argument("--compile-only", action="store_true", help="only compile")
    parser.add_argument(
        "--languages", action="extend", nargs="+", help="language IDs to use"
    )
    parser.add_argument("--directory", default=".", help="change working directory")

    args = parser.parse_args()

    root = Path(args.directory).resolve()
    if re.match(r"^\w+$", args.domain) is None:
        raise ValueError("Invalid domain")

    support_languages(*args.languages)
    if not args.compile_only:
        extract(root)
        update(root)
    compile(root, args.domain)
    logger.success("operation done")
