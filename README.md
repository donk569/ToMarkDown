# ToMarkDown

一键将任意文档转换为 Markdown。基于 [Microsoft MarkItDown](https://github.com/microsoft/markitdown)，提供可视化浏览器操作界面。

## 功能

- 📥 **拖拽转换** — 拖文件/文件夹到网页，一键批量转 Markdown
- 📂 **自动打开** — 转换完成后自动弹出 `.md` 文件
- 🎨 **可视化界面** — 深色主题、实时进度条、结果列表
- 📄 **多格式支持** — PDF / DOCX / PPTX / XLSX / HTML / EPUB / CSV / JSON / 图片 / 音频 / ZIP 等

## 快速开始

### 1. 安装依赖

```bash
pip install markitdown[all]
```

### 2. 启动

**Windows:** 双击 `启动.bat`

**手动启动:**

```bash
python ToMarkDown.py
```

浏览器将自动打开 `http://localhost:8765`

### 3. 使用

1. 拖拽文件或文件夹到网页
2. 点击「开始转换」
3. `.md` 文件自动保存到 `output/` 目录并打开

## 目录结构

```
ToMarkDown/
├── 启动.bat          # Windows 一键启动
├── ToMarkDown.py     # 主程序（Python 标准库，零依赖）
├── output/           # 转换结果输出目录
└── README.md
```

## 系统要求

- Python 3.10+
- Windows / macOS / Linux
- [MarkItDown](https://github.com/microsoft/markitdown)

## 许可

MIT License

## 致谢

本项目基于 Microsoft 的 [MarkItDown](https://github.com/microsoft/markitdown) 构建。
