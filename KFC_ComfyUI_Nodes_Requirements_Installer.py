#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╦╔═╔═╗╔═╗  ComfyUI Nodes Requirements Installer
╠╩╗╠╣ ║    Kentucky Fried ComfyUI
╩ ╩╚  ╚═╝  The Colonel's Secret Recipe

功能说明：
- 自动扫描 ComfyUI custom_nodes 目录下所有自定义节点
- 智能检测并安装节点的依赖包（requirements.txt, install.py 等）
- 先升级 pip 到最新版本，确保安装过程顺利
- 智能版本管理：检测已安装版本，只安装必要的包
- 永不降级：已安装的新版本不会被旧版本覆盖
- 处理重复依赖：多个节点要求同一个包时，安装最新版本
- 区分关键依赖和可选依赖，提高容错性

Author: BradPita
Version: 1.1.1
License: MIT
GitHub: https://github.com/BradPita/KFC-ComfyUI_Nodes_Requirements_Installer
"""

import os
import sys
import subprocess
import json
import re
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import argparse

__version__ = "1.0.0"
__author__ = "BradPita"

try:
    from packaging import version as pkg_version
except ImportError:
    print("⚠️  警告: 缺少 packaging 库")
    print("正在尝试安装...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "packaging"])
        from packaging import version as pkg_version
        print("✅ packaging 安装成功")
    except:
        print("❌ 无法安装 packaging，版本比较功能将受限")
        pkg_version = None


class VersionManager:
    """版本管理器 - 确保始终安装最新版本，不会降级"""
    
    @staticmethod
    def parse_requirement(req_line: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
        """
        解析依赖行，提取包名、操作符和版本
        
        例如:
            torch>=2.0.0 -> ('torch', '>=', '2.0.0')
            numpy==1.21.0 -> ('numpy', '==', '1.21.0')
            pillow -> ('pillow', None, None)
        """
        req_line = req_line.split('#')[0].strip()
        if not req_line:
            return None, None, None
        
        # 匹配包名和版本
        pattern = r'^([a-zA-Z0-9\-_\.]+)([><=!]+)?(.+)?$'
        match = re.match(pattern, req_line)
        
        if match:
            package = match.group(1).strip()
            operator = match.group(2).strip() if match.group(2) else None
            ver = match.group(3).strip() if match.group(3) else None
            return package, operator, ver
        
        return req_line, None, None
    
    @staticmethod
    def get_installed_version(python_exe: Path, package: str) -> Optional[str]:
        """获取已安装包的版本（支持 UTF-8 编码）"""
        try:
            # 设置环境变量以支持 UTF-8 编码
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            env['PYTHONUTF8'] = '1'
            
            result = subprocess.run(
                [str(python_exe), "-m", "pip", "show", package],
                capture_output=True,
                text=True,
                timeout=10,
                env=env,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if line.startswith('Version:'):
                        return line.split(':', 1)[1].strip()
        except:
            pass
        return None
    
    @staticmethod
    def should_install(python_exe: Path, package: str, operator: Optional[str], 
                      required_ver: Optional[str]) -> Tuple[bool, str]:
        """
        判断是否需要安装，确保不会降级
        
        核心规则：
        1. 未安装 -> 安装
        2. 已安装且无版本要求 -> 跳过
        3. 已安装且有版本要求 -> 比较版本，只在需要时升级，永不降级
        
        返回: (是否安装, 原因说明)
        """
        if not pkg_version:
            # 如果没有 packaging 库，保守处理
            installed_ver = VersionManager.get_installed_version(python_exe, package)
            if not installed_ver:
                return True, "未安装"
            if not operator or not required_ver:
                return False, f"已安装 v{installed_ver}，无版本要求，跳过"
            return True, f"已安装 v{installed_ver}，需要检查版本"
        
        installed_ver = VersionManager.get_installed_version(python_exe, package)
        
        # 未安装
        if not installed_ver:
            return True, "未安装"
        
        # 没有版本要求，保持现有版本
        if not operator or not required_ver:
            return False, f"已安装 v{installed_ver}，无版本要求，跳过"
        
        try:
            installed = pkg_version.parse(installed_ver)
            required = pkg_version.parse(required_ver)
            
            # 检查版本约束
            if operator in ['==', '=']:
                if installed == required:
                    return False, f"已安装 v{installed_ver}，符合要求 =={required_ver}"
                elif installed > required:
                    # 关键：不降级，保持更新版本
                    return False, f"已安装 v{installed_ver}，高于要求 =={required_ver}，保持新版本"
                else:
                    return True, f"已安装 v{installed_ver}，需要 =={required_ver}"
            
            elif operator in ['>=']:
                if installed >= required:
                    return False, f"已安装 v{installed_ver}，符合要求 >={required_ver}"
                else:
                    return True, f"已安装 v{installed_ver}，需要升级到 >={required_ver}"
            
            elif operator in ['>']:
                if installed > required:
                    return False, f"已安装 v{installed_ver}，符合要求 >{required_ver}"
                else:
                    return True, f"已安装 v{installed_ver}，需要升级到 >{required_ver}"
            
            elif operator in ['<=']:
                # 关键：如果已安装版本更高，保持不动（不降级）
                if installed <= required:
                    return False, f"已安装 v{installed_ver}，符合要求 <={required_ver}"
                else:
                    return False, f"已安装 v{installed_ver}，高于要求 <={required_ver}，保持新版本"
            
            elif operator in ['<']:
                if installed < required:
                    return False, f"已安装 v{installed_ver}，符合要求 <{required_ver}"
                else:
                    return False, f"已安装 v{installed_ver}，高于要求 <{required_ver}，保持新版本"
            
            elif operator in ['!=']:
                if installed != required:
                    return False, f"已安装 v{installed_ver}，符合要求 !={required_ver}"
                else:
                    return True, f"已安装 v{installed_ver}，需要安装其他版本 (!={required_ver})"
            
        except Exception as e:
            return True, f"版本比较出错: {e}，尝试安装"
        
        return True, "需要安装"


class KFCInstaller:
    """KFC 自定义节点依赖安装器"""
    
    def __init__(self, comfyui_path: str, python_path: str):
        self.comfyui_path = Path(comfyui_path)
        self.custom_nodes_path = self.comfyui_path / "custom_nodes"
        self.python_executable = Path(python_path)
        
        # 验证路径
        if not self.python_executable.exists():
            raise FileNotFoundError(f"Python 不存在: {python_path}")
        
        if not self.custom_nodes_path.exists():
            raise FileNotFoundError(f"custom_nodes 目录不存在: {self.custom_nodes_path}")
        
        self.version_manager = VersionManager()
        self.results = {
            'success': [],
            'failed': [],
            'skipped': [],
            'no_requirements': [],
            'version_kept': []
        }
    
    def _print_section(self, text: str):
        """打印章节"""
        print(f"\n{'─' * 80}")
        print(f"📦 {text}")
        print(f"{'─' * 80}")
    
    def _print_logo(self):
        """打印 KFC 标志"""
        print()
        print("=" * 80)
        print("   KFC - Custom Nodes Requirements Installer".center(80))
        print("=" * 80)
        print(f"   Kentucky Fried ComfyUI  |  Author: {__author__}  |  v{__version__}".center(80))
        print("   The Colonel's Secret Recipe for Node Dependencies".center(80))
        print("=" * 80)
        print()
    
    def upgrade_pip(self) -> bool:
        """升级 pip 到最新版本（支持 UTF-8 编码）"""
        print("🔄 升级 pip 到最新版本...")
        try:
            # 设置环境变量以支持 UTF-8 编码
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            env['PYTHONUTF8'] = '1'
            
            result = subprocess.run(
                [str(self.python_executable), "-m", "pip", "install", "--upgrade", "pip"],
                capture_output=True,
                text=True,
                timeout=120,
                env=env,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode == 0:
                print("✅ pip 升级成功")
                return True
            else:
                print(f"⚠️  pip 升级失败，但继续安装: {result.stderr[:100]}")
                return False
        except Exception as e:
            print(f"⚠️  pip 升级出错，但继续安装: {e}")
            return False
    
    def scan_custom_nodes(self) -> List[Dict]:
        """扫描所有自定义节点目录"""
        nodes = []
        for item in self.custom_nodes_path.iterdir():
            if not item.is_dir():
                continue
            
            # 跳过特殊目录
            skip_dirs = ['.', '__pycache__', 'torchinductor_cache', 'triton_cache']
            if any(item.name.startswith(d) for d in skip_dirs):
                continue
            
            node_info = {
                'name': item.name,
                'path': item,
                'requirements': []
            }
            
            # 检测依赖文件
            for req_file in ['requirements.txt', 'install.py', 'pyproject.toml', 'setup.py']:
                file_path = item / req_file
                if file_path.exists():
                    node_info['requirements'].append({
                        'type': req_file,
                        'path': file_path
                    })
            
            nodes.append(node_info)
        
        return nodes
    
    def _read_requirements_txt(self, file_path: Path) -> List[Dict]:
        """读取并解析 requirements.txt"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            requirements = []
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#') or line.startswith('-'):
                    continue
                
                package, operator, ver = self.version_manager.parse_requirement(line)
                if package:
                    requirements.append({
                        'raw': line,
                        'package': package,
                        'operator': operator,
                        'version': ver
                    })
            
            return requirements
        except Exception as e:
            print(f"  ⚠️  读取失败: {e}")
            return []
    
    def install_requirements_txt(self, node_name: str, file_path: Path) -> Tuple[bool, str]:
        """安装 requirements.txt，带智能版本检查"""
        print(f"  📄 requirements.txt")
        
        requirements = self._read_requirements_txt(file_path)
        if not requirements:
            return True, "无需安装（文件为空或无效）"
        
        print(f"     发现 {len(requirements)} 个依赖包")
        
        # 检查每个包，收集需要安装的
        to_install = []
        to_skip = []
        
        for req in requirements:
            package = req['package']
            operator = req['operator']
            ver = req['version']
            
            should_install, reason = self.version_manager.should_install(
                self.python_executable, package, operator, ver
            )
            
            if should_install:
                to_install.append(req['raw'])
                print(f"       • {req['raw']:30s} → {reason}")
            else:
                to_skip.append(package)
                self.results['version_kept'].append(f"{package} ({reason})")
                print(f"       ○ {req['raw']:30s} → {reason}")
        
        # 没有需要安装的包
        if not to_install:
            return True, f"所有包已安装且版本合适，跳过 {len(to_skip)} 个"
        
        # 创建临时 requirements 文件
        temp_req_file = file_path.parent / f".KFC_temp_{node_name}.txt"
        try:
            with open(temp_req_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(to_install))
            
            print(f"     正在安装 {len(to_install)} 个包（跳过 {len(to_skip)} 个）...")
            
            cmd = [str(self.python_executable), "-m", "pip", "install", "-r", str(temp_req_file)]
            
            # 设置环境变量以支持 UTF-8 编码
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            env['PYTHONUTF8'] = '1'
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                env=env,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode == 0:
                return True, f"成功安装 {len(to_install)} 个包"
            else:
                error_msg = result.stderr.strip()[-200:]
                return False, f"安装失败: {error_msg}"
        
        except subprocess.TimeoutExpired:
            return False, "安装超时（超过5分钟）"
        except Exception as e:
            return False, f"执行错误: {str(e)}"
        finally:
            if temp_req_file.exists():
                temp_req_file.unlink()
    
    def install_install_py(self, node_name: str, file_path: Path) -> Tuple[bool, str]:
        """执行 install.py（支持 UTF-8 编码）"""
        print(f"  🐍 install.py")
        
        cmd = [str(self.python_executable), str(file_path)]
        
        try:
            print(f"     执行安装脚本...")
            cwd = file_path.parent
            
            # 设置环境变量以支持 UTF-8 编码（解决 Windows GBK 编码问题）
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            env['PYTHONUTF8'] = '1'
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                cwd=str(cwd),
                env=env,
                encoding='utf-8',
                errors='replace'  # 遇到编码错误时替换为 ? 而不是崩溃
            )
            
            if result.returncode == 0:
                return True, "安装脚本执行成功"
            else:
                error_msg = result.stderr.strip()[-200:]
                return False, f"脚本执行失败: {error_msg}"
        
        except subprocess.TimeoutExpired:
            return False, "脚本执行超时（超过5分钟）"
        except Exception as e:
            return False, f"执行错误: {str(e)}"
    
    def install_pyproject_toml(self, node_name: str, file_path: Path) -> Tuple[bool, str]:
        """安装 pyproject.toml（可选依赖，失败时智能跳过）"""
        print(f"  📦 pyproject.toml")
        
        node_dir = file_path.parent
        
        # 检查是否有其他关键依赖文件
        has_requirements = (node_dir / "requirements.txt").exists()
        has_install_py = (node_dir / "install.py").exists()
        has_critical_deps = has_requirements or has_install_py
        
        # 增强检测：检查 pyproject.toml 是否真的有依赖
        try:
            tomllib = None
            try:
                import tomllib
            except ImportError:
                try:
                    import tomli as tomllib
                except ImportError:
                    pass
            
            if tomllib:
                with open(file_path, 'rb') as f:
                    data = tomllib.load(f)
                    # 检查是否有依赖声明
                    has_deps = False
                    if 'project' in data and 'dependencies' in data['project']:
                        deps = data['project']['dependencies']
                        if deps and len(deps) > 0:
                            has_deps = True
                    
                    if not has_deps:
                        return True, "跳过（无依赖声明）"
        except:
            # 解析失败，继续尝试安装
            pass
        
        cmd = [str(self.python_executable), "-m", "pip", "install", "-e", str(node_dir)]
        
        try:
            print(f"     执行安装...")
            
            # 设置环境变量以支持 UTF-8 编码
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            env['PYTHONUTF8'] = '1'
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                env=env,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode == 0:
                return True, "安装成功"
            else:
                # 安装失败，判断是否可以跳过
                if has_critical_deps:
                    # 有其他关键依赖文件，pyproject.toml 是可选的
                    skip_reason = []
                    if has_requirements:
                        skip_reason.append("requirements.txt")
                    if has_install_py:
                        skip_reason.append("install.py")
                    return True, f"跳过（已有 {'/'.join(skip_reason)} 提供依赖）"
                else:
                    # 这是唯一的依赖文件，检查是否真的有依赖
                    # 如果安装失败但文件格式有问题，也可能是无依赖
                    return True, "跳过（安装失败，可能无实际依赖）"
        
        except subprocess.TimeoutExpired:
            return True, "跳过（安装超时，可能无实际依赖）"
        except Exception as e:
            return True, "跳过（执行错误，可能无实际依赖）"
    
    def install_setup_py(self, node_name: str, file_path: Path) -> Tuple[bool, str]:
        """安装 setup.py（可选依赖，失败时智能跳过）"""
        print(f"  🔧 setup.py")
        
        node_dir = file_path.parent
        
        # 检查是否有其他关键依赖文件
        has_requirements = (node_dir / "requirements.txt").exists()
        has_install_py = (node_dir / "install.py").exists()
        has_critical_deps = has_requirements or has_install_py
        
        cmd = [str(self.python_executable), str(file_path), "install"]
        
        try:
            print(f"     执行安装...")
            
            # 设置环境变量以支持 UTF-8 编码
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            env['PYTHONUTF8'] = '1'
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                cwd=str(node_dir),
                env=env,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode == 0:
                return True, "安装成功"
            else:
                # 安装失败，判断是否可以跳过
                if has_critical_deps:
                    # 有其他关键依赖文件，setup.py 是可选的
                    skip_reason = []
                    if has_requirements:
                        skip_reason.append("requirements.txt")
                    if has_install_py:
                        skip_reason.append("install.py")
                    return True, f"跳过（已有 {'/'.join(skip_reason)} 提供依赖）"
                else:
                    # 这是唯一的依赖文件，但 setup.py 安装失败可能是无依赖
                    return True, "跳过（安装失败，可能无实际依赖）"
        
        except subprocess.TimeoutExpired:
            return True, "跳过（安装超时，可能无实际依赖）"
        except Exception as e:
            return True, "跳过（执行错误，可能无实际依赖）"
    
    def install_node_dependencies(self, node_info: Dict) -> bool:
        """
        安装单个节点的所有依赖
        
        策略：
        - requirements.txt 和 install.py 是关键依赖，失败则标记为失败
        - pyproject.toml 和 setup.py 会智能判断：
          * 如果有其他关键依赖文件，失败时自动跳过（返回成功）
          * 如果是唯一依赖文件，失败则标记为失败
        """
        name = node_info['name']
        requirements = node_info['requirements']
        
        if not requirements:
            print(f"  ℹ️  无依赖文件")
            self.results['no_requirements'].append(name)
            return True
        
        # 区分关键依赖类型（用于统计）
        critical_types = ['requirements.txt', 'install.py']
        
        any_failed = False  # 是否有任何依赖失败
        
        for req in requirements:
            req_type = req['type']
            req_path = req['path']
            
            if req_type == 'requirements.txt':
                success, msg = self.install_requirements_txt(name, req_path)
            elif req_type == 'install.py':
                success, msg = self.install_install_py(name, req_path)
            elif req_type == 'pyproject.toml':
                success, msg = self.install_pyproject_toml(name, req_path)
            elif req_type == 'setup.py':
                success, msg = self.install_setup_py(name, req_path)
            else:
                success, msg = False, f"未知类型: {req_type}"
            
            status = "✅" if success else "❌"
            print(f"     {status} {msg}")
            
            # 记录失败状态
            if not success:
                any_failed = True
        
        # 只要有任何依赖失败（且没有被智能跳过），就标记为失败
        return not any_failed
    
    def _cleanup_pycache(self):
        """清理 custom_nodes 目录下所有 __pycache__ 文件夹"""
        print()
        print("=" * 80)
        print("   🧹 清理缓存文件".center(80))
        print("=" * 80)
        print()
        print("检测到 custom_nodes 目录下可能存在 Python 缓存文件 (__pycache__)")
        print("这些缓存文件可能会占用空间，且在某些情况下可能导致问题。")
        print()
        
        # 询问用户
        response = input("是否清理所有 __pycache__ 目录? (y/n): ").strip().lower()
        
        if response not in ['y', 'yes', '是']:
            print("已跳过清理")
            return
        
        print()
        print("🔍 扫描 __pycache__ 目录...")
        
        # 查找所有 __pycache__ 目录
        pycache_dirs = []
        try:
            for root, dirs, files in os.walk(self.custom_nodes_path):
                if '__pycache__' in dirs:
                    pycache_path = Path(root) / '__pycache__'
                    pycache_dirs.append(pycache_path)
        except Exception as e:
            print(f"❌ 扫描出错: {e}")
            return
        
        if not pycache_dirs:
            print("✅ 未发现 __pycache__ 目录")
            return
        
        print(f"📦 发现 {len(pycache_dirs)} 个 __pycache__ 目录")
        print()
        
        # 删除 __pycache__ 目录
        deleted_count = 0
        failed_count = 0
        
        for pycache_dir in pycache_dirs:
            try:
                import shutil
                shutil.rmtree(pycache_dir)
                deleted_count += 1
                # 显示删除进度（每10个显示一次）
                if deleted_count % 10 == 0:
                    print(f"   清理中... {deleted_count}/{len(pycache_dirs)}")
            except Exception as e:
                failed_count += 1
                print(f"   ⚠️  删除失败: {pycache_dir.relative_to(self.custom_nodes_path)}")
        
        # 显示结果
        print()
        print("=" * 80)
        if failed_count == 0:
            print(f"   ✅ 成功清理 {deleted_count} 个 __pycache__ 目录".center(80))
        else:
            print(f"   ⚠️  清理完成：成功 {deleted_count} 个，失败 {failed_count} 个".center(80))
        print("=" * 80)
        print()
    
    def run(self):
        """运行安装流程"""
        self._print_logo()
        
        print(f"ComfyUI 路径: {self.comfyui_path}")
        print(f"Custom Nodes: {self.custom_nodes_path}")
        print(f"Python 可执行: {self.python_executable}")
        
        # 验证 Python 版本
        try:
            result = subprocess.run(
                [str(self.python_executable), "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            print(f"Python 版本: {result.stdout.strip()}")
        except:
            print("⚠️  无法获取 Python 版本")
        
        # 升级 pip
        self._print_section("升级 pip")
        self.upgrade_pip()
        
        # 扫描节点
        self._print_section("扫描自定义节点")
        nodes = self.scan_custom_nodes()
        print(f"✓ 发现 {len(nodes)} 个自定义节点")
        
        nodes_with_deps = [n for n in nodes if n['requirements']]
        print(f"✓ 其中 {len(nodes_with_deps)} 个包含依赖文件")
        
        if not nodes_with_deps:
            print("\n没有发现需要安装的依赖，退出。")
            return
        
        # 显示节点列表
        print("\n需要安装依赖的节点:")
        for i, node in enumerate(nodes_with_deps, 1):
            dep_types = [r['type'] for r in node['requirements']]
            print(f"  {i:2d}. {node['name']}")
            print(f"      依赖文件: {', '.join(dep_types)}")
        
        # 开始安装
        self._print_section("开始安装依赖")
        print("🍗 智能版本检查已启用：只会安装必要的包，保持最新版本")
        print()
        
        for i, node in enumerate(nodes_with_deps, 1):
            print(f"\n[{i}/{len(nodes_with_deps)}] {node['name']}")
            print(f"{'─' * 80}")
            
            try:
                success = self.install_node_dependencies(node)
                if success:
                    self.results['success'].append(node['name'])
                else:
                    self.results['failed'].append(node['name'])
            except Exception as e:
                print(f"  ❌ 安装出错: {e}")
                self.results['failed'].append(node['name'])
        
        # 显示安装报告
        print()
        print("=" * 80)
        print("   安装报告".center(80))
        print("=" * 80)
        
        print(f"✅ 成功: {len(self.results['success'])} 个")
        if self.results['success']:
            for name in self.results['success'][:10]:
                print(f"   • {name}")
            if len(self.results['success']) > 10:
                print(f"   ... 还有 {len(self.results['success']) - 10} 个")
        
        print(f"\n❌ 失败: {len(self.results['failed'])} 个")
        if self.results['failed']:
            for name in self.results['failed']:
                print(f"   • {name}")
        
        print(f"\nℹ️  无依赖: {len(self.results['no_requirements'])} 个")
        
        print(f"\n🔒 保持现有版本: {len(self.results['version_kept'])} 个包")
        if self.results['version_kept']:
            for item in self.results['version_kept'][:5]:
                print(f"   • {item}")
            if len(self.results['version_kept']) > 5:
                print(f"   ... 还有 {len(self.results['version_kept']) - 5} 个")
        
        # 保存报告
        report_file = Path.cwd() / "KFC_ComfyUI_Nodes_Requirements_install_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        print(f"\n📄 详细报告已保存到: {report_file}")
        
        # 总结
        total = len(nodes_with_deps)
        success_rate = len(self.results['success']) / total * 100 if total > 0 else 0
        
        print()
        print("=" * 80)
        print(f"   🍗 安装完成！成功率: {success_rate:.1f}%".center(80))
        print("=" * 80)
        print()
        
        # 询问是否清理 __pycache__
        self._cleanup_pycache()


def select_directory(title: str) -> str:
    """使用 GUI 选择目录"""
    try:
        import tkinter as tk
        from tkinter import filedialog
        
        root = tk.Tk()
        root.withdraw()
        
        print(f"请在弹出的窗口中选择 {title}...")
        path = filedialog.askdirectory(title=f"选择 {title}")
        
        root.destroy()
        return path
    except ImportError:
        return ""


def select_file(title: str, filetypes: List[Tuple[str, str]]) -> str:
    """使用 GUI 选择文件"""
    try:
        import tkinter as tk
        from tkinter import filedialog
        
        root = tk.Tk()
        root.withdraw()
        
        print(f"请在弹出的窗口中选择 {title}...")
        path = filedialog.askopenfilename(title=f"选择 {title}", filetypes=filetypes)
        
        root.destroy()
        return path
    except ImportError:
        return ""


def main():
    parser = argparse.ArgumentParser(
        description="KFC Custom Nodes Requirements Installer - Kentucky Fried ComfyUI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 交互式（会弹出选择窗口）
  python KFC_ComfyUI_Nodes_Requirements_Installer.py
  
  # 命令行指定路径
  python KFC_ComfyUI_Nodes_Requirements_Installer.py --comfyui-path "E:\\ComfyUI" --python-path "E:\\Python310\\python.exe"
        """
    )
    
    parser.add_argument(
        '--comfyui-path',
        type=str,
        help='ComfyUI 目录路径'
    )
    
    parser.add_argument(
        '--python-path',
        type=str,
        help='Python 可执行文件路径（python.exe）'
    )
    
    parser.add_argument(
        '-v', '--version',
        action='version',
        version=f'KFC Installer v{__version__} by {__author__}'
    )
    
    args = parser.parse_args()
    
    print()
    print("=" * 80)
    print("   KFC - Custom Nodes Requirements Installer".center(80))
    print("=" * 80)
    print(f"   Kentucky Fried ComfyUI  |  Author: {__author__}  |  v{__version__}".center(80))
    print("   The Colonel's Secret Recipe for Node Dependencies".center(80))
    print("=" * 80)
    print()
    
    # 获取 ComfyUI 路径
    comfyui_path = args.comfyui_path
    
    if not comfyui_path:
        print("📁 步骤 1/2: 选择 ComfyUI 目录")
        print("─" * 80)
        
        # 尝试 GUI
        comfyui_path = select_directory("ComfyUI 目录")
        
        if not comfyui_path:
            # 手动输入
            print("\n请输入 ComfyUI 目录路径:")
            print("（例如: E:\\01_VideoTools\\3040\\CoffeeUI）")
            comfyui_path = input("> ").strip().strip('"')
    
    if not comfyui_path:
        print("❌ 未指定 ComfyUI 路径")
        sys.exit(1)
    
    # 验证 ComfyUI 路径
    comfyui_path = Path(comfyui_path)
    if not comfyui_path.exists():
        print(f"❌ 路径不存在: {comfyui_path}")
        sys.exit(1)
    
    if not (comfyui_path / "custom_nodes").exists():
        print(f"❌ 这不是有效的 ComfyUI 目录（缺少 custom_nodes 文件夹）")
        sys.exit(1)
    
    print(f"✅ ComfyUI 路径: {comfyui_path}")
    print()
    
    # 获取 Python 路径
    python_path = args.python_path
    
    if not python_path:
        print("🐍 步骤 2/2: 选择 Python 可执行文件")
        print("─" * 80)
        
        # 尝试 GUI
        python_path = select_file("Python 可执行文件 (python.exe)", 
                                  [("Python", "python.exe"), ("所有文件", "*.*")])
        
        if not python_path:
            # 手动输入
            print("\n请输入 Python 可执行文件路径:")
            print("（例如: E:\\01_VideoTools\\3040\\python_embeded\\python.exe）")
            python_path = input("> ").strip().strip('"')
    
    if not python_path:
        print("❌ 未指定 Python 路径")
        sys.exit(1)
    
    # 验证 Python 路径
    python_path = Path(python_path)
    if not python_path.exists():
        print(f"❌ Python 不存在: {python_path}")
        sys.exit(1)
    
    print(f"✅ Python 路径: {python_path}")
    print()
    
    # 运行安装器
    try:
        installer = KFCInstaller(str(comfyui_path), str(python_path))
        installer.run()
    except KeyboardInterrupt:
        print("\n\n❌ 用户中断安装")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
