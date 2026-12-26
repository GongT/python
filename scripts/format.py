#!/usr/bin/env -S uv run --script

import subprocess
import sys

folders = ["packages", "tools"]


def main() -> None:
    """暂存当前工作区后，依次运行 autoflake、isort 和 black 格式化项目。"""
    subprocess.run(["git", "add", "--all"], check=True)
    subprocess.run([sys.executable, "-m", "autoflake", *folders], check=True)
    subprocess.run([sys.executable, "-m", "isort", *folders], check=True)
    subprocess.run([sys.executable, "-m", "black", *folders], check=True)


if __name__ == "__main__":
    main()
