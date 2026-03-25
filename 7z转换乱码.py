#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
压缩包乱码转换工具
使用7z解压并指定文件名编码，避免乱码。
依赖：7z（Windows下通常为7z.exe，Linux下为p7zip）
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

# 常见语言与代码页映射
LANG_CODEPAGE = {
    '简体中文': '936',
    '繁体中文': '950',
    '日文': '932',
    '韩文': '949',
    '俄文': '1251',
    '西欧语言': '1252',
    'UTF-8': '65001',
    # 可自行扩展
}

def find_7z():
    """检查系统PATH中是否存在7z可执行文件"""
    for name in ['7z', '7za', '7zr']:
        try:
            subprocess.run([name], capture_output=True, check=False)
            return name
        except FileNotFoundError:
            continue
    # 如果找不到，让用户手动指定7z路径
    sevenz_path = input("未找到7z可执行文件，请输入7z.exe的完整路径: ").strip()
    if Path(sevenz_path).exists():
        return sevenz_path
    else:
        print("错误: 指定的7z路径不存在")
        sys.exit(1)

def get_codepage(input_str):
    """将用户输入转换为代码页字符串。如果输入是数字则直接返回，否则尝试按语言名称查找。"""
    if input_str.isdigit():
        return input_str
    # 尝试匹配语言名称（忽略大小写和空格）
    input_lower = input_str.lower().replace(' ', '')
    for lang, cp in LANG_CODEPAGE.items():
        if lang.lower().replace(' ', '') == input_lower:
            return cp
    # 如果没找到，返回原字符串，让7z自行处理（可能报错）
    return input_str

def main():
    parser = argparse.ArgumentParser(description='使用7z解压并指定文件名编码')
    parser.add_argument('zipfile', nargs='?', help='压缩包路径')
    parser.add_argument('codepage', nargs='?', help='目标代码页，例如936 (GBK), 932 (日文), 65001 (UTF-8)；也可以输入语言名称如"日文"')
    args = parser.parse_args()

    # 如果没有提供参数，交互式输入
    if not args.zipfile:
        args.zipfile = input("请输入压缩包路径: ").strip()
    if not args.codepage:
        print("常见语言对应的代码页：")
        for lang, cp in LANG_CODEPAGE.items():
            print(f"  {lang}: {cp}")
        args.codepage = input("请输入目标代码页或语言名称 (例如 936 或 日文): ").strip()

    zip_path = Path(args.zipfile).resolve()
    if not zip_path.exists():
        print(f"错误: 文件不存在 - {zip_path}")
        sys.exit(1)

    # 确定输出目录：原文件所在目录下，与压缩包同名（无扩展名）的文件夹
    output_dir = zip_path.parent / zip_path.stem
    # 如果输出目录已存在，询问是否覆盖或跳过
    if output_dir.exists():
        choice = input(f"目录 {output_dir} 已存在，是否覆盖？(y/n): ").strip().lower()
        if choice != 'y':
            print("操作取消。")
            sys.exit(0)

    # 查找7z可执行文件
    sevenz = find_7z()

    # 将用户输入转换为代码页
    codepage = get_codepage(args.codepage)
    print(f"使用的代码页: {codepage}")

    # 构建命令
    # 注意：-o参数后直接跟目录，不能有空格
    cmd = [sevenz, 'x', f'-mcp={codepage}', str(zip_path), f'-o{output_dir}']
    print("执行命令:", ' '.join(cmd))

    try:
        # 运行7z，捕获输出以便调试
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        print(result.stdout)
        if result.stderr:
            print("错误输出:", result.stderr, file=sys.stderr)
        if result.returncode != 0:
            print(f"7z执行失败，返回码: {result.returncode}")
            sys.exit(result.returncode)
        else:
            print(f"解压完成，文件已输出到: {output_dir}")
    except Exception as e:
        print(f"运行命令时发生异常: {e}")
        sys.exit(1)
    finally:
        # 完成后提示用户按enter键退出
        input("操作已完成，按Enter键退出...")

if __name__ == '__main__':
    main()