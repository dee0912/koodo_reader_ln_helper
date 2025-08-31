#!/usr/bin/env python3
"""
Koodo Reader Link Tool 打包脚本
使用 PyInstaller 创建独立的可执行文件
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def main():
    """主函数"""
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    print("🚀 开始打包 Koodo Reader Link Tool...")
    
    # 清理之前的构建文件
    print("🧹 清理旧的构建文件...")
    for cleanup_dir in ['build', 'dist']:
        if os.path.exists(cleanup_dir):
            shutil.rmtree(cleanup_dir)
            print(f"   删除: {cleanup_dir}/")
    
    # PyInstaller 参数
    pyinstaller_args = [
        'pyinstaller',
        '--onefile',  # 打包成单个可执行文件
        '--name=koodo-ln-tool',  # 可执行文件名称
        '--console',  # 控制台应用
        '--clean',  # 清理临时文件
        '--noconfirm',  # 不询问覆盖
        '--add-data=LICENSE:.',  # 包含许可文件
        'koodo_ln_tool.py'  # 主脚本
    ]
    
    print("📦 开始 PyInstaller 打包...")
    try:
        result = subprocess.run(pyinstaller_args, check=True, capture_output=True, text=True)
        print("✅ 打包成功!")
    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败: {e}")
        print(f"错误输出: {e.stderr}")
        return False
    
    # 检查生成的文件
    executable_path = Path('dist/koodo-ln-tool')
    if not executable_path.exists():
        # 在 Windows 上会有 .exe 扩展名
        executable_path = Path('dist/koodo-ln-tool.exe')
    
    if executable_path.exists():
        file_size = executable_path.stat().st_size / 1024 / 1024  # MB
        print(f"📁 可执行文件位置: {executable_path}")
        print(f"📏 文件大小: {file_size:.2f} MB")
        
        # 创建发布目录
        release_dir = Path('release')
        release_dir.mkdir(exist_ok=True)
        
        # 复制可执行文件到发布目录
        release_executable = release_dir / executable_path.name
        shutil.copy2(executable_path, release_executable)
        
        # 复制文档文件
        for doc_file in ['README.md', 'LICENSE']:
            if Path(doc_file).exists():
                shutil.copy2(doc_file, release_dir / doc_file)
        
        print(f"📦 发布文件已复制到: {release_dir}/")
        print("\n🎉 打包完成!")
        print(f"\n使用方法:")
        print(f"  扫描: ./{executable_path.name} --scan")
        print(f"  链接: ./{executable_path.name} --link")
        
        return True
    else:
        print("❌ 未找到生成的可执行文件")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
