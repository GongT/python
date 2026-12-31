# 基础功能库

基础库全部存放于 gongt 这个命名空间里面。

### [cli](../packages/cli)

命令行工具库，包括命令行程序通用功能，初始化argparse、logger等

### [config](../packages/config)

配置文件读写库，支持yaml、json、环境变量文件、ini

主要用于实现配置文件的原位写入（不丢失注释、格式、顺序等）

### [locales](../packages/locales)

基于gettext的多语言支持库

### [stackfmt](../packages/stackfmt)

用于格式化栈信息，删除无效信息便于阅读，自动探测CI等环境避免干扰机读输出

### [terminal](../packages/terminal)

终端操作相关工具，基本的转义序列包装，不依赖外部库。功能简单，不会试图实现一个tui界面

### [types](../packages/types)

常用公共类型，无依赖


# 工具
### [autoindex](../tools/autoindex)

自动索引工具，可（递归）遍历所有py文件，根据其中的特定标记更新所在文件的 `__all__` 变量，并生成总索引文件 `__init__.py`
