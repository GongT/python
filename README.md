#


## 依赖树

- tools中的命令行工具
	- packages中的函数库
		- internal/cli
			- packages/stackfmt
				- internal/locales
					- 循环依赖 internal/cli
			
