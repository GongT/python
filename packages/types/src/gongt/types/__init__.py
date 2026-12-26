import os
from typing import TypeAlias

PathLike: TypeAlias = str | os.PathLike[str]
CommandType: TypeAlias = tuple[PathLike, *tuple[str, ...]]
