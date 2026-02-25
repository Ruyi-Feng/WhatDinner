# 🍴 WhatDinner — 美食决策助手

一个用 Python + Tkinter 写的小工具，帮你解决「今天吃什么」的难题。支持按距离筛选、按评分加权随机推荐，以及「探索新店」模式。

## 功能

- **多种筛选模式**
  - 学校里 (Dist > 9)
  - 学校附近 (Dist > 7)
  - 周围 (Dist > 5)
  - 不限（默认好评优先）
  - ✨ 探索新店（只从未去过的店里抽）

- **智能推荐**：在符合条件的店铺中，按好评分数加权随机，评分越高越容易被抽中。

- **管理店铺**：可添加新店或更新已有店铺的「店名、距离(0–10)、好评(0–10)、是否去过」。

- **本地数据**：店铺列表保存在 `cache.json`，与程序同目录，可备份或手动编辑。

## 环境要求

- Python 3.x（自带 `tkinter`，一般无需额外安装）
- 仅打包 Windows exe 时需要：PyInstaller（见下方）

## 运行方式

### 方式一：直接运行 Python

```bash
python main.py
```

数据文件 `cache.json` 会生成在脚本所在目录；若不存在则会使用内置默认店铺列表并自动创建。

### 方式二：使用打包好的 exe（Windows）

在 Windows 上可先打包成单文件 exe，然后双击运行：

1. 进入项目目录，执行：
   ```bash
   build_exe.bat
   ```
2. 完成后在 `dist/` 下得到 `WhatDinner.exe`，可复制到任意位置使用。
3. 运行时 `cache.json` 会保存在 **exe 所在目录**。

打包依赖（仅打包时需要）：

```bash
pip install -r requirements-build.txt
# 或
pip install pyinstaller
```

## 项目结构

```
WhatDinner/
├── main.py              # 主程序（Tkinter 界面 + 逻辑）
├── cache.json           # 店铺数据（首次运行后生成，可编辑）
├── requirements-build.txt  # 打包用依赖（PyInstaller）
├── build_exe.bat        # Windows 一键打包脚本
├── LICENSE              # MIT 许可证
└── README.md
```

## 许可证

MIT License · Copyright (c) 2026 Ruyi-Feng
