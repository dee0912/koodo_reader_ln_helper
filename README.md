# Koodo Reader Link Tool

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux-lightgrey)

[中文](#中文文档) | [English](#english-documentation)

---

## 中文文档

### 简介

一个用于解决 Koodo Reader 2.1.1 版本取消引用模式导入图书后，图书库中出现重复文件占用存储空间问题的工具。

### 系统要求

- **操作系统**: macOS, Linux
- **Python 版本**: 3.8 或更高版本
- **文件系统**: 支持符号链接 (APFS, ext4, Btrfs 等)
- **权限**: 对书库目录的读写权限

### 兼容性说明

- ✅ **macOS**: 完全支持，推荐使用
- ✅ **Linux**: 完全支持 (Ubuntu, CentOS, Arch 等)

### 背景

Koodo Reader 最新正式版本 2.1.1 取消了使用引用方式导入图书。当用户导入图书时，Koodo Reader 会创建一份图书文件的副本，并将其存储在用户的图书库中。这种方式存在一个问题，即用户的图书库中会出现多份相同的图书文件，导致存储空间的占用增加。

### 功能特性

- **MD5 映射扫描（--scan）**：扫描用户图书目录，计算所有电子书文件的 MD5 值，建立文件映射关系
- **符号链接创建（--link）**：找到 Koodo Reader 书库中的重复文件，用符号链接替换以节省空间
- **增量更新**：只计算新增或修改的文件的 MD5 值
- **安全操作**：删除的文件会移动到系统回收站，支持恢复
- **详细日志**：记录所有操作过程和结果

### 安装与使用

#### 方式一：使用预编译二进制文件（推荐）

1. 从 [Releases](../../releases) 页面下载对应系统的可执行文件
2. 解压下载的文件
3. 直接运行可执行文件：

```bash
# 使用默认配置
./koodo-ln-tool --scan
./koodo-ln-tool --link

# 使用自定义配置文件
./koodo-ln-tool --scan --config my_config.json
./koodo-ln-tool --link --config /path/to/config.json

# 预览模式（不实际执行）
./koodo-ln-tool --scan --dry-run
./koodo-ln-tool --link --dry-run
```

> 💡 **配置说明**：二进制文件完全支持自定义配置，既可以修改默认配置文件，也可以使用 `--config` 参数指定任意位置的配置文件。

#### 方式二：从源码运行

1. 克隆项目：
```bash
git clone <repository-url>
cd koodo-reader-ln-tool
```

2. 创建虚拟环境：
```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
```

3. 安装依赖：
```bash
pip install -r requirements.txt
```

### 使用方法

#### 快速开始

1. **检查路径**：确认你的图书目录和 Koodo Reader 书库位置
   - 默认图书目录：`~/Book/`
   - 默认 Koodo Reader 书库：`~/Book/书库/book/`
   - 如需修改，请参考 [配置](#配置) 部分

2. **扫描建立映射**：
   ```bash
   ./koodo-ln-tool --scan
   ```

3. **创建符号链接**：
   ```bash
   ./koodo-ln-tool --link
   ```

#### 详细使用说明

#### 1. 扫描并建立 MD5 映射

首次使用或添加新书籍后，运行扫描命令：

```bash
# 使用二进制文件
./koodo-ln-tool --scan

# 或使用源码
python koodo_ln_tool.py --scan
```

#### 2. 创建符号链接

在 Koodo Reader 书库中创建符号链接替换重复文件：

```bash
# 使用二进制文件
./koodo-ln-tool --link

# 或使用源码
python koodo_ln_tool.py --link
```

#### 3. 预览模式

查看将要执行的操作，不实际执行：

```bash
# 使用二进制文件
./koodo-ln-tool --scan --dry-run
./koodo-ln-tool --link --dry-run

# 或使用源码
python koodo_ln_tool.py --scan --dry-run
python koodo_ln_tool.py --link --dry-run
```

#### 4. 详细输出

启用详细日志输出：

```bash
# 使用二进制文件
./koodo-ln-tool --scan --verbose

# 或使用源码
python koodo_ln_tool.py --scan --verbose
```

## 配置

### 默认配置

工具使用以下默认配置：

- **用户图书目录**：`~/Book/`
- **Koodo Reader 书库目录**：`~/Book/书库/book/`
- **支持的文件格式**：`pdf`, `epub`, `mobi`, `azw3`
- **MD5 映射文件**：`~/Book/tool/md5_mapping.json`
- **日志目录**：`~/Book/tool/log/`

### 自定义配置

如果您的图书目录和 Koodo Reader 书库不在默认位置，可以通过以下方式自定义：

#### 方法一：修改配置文件

1. 首次运行后，工具会在 `~/Book/tool/config.json` 创建配置文件
2. 编辑该文件修改路径：

```json
{
    "book_directory": "/path/to/your/books/",
    "koodo_library_directory": "/path/to/koodo/library/",
    "supported_formats": ["pdf", "epub", "mobi", "azw3"],
    "md5_mapping_file": "/path/to/your/books/tool/md5_mapping.json",
    "log_directory": "/path/to/your/books/tool/log/",
    "tool_directory": "/path/to/your/books/tool/"
}
```

#### 方法二：使用命令行参数

```bash
# 使用自定义配置文件
./koodo-ln-tool --scan --config /path/to/custom/config.json
./koodo-ln-tool --link --config /path/to/custom/config.json
```

#### 方法三：创建自定义配置文件

您可以参考项目中的 `config.example.json` 示例文件，创建一个新的配置文件，例如 `my_config.json`：

```json
{
    "book_directory": "/Users/username/Documents/Books/",
    "koodo_library_directory": "/Users/username/Library/Application Support/koodo-reader/book/",
    "supported_formats": ["pdf", "epub", "mobi", "azw3"],
    "md5_mapping_file": "/Users/username/Documents/Books/tool/md5_mapping.json",
    "log_directory": "/Users/username/Documents/Books/tool/log/",
    "tool_directory": "/Users/username/Documents/Books/tool/"
}
```

然后使用：
```bash
./koodo-ln-tool --scan --config my_config.json
```

### 常见路径参考

如果你的 Koodo Reader 不在默认位置，可以参考以下常见路径：

#### macOS：
- **App Store 版**：`~/Library/Containers/com.troyeguo.koodo-reader/Data/Documents/book/`
- **应用程序版**：`~/Library/Application Support/koodo-reader/book/`
- **便携版**：`~/Documents/koodo-reader/book/`

#### Linux：
- **AppImage 版**：`~/.config/koodo-reader/book/`
- **包管理器安装**：`~/.local/share/koodo-reader/book/`

> 💡 **提示**：如果不确定路径，可以在 Koodo Reader 的设置中查看书库路径，或者导入一本测试书籍后查看文件被复制到哪个目录。

## 工作原理

### MD5 映射扫描（--scan）

1. 扫描用户图书目录（默认 `~/Book/`）
2. 计算所有支持格式文件的 MD5 值
3. 保存文件路径、MD5 值、大小和修改时间的映射关系
4. 支持增量更新，只处理新增或修改的文件

### 符号链接创建（--link）

1. 扫描 Koodo Reader 书库目录
2. 计算库中文件的 MD5 值
3. 在 MD5 映射中查找对应的原始文件
4. 将重复文件移动到回收站
5. 创建指向原始文件的符号链接

## 安全特性

- **回收站保护**：删除的文件会移动到系统回收站，可以恢复（需要桌面环境支持）
- **权限检查**：操作前检查文件权限
- **原子操作**：先创建符号链接，成功后才删除原文件
- **详细日志**：记录所有操作，方便追踪和调试
- **用户确认**：重要操作前会请求用户确认

## 目录结构

```
~/Book/
├── book1.epub              # 用户的原始图书文件
├── book2.pdf
├── 书库/                   # Koodo Reader 书库
│   ├── 112233.epub         # 重复文件（将被符号链接替换）
│   └── 445566.pdf
└── tool/                   # 工具相关文件
    ├── config.json         # 配置文件
    ├── md5_mapping.json    # MD5 映射文件
    └── log/                # 日志目录
        └── 2025-08-31.txt  # 按日期的日志文件
```

## 注意事项

1. **备份重要数据**：虽然工具使用回收站保护，但建议在使用前备份重要数据
2. **磁盘空间**：确保有足够的磁盘空间进行操作
3. **文件权限**：确保对相关目录有读写权限
4. **符号链接支持**：确保文件系统支持符号链接
5. **Koodo Reader 兼容性**：符号链接应该对 Koodo Reader 透明，但建议测试确认
6. **回收站功能**：Linux 用户需要桌面环境支持，服务器环境建议先备份

### 不同系统的特殊说明

#### macOS
- 默认文件系统 APFS 完全支持符号链接
- 推荐使用 Homebrew 安装 Python
- 可能需要在系统偏好设置中允许应用访问文件
- 回收站功能完全支持

#### Linux
- 大多数现代文件系统 (ext4, Btrfs, XFS) 都支持符号链接
- 确保 Python 3.8+ 已安装
- 可能需要安装 `python3-venv` 包
- 回收站功能需要桌面环境支持 (GNOME, KDE, XFCE 等)，服务器环境可能不支持

## 故障排除

### 常见问题

1. **权限不足**：使用 `sudo` 或修改文件/目录权限
2. **文件系统不支持符号链接**：某些网络文件系统可能不支持
3. **MD5 映射文件损坏**：删除映射文件重新扫描
4. **符号链接失效**：使用 `--link` 命令的验证功能

### 日志文件

日志文件位于 `~/Book/tool/log/` 目录，按日期命名。查看日志文件可以了解详细的操作过程和错误信息。

## 开发

### 项目结构

```
koodo-reader-ln-tool/
├── koodo_ln_tool.py     # 主入口文件
├── config.py            # 配置管理
├── logger.py            # 日志管理
├── md5_manager.py       # MD5 映射管理
├── link_manager.py      # 符号链接管理
├── utils.py             # 工具函数
├── build.py             # 打包脚本
├── build.sh             # 打包 Shell 脚本
├── requirements.txt     # 依赖列表
└── README.md           # 说明文档
```

### 构建二进制文件

如果你想自己构建可执行文件：

1. 安装运行时依赖：
```bash
pip install -r requirements.txt
```

2. 安装开发依赖：
```bash
pip install -r requirements-dev.txt
```

3. 运行打包脚本：
```bash
# 使用 Python 脚本
python build.py

# 或使用 Shell 脚本
./build.sh
```

4. 构建完成后，可执行文件位于 `release/` 目录中。

### 构建要求

- Python 3.8+
- PyInstaller 6.15.0+
- 所有项目依赖已安装

### 贡献

欢迎提交 Issue 和 Pull Request 来改进这个工具。

### 许可证

MIT License

### 支持

如果您遇到问题或有建议，请提交 Issue。

---

## English Documentation

### Overview

A tool to solve the duplicate file storage issue in Koodo Reader 2.1.1 by replacing duplicate files with symbolic links to save disk space.

### System Requirements

- **Operating System**: macOS, Linux
- **Python Version**: 3.8 or higher
- **File System**: Supports symbolic links (APFS, ext4, Btrfs, etc.)
- **Permissions**: Read/write access to library directories

### Compatibility

- ✅ **macOS**: Fully supported, recommended
- ✅ **Linux**: Fully supported (Ubuntu, CentOS, Arch, etc.)

### Background

Koodo Reader version 2.1.1 removed the reference mode for importing books. When users import books, Koodo Reader creates a copy of the book file and stores it in the user's library. This approach has the issue of creating multiple copies of the same book files in the user's library, leading to increased storage space usage.

### Features

- **MD5 Mapping Scan (--scan)**: Scan user's book directory, calculate MD5 values for all ebook files, and establish file mapping relationships
- **Symbolic Link Creation (--link)**: Find duplicate files in Koodo Reader library and replace them with symbolic links to save space
- **Incremental Updates**: Only calculate MD5 values for new or modified files
- **Safe Operations**: Deleted files are moved to system trash for recovery
- **Detailed Logging**: Record all operations and results

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd koodo-reader-ln-tool
```

2. Create virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Usage

#### 1. Scan and Build MD5 Mapping

Run the scan command after first use or adding new books:

```bash
python koodo_ln_tool.py --scan
```

#### 2. Create Symbolic Links

Create symbolic links in Koodo Reader library to replace duplicate files:

```bash
python koodo_ln_tool.py --link
```

#### 3. Preview Mode

Preview operations without actually executing them:

```bash
python koodo_ln_tool.py --scan --dry-run
python koodo_ln_tool.py --link --dry-run
```

#### 4. Verbose Output

Enable detailed logging output:

```bash
python koodo_ln_tool.py --scan --verbose
```

### Configuration

### Configuration

#### Default Configuration

The tool uses the following default configuration:

- **User Book Directory**: `~/Book/`
- **Koodo Reader Library Directory**: `~/Book/书库/book/`
- **Supported File Formats**: `pdf`, `epub`, `mobi`, `azw3`
- **MD5 Mapping File**: `~/Book/tool/md5_mapping.json`
- **Log Directory**: `~/Book/tool/log/`

#### Custom Configuration

If your book directory and Koodo Reader library are not in the default locations, you can customize them through the following methods:

##### Method 1: Edit Configuration File

1. After the first run, the tool will create a configuration file at `~/Book/tool/config.json`
2. Edit the file to modify paths:

```json
{
    "book_directory": "/path/to/your/books/",
    "koodo_library_directory": "/path/to/koodo/library/",
    "supported_formats": ["pdf", "epub", "mobi", "azw3"],
    "md5_mapping_file": "/path/to/your/books/tool/md5_mapping.json",
    "log_directory": "/path/to/your/books/tool/log/",
    "tool_directory": "/path/to/your/books/tool/"
}
```

##### Method 2: Use Command Line Arguments

```bash
# Use custom configuration file
./koodo-ln-tool --scan --config /path/to/custom/config.json
./koodo-ln-tool --link --config /path/to/custom/config.json
```

##### Method 3: Create Custom Configuration File

You can refer to the `config.example.json` file in the project, then create a new configuration file, e.g., `my_config.json`:

```json
{
    "book_directory": "/Users/username/Documents/Books/",
    "koodo_library_directory": "/Users/username/Library/Application Support/koodo-reader/book/",
    "supported_formats": ["pdf", "epub", "mobi", "azw3"],
    "md5_mapping_file": "/Users/username/Documents/Books/tool/md5_mapping.json",
    "log_directory": "/Users/username/Documents/Books/tool/log/",
    "tool_directory": "/Users/username/Documents/Books/tool/"
}
```

Then use:
```bash
./koodo-ln-tool --scan --config my_config.json
```

#### Common Path Reference

If your Koodo Reader is not in the default location, you can refer to these common paths:

##### macOS:
- **App Store version**: `~/Library/Containers/com.troyeguo.koodo-reader/Data/Documents/book/`
- **Application version**: `~/Library/Application Support/koodo-reader/book/`
- **Portable version**: `~/Documents/koodo-reader/book/`

##### Linux:
- **AppImage version**: `~/.config/koodo-reader/book/`
- **Package manager**: `~/.local/share/koodo-reader/book/`

> 💡 **Tip**: If you're unsure about the path, check the library path in Koodo Reader settings, or import a test book and see where the file gets copied.

### How It Works

#### MD5 Mapping Scan (--scan)

1. Scan user's book directory (default `~/Book/`)
2. Calculate MD5 values for all supported format files
3. Save mapping relationships of file paths, MD5 values, sizes, and modification times
4. Support incremental updates, only processing new or modified files

#### Symbolic Link Creation (--link)

1. Scan Koodo Reader library directory
2. Calculate MD5 values of files in the library
3. Find corresponding original files in MD5 mapping
4. Move duplicate files to trash
5. Create symbolic links pointing to original files

### Safety Features

- **Trash Protection**: Deleted files are moved to system trash and can be recovered (requires desktop environment support)
- **Permission Checks**: Check file permissions before operations
- **Atomic Operations**: Create symbolic links first, delete original files only after success
- **Detailed Logging**: Record all operations for tracking and debugging
- **User Confirmation**: Request user confirmation before important operations

### Directory Structure

```
~/Book/
├── book1.epub              # User's original book files
├── book2.pdf
├── 书库/                   # Koodo Reader library
│   ├── 112233.epub         # Duplicate files (will be replaced by symlinks)
│   └── 445566.pdf
└── tool/                   # Tool related files
    ├── config.json         # Configuration file
    ├── md5_mapping.json    # MD5 mapping file
    └── log/                # Log directory
        └── 2025-08-31.txt  # Date-based log files
```

### Precautions

1. **Backup Important Data**: Although the tool uses trash protection, backup important data before use
2. **Disk Space**: Ensure sufficient disk space for operations
3. **File Permissions**: Ensure read/write permissions for relevant directories
4. **Symbolic Link Support**: Ensure the file system supports symbolic links
5. **Koodo Reader Compatibility**: Symbolic links should be transparent to Koodo Reader, but testing is recommended
6. **Trash Functionality**: Linux users need desktop environment support, server environments should backup first

#### Platform-Specific Notes

#### macOS
- Default APFS file system fully supports symbolic links
- Recommend installing Python via Homebrew
- May need to grant file access permissions in System Preferences
- Trash functionality fully supported

#### Linux
- Most modern file systems (ext4, Btrfs, XFS) support symbolic links
- Ensure Python 3.8+ is installed
- May need to install `python3-venv` package
- Trash functionality requires desktop environment support (GNOME, KDE, XFCE, etc.), may not work in server environments

### Troubleshooting

#### Common Issues

1. **Insufficient Permissions**: Use `sudo` or modify file/directory permissions
2. **File System Doesn't Support Symbolic Links**: Some network file systems may not support them
3. **MD5 Mapping File Corrupted**: Delete mapping file and rescan
4. **Symbolic Links Broken**: Use validation function in `--link` command

#### Log Files

Log files are located in `~/Book/tool/log/` directory, named by date. Check log files for detailed operation processes and error information.

### Development

#### Project Structure

```
koodo-reader-ln-tool/
├── koodo_ln_tool.py     # Main entry file
├── config.py            # Configuration management
├── logger.py            # Log management
├── md5_manager.py       # MD5 mapping management
├── link_manager.py      # Symbolic link management
├── utils.py             # Utility functions
├── requirements.txt     # Dependencies list
└── README.md           # Documentation
```

### Contributing

Issues and Pull Requests are welcome to improve this tool.

### License

MIT License

### Support

If you encounter problems or have suggestions, please submit an Issue.
