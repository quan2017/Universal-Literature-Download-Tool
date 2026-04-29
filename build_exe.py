"""
PyInstaller打包脚本
用于将文献下载工具打包成独立的exe文件
"""
import PyInstaller.__main__
import os
import sys

# 项目根目录
project_root = os.path.dirname(os.path.abspath(__file__))

# PyInstaller参数
# 获取Journal IF文件的绝对路径
journal_if_path = os.path.join(project_root, "Journal IF_Rank_Fixed.xlsx")

args = [
    'main.py',  # 主程序入口
    '--name=UniversalLiteratureDownloader',  # 生成的exe名称
    '--onefile',  # 打包成单个exe文件
    '--windowed',  # 无控制台窗口（GUI模式）
    '--icon=NONE',  # 图标文件（可选）
    
    # 添加数据文件（注意：Windows使用分号分隔源和目标）
    f'--add-data={journal_if_path};.',  # 期刊IF数据文件
    
    # 隐藏导入（确保所有依赖都被包含）
    '--hidden-import=requests',
    '--hidden-import=pandas',
    '--hidden-import=numpy',
    '--hidden-import=pytz',
    '--hidden-import=dateutil',
    '--hidden-import=openpyxl',
    '--hidden-import=beautifulsoup4',
    '--hidden-import=lxml',
    '--hidden-import=colorama',
    '--hidden-import=tqdm',
    '--hidden-import=urllib3',
    '--hidden-import=bs4',
    '--hidden-import=six',
    '--hidden-import=setuptools',
    '--hidden-import=pkg_resources',
    '--hidden-import=packaging',
    
    # 排除不必要的模块（减小文件大小）
    '--exclude-module=tkinter',
    '--exclude-module=PIL',
    
    # 清理和输出
    '--clean',
    f'--distpath={os.path.join(project_root, "dist")}',
    f'--workpath={os.path.join(project_root, "build")}',
    f'--specpath={os.path.join(project_root, "build")}',
]

if __name__ == '__main__':
    print("="*70)
    print("开始打包文献下载工具...")
    print("="*70)
    print(f"项目根目录: {project_root}")
    print(f"打包参数: {' '.join(args)}")
    print("="*70)
    
    PyInstaller.__main__.run(args)
    
    print("\n" + "="*70)
    print("打包完成！")
    print(f"可执行文件位置: {os.path.join(project_root, 'dist', 'UniversalLiteratureDownloader.exe')}")
    print("="*70)
