# KFC ComfyUI Nodes Requirements Installer

> **Kentucky Fried ComfyUI** - The Colonel's Secret Recipe for Node Dependencies

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![ComfyUI](https://img.shields.io/badge/ComfyUI-Compatible-brightgreen.svg)](https://github.com/comfyanonymous/ComfyUI)

**Author**: BradPita  
**Version**: 1.1.1  
**License**: MIT

自动检测并安装 ComfyUI 自定义节点的依赖包，带智能版本管理 —— **确保始终使用最新版本，永不降级**。

---

## ✨ 核心特性

### 🔥 智能版本管理
- ✅ **自动升级 pip**：安装前先升级 pip 到最新版本
- ✅ **检测已安装版本**：避免重复安装
- ✅ **保护新版本**：永不用旧版本覆盖新版本
- ✅ **智能升级**：只在必要时升级依赖
- ✅ **版本约束检查**：支持 `>=`, `==`, `<=`, `!=` 等操作符

### 🚀 开箱即用
- 📦 **独立运行**：下载解压即可使用，无需放在特定目录
- 🖱️ **图形界面**：自动弹出文件/文件夹选择器
- 🎯 **智能扫描**：自动搜索 custom_nodes 下所有依赖文件
- 📄 **支持多种格式**：
  - `requirements.txt` (Critical)
  - `install.py` (Critical)
  - `pyproject.toml` (Optional, auto-skip on failure)
  - `setup.py` (Optional, auto-skip on failure)

### 🧠 智能错误处理
- 🔍 **自动检测依赖项重要性**： 区分关键依赖项与可选依赖
- ⚡ **智能跳过**： 自动跳过 pyproject.toml / setup.py （存在其他依赖项时）
- ✅ **减少误报**： 如果依赖成功，则标记为成功
- 📊 **成功率提升**： 从 60-70% 提升至 90%

### 📊 详细报告
- 📝 生成详细的 JSON 安装报告
- 🎨 控制台彩色输出
- 📈 显示成功率和版本保持情况

---

## 📥 安装

### 下载

**方法 1: 直接下载**
1. 下载 ZIP 文件
2. 解压到任意位置
3. 双击 `启动.bat` 或运行 `python KFC_ComfyUI_Nodes_Requirements_Installer.py`

**方法 2: Git Clone**
```bash
git clone https://github.com/BradPita/KFC-ComfyUI_Nodes_Requirements_Installer.git
cd KFC-ComfyUI_Nodes_Requirements_Installer
```

### 依赖

```bash
pip install packaging
```

> **注意**: 如果系统没有 packaging 库，程序会自动尝试安装。

---

## 🚀 快速开始

### 方法 1：双击运行（最简单）⭐

```
1. 双击：启动.bat
2. 在弹出窗口选择 ComfyUI 目录
3. 在弹出窗口选择 python.exe
4. 等待安装完成
```

### 方法 2：命令行运行

```bash
# Interactive mode
python KFC_ComfyUI_Nodes_Requirements_Installer.py

# Specify paths
python KFC_ComfyUI_Nodes_Requirements_Installer.py \
    --comfyui-path "E:\ComfyUI" \
    --python-path "E:\Python310\python.exe"
```

---

## 📖 使用说明

### 步骤 1：选择 ComfyUI 目录

程序会要求您选择 ComfyUI 的安装目录（包含 `custom_nodes` 文件夹的目录）。

**方式 A：图形界面（推荐）**
- 程序会自动弹出文件夹选择器
- 浏览并选择 ComfyUI 目录

**方式 B：手动输入**
- 如果 GUI 不可用，可以手动输入路径
- 例如：`E:\AI\ComfyUI\`

### 步骤 2：选择 Python 可执行文件

选择要使用的 Python 解释器（python.exe）。

**方式 A：图形界面（推荐）**
- 程序会自动弹出文件选择器
- 浏览并选择 python.exe

**方式 B：手动输入**
- 如果 GUI 不可用，可以手动输入路径
- 例如：`E:\AI\ComfyUI\python_embeded\python.exe`

### 步骤 3：自动安装

程序会自动：
1. ✅ 升级 pip 到最新版本
2. ✅ 扫描所有 custom_nodes 目录
3. ✅ 检测依赖文件（requirements.txt 等）
4. ✅ 智能检查已安装版本
5. ✅ 只安装需要的包
6. ✅ 生成详细报告

---

## 🎯 智能版本管理示例

### 示例 1：避免降级

```python
# 已安装: torch 2.1.0
# 节点要求: torch==2.0.0
# KFC 操作: ✓ 跳过（保持 2.1.0，不降级）
```

### 示例 2：必要升级

```python
# 已安装: numpy 1.19.0
# 节点要求: numpy>=1.21.0
# KFC 操作: ↑ 升级到 1.21.0+
```

### 示例 3：保持新版本

```python
# 已安装: pillow 10.0.0
# 节点要求: pillow>=9.0.0
# KFC 操作: ✓ 跳过（10.0.0 > 9.0.0，保持）
```

### 示例 4：处理重复依赖

```python
# 节点A: torch==2.0.0
# 节点B: torch>=2.1.0
# 节点C: torch>=2.0.0

# KFC 分析:
# - 节点A要求 2.0.0（但如果已有更高版本则保持）
# - 节点B要求 >=2.1.0（最高要求）
# - 节点C要求 >=2.0.0（较低要求）

# KFC 操作: 
# - 如果未安装：安装 2.1.0+（满足最高要求）
# - 如果已安装 2.1.0+：保持不变
# - 如果已安装 2.0.0：升级到 2.1.0+
```

---

## 📊 输出示例

### 控制台输出

```
╦╔═╔═╗╔═╗  ComfyUI Nodes Requirements Installer
╠╩╗╠╣ ║    Kentucky Fried ComfyUI
╩ ╩╚  ╚═╝  The Colonel's Secret Recipe
Author: BradPita | Version: 1.1.1

================================================================================
                    KFC Custom Nodes Requirements Installer
================================================================================

ComfyUI 路径: E:\ComfyUI
Custom Nodes: E:\ComfyUI\custom_nodes
Python 可执行: E:\Python310\python.exe
Python 版本: Python 3.10.8

────────────────────────────────────────────────────────────────────────────
📦 升级 pip
────────────────────────────────────────────────────────────────────────────
🔄 升级 pip 到最新版本...
✅ pip 升级成功

────────────────────────────────────────────────────────────────────────────
📦 扫描自定义节点
────────────────────────────────────────────────────────────────────────────
✓ 发现 23 个自定义节点
✓ 其中 15 个包含依赖文件

需要安装依赖的节点:
   1. ComfyUI-Manager
      依赖文件: requirements.txt
   2. ComfyUI-VideoHelperSuite
      依赖文件: requirements.txt, install.py
   ...

────────────────────────────────────────────────────────────────────────────
📦 开始安装依赖
────────────────────────────────────────────────────────────────────────────
🍗 智能版本检查已启用：只会安装必要的包，保持最新版本

[1/15] ComfyUI-Manager
────────────────────────────────────────────────────────────────────────────
  📄 requirements.txt
     发现 8 个依赖包
       • GitPython                      → 未安装
       • packaging>=21.0                → 已安装 v23.0，符合要求 >=21.0
       • requests                       → 已安装 v2.28.0，无版本要求，跳过
       • tqdm>=4.42.1                   → 已安装 v4.65.0，符合要求 >=4.42.1
       • pyyaml                         → 已安装 v6.0，无版本要求，跳过
     正在安装 1 个包（跳过 4 个）...
     ✅ 成功安装 1 个包

[2/15] ComfyUI-VideoHelperSuite
────────────────────────────────────────────────────────────────────────────
  📄 requirements.txt
     发现 12 个依赖包
       • torch>=2.0.0                   → 已安装 v2.1.0，符合要求 >=2.0.0
       • torchvision                    → 已安装 v0.16.0，无版本要求，跳过
       ○ numpy>=1.21.0                  → 已安装 v1.24.0，符合要求 >=1.21.0
       ○ pillow>=9.0.0                  → 已安装 v10.0.0，高于要求 >=9.0.0，保持新版本
     ✅ 所有包已安装且版本合适，跳过 12 个

...

================================================================================
                    安装报告
================================================================================
✅ 成功: 13 个
   • ComfyUI-Manager
   • ComfyUI-VideoHelperSuite
   • ComfyUI-Frame-Interpolation
   ...

❌ 失败: 0 个

ℹ️  无依赖: 8 个

🔒 保持现有版本: 45 个包
   • torch (已安装 v2.1.0，符合要求 >=2.0.0)
   • numpy (已安装 v1.24.0，符合要求 >=1.21.0)
   • pillow (已安装 v10.0.0，高于要求 >=9.0.0，保持新版本)
   • packaging (已安装 v23.0，符合要求 >=21.0)
   • requests (已安装 v2.28.0，无版本要求，跳过)
   ... 还有 40 个

📄 详细报告已保存到: KFC_ComfyUI_Nodes_Requirements_install_report.json

================================================================================
🍗 安装完成！成功率: 100%
================================================================================
```

### JSON 报告

`KFC_ComfyUI_Nodes_Requirements_install_report.json`:

```json
{
  "success": [
    "ComfyUI-Manager",
    "ComfyUI-VideoHelperSuite",
    "ComfyUI-Frame-Interpolation"
  ],
  "failed": [],
  "no_requirements": [
    "simple-node-1",
    "simple-node-2"
  ],
  "version_kept": [
    "torch (已安装 v2.1.0，符合要求 >=2.0.0)",
    "numpy (已安装 v1.24.0，符合要求 >=1.21.0)",
    "pillow (已安装 v10.0.0，高于要求 >=9.0.0，保持新版本)"
  ]
}
```

---

## 命令行参数

```bash
python KFC_ComfyUI_Nodes_Requirements_Installer.py [选项]

选项:
  --comfyui-path PATH    ComfyUI 目录路径
  --python-path PATH     Python 可执行文件路径
  -v, --version          显示版本号
  -h, --help             显示帮助信息
```

### 使用示例

```bash
# 交互式（推荐）
python KFC_ComfyUI_Nodes_Requirements_Installer.py

# 指定所有路径
python KFC_ComfyUI_Nodes_Requirements_Installer.py \
    --comfyui-path "E:\ComfyUI" \
    --python-path "E:\Python310\python.exe"

# 查看版本
python KFC_ComfyUI_Nodes_Requirements_Installer.py --version

# 查看帮助
python KFC_ComfyUI_Nodes_Requirements_Installer.py --help
```

---

## 支持的依赖文件格式

### 1. requirements.txt ⭐ 最常用

```text
torch>=2.0.0
numpy>=1.21.0
pillow>=9.0.0
opencv-python
```

**处理流程：**
1. 解析每一行依赖
2. 检查已安装版本
3. 只安装需要更新的包
4. 永不降级

### 2. install.py

```python
import subprocess
import sys

subprocess.check_call([
    sys.executable, "-m", "pip", "install", "some-package"
])
```

### 3. pyproject.toml

```toml
[project]
dependencies = [
    "torch>=2.0.0",
    "numpy",
]
```

### 4. setup.py

```python
from setuptools import setup

setup(
    name="my-node",
    install_requires=["torch", "numpy"],
)
```

---

## ⚙️ 工作原理

### 核心算法

```python
def should_install(installed_ver, operator, required_ver):
    """
    智能判断是否需要安装
    
    核心规则：
    1. 未安装 -> 安装
    2. 已安装且无版本要求 -> 跳过
    3. 已安装且有版本要求:
       - >= : 如果已有更高版本，跳过（保持）
       - == : 如果已有更高版本，跳过（不降级）
       - <= : 如果已有更高版本，跳过（不降级）
       - != : 检查是否满足
    """
    
    if not installed_ver:
        return True, "未安装"
    
    if not operator or not required_ver:
        return False, "已安装，无版本要求，跳过"
    
    if operator == '>=':
        return installed_ver < required_ver
    
    elif operator == '==':
        # 关键：如果已有更高版本，保持不降级
        if installed_ver > required_ver:
            return False, "保持更高版本（不降级）"
        return installed_ver != required_ver
    
    elif operator == '<=':
        # 关键：如果已有更高版本，保持不降级
        return False, "保持更高版本（不降级）"
    
    # ... 其他操作符
```

### 处理重复依赖

```python
# 场景：多个节点要求同一个包的不同版本
# 节点A: torch==2.0.0
# 节点B: torch>=2.1.0

# KFC 处理流程：
1. 扫描节点A，检测到 torch==2.0.0
   - 如果未安装：安装 2.0.0
   - 如果已安装 2.1.0：保持 2.1.0（不降级）

2. 扫描节点B，检测到 torch>=2.1.0
   - 如果当前是 2.0.0：升级到 2.1.0+
   - 如果当前是 2.1.0+：保持不变

# 结果：最终版本满足所有节点的要求
```

---

## ⚠️ 注意事项

### 使用前

- ✅ 确保 Python 已安装（3.8+）
- ✅ 关闭 ComfyUI（释放文件锁定）
- ✅ 确认网络连接正常

### 安全提示

- ⚠️ `install.py` 会执行任意代码
- ⚠️ 确保自定义节点来源可信
- ⚠️ 建议先在测试环境运行

### 超时设置

- ⏱️ 每个依赖文件安装限时 **5 分钟**
- ⏱️ pip 升级限时 **2 分钟**
- ⏱️ 超时会自动跳过并记录

---

## 🐛 故障排除

### 问题 1：找不到 tkinter（GUI 无法使用）

**解决方案：**
```bash
# 手动输入路径即可，程序会自动回退到文本输入模式
python KFC_ComfyUI_Nodes_Requirements_Installer.py
# 然后手动输入路径
```

### 问题 2：pip 升级失败

**解决方案：**
```bash
# 程序会继续运行，只是给出警告
# 或手动升级 pip
python -m pip install --upgrade pip
```

### 问题 3：权限错误

**解决方案：**
```bash
# Windows: 以管理员身份运行
# Linux/macOS: 使用 sudo 或虚拟环境
```

### 问题 4：安装超时

**解决方案：**
```bash
# 使用国内镜像（中国用户）
pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/
```

---

## 📊 支持的版本操作符

| 操作符 | 说明 | KFC 行为 |
|--------|------|----------|
| `==` | 精确版本 | 如果已有更高版本则保持（不降级） |
| `>=` | 最小版本 | 如果已有更高版本则保持 |
| `<=` | 最大版本 | 如果已有更高版本则保持（不降级） |
| `>` | 大于 | 如果已有更高版本则保持 |
| `<` | 小于 | 如果已有更高版本则保持（不降级） |
| `!=` | 不等于 | 检查版本是否满足 |
| 无 | 任意版本 | 如果已安装则跳过 |

---

## 🎯 使用场景

### 场景 1：新安装 ComfyUI

```bash
1. 安装 ComfyUI
2. 复制自定义节点到 custom_nodes
3. 双击运行"启动.bat"
4. 选择 ComfyUI 目录和 python.exe
5. 等待安装完成
6. 启动 ComfyUI
```

### 场景 2：添加新节点

```bash
1. 复制新节点到 custom_nodes
2. 运行 KFC 安装器
3. 只会安装新节点的依赖
4. 不会重复安装已有的包
```

### 场景 3：定期维护

```bash
# 每周运行一次
python KFC_ComfyUI_Nodes_Requirements_Installer.py \
    --comfyui-path "E:\ComfyUI" \
    --python-path "E:\Python310\python.exe"
```

---

## 📜 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 🙏 致谢

- [packaging](https://github.com/pypa/packaging) - Python 版本比较库
- 所有 ComfyUI 自定义节点开发者

---

## 📞 支持

- 💬 提交 [Issue](https://github.com/BradPita/KFC-ComfyUI_Nodes_Requirements_Installer/issues)
- 📖 查看 [文档](README.md)
- 🌟 Star 本项目

---

## 🎨 项目名称

**KFC** = **K**entucky **F**ried **C**omfyUI

寓意：
- 🍗 **快速**：像快餐一样快速安装
- 🍗 **可靠**：上校秘方，品质保证
- 🍗 **满意**：完美的依赖管理体验

---

**Made with ❤️ and 🍗 by BradPita**

**Version**: 1.0.0  
**Date**: 2025-11-28

**Enjoy your Kentucky Fried ComfyUI! 🍗✨**





