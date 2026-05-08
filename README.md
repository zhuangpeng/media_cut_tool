# 音视频截取工具

基于 PySide6 的桌面音视频截取工具，支持媒体播放、入出点打点、ffmpeg 截取转码及播出时间段计算。

## 功能

- 视频/音频文件选择与播放（ts, mp4, acc, s48, mp3）
- 入点/出点打点（播放中点击按钮截取当前时间点）
- ffmpeg 截取并转码（视频输出 mp4，音频输出 mp3）
- 播出日期/时间选择，自动计算结束时间
- 自定义输出目录
- 输出文件自动命名：`原文件名_播出日期_开始时间_结束时间`

## 运行环境

- **Python**: 3.10+
- **ffmpeg**: 系统已安装且在 PATH 中
- **操作系统**: Windows / macOS / Linux

## 快速开始

```bash
# 激活 conda 环境（如使用 conda）
source ~/.conda_env && conda activate cut_tool

# 安装依赖
pip install -r requirements.txt

# 运行程序
python main.py
```

## 项目结构

```
├── main.py                      # 程序入口
├── ui/main_window.py            # 主窗口 UI
├── services/
│   ├── player_controller.py     # 播放器控制
│   ├── clip_service.py          # ffmpeg 截取
│   └── time_service.py          # 时间计算
├── utils/
│   ├── validators.py            # 输入校验
│   └── file_naming.py           # 文件名生成
├── tests/                       # 单元测试
├── build_scripts/               # Windows 打包脚本
└── requirements.txt             # Python 依赖
```

## 打包 Windows 便携版

在 Windows 机器上双击运行 `build_scripts/build_win.bat`，或手动执行：

```bash
pip install pyinstaller
pyinstaller --name "音视频截取工具" --onedir --windowed --clean ^
    --add-data "services;services" --add-data "ui;ui" --add-data "utils;utils" ^
    --hidden-import PySide6.QtMultimedia ^
    --hidden-import PySide6.QtMultimediaWidgets ^
    --collect-all PySide6.QtMultimedia ^
    --collect-all PySide6.QtMultimediaWidgets ^
    main.py

python build_scripts/copy_qt_plugins.py "dist\音视频截取工具"
```

生成 `dist/音视频截取工具/` 目录，直接双击 `main.exe` 即可运行。

## GitHub Actions 自动构建

推送 tag 自动打包 Windows 安装包：

```bash
git tag v1.0.0
git push origin v1.0.0
```

构建产物可在 GitHub Actions 页面下载。
