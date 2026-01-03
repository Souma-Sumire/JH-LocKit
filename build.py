"""
Jagannatha Hora 一键汉化构建脚本 (build.py)
功能：翻译 -> 转码 -> 编译 -> 注入 -> 发布
"""

import os
import subprocess
import shutil

# 配置路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLS_DIR = os.path.join(BASE_DIR, 'Tools')
SOURCE_BIN = os.path.join(BASE_DIR, '..', 'bin', 'jhora.exe')
TARGET_BIN = os.path.join(BASE_DIR, '..', 'bin', 'jhora_cn.exe')
RH_EXE = os.path.join(TOOLS_DIR, 'ResourceHacker.exe')
WORK_EXE = os.path.join(TOOLS_DIR, 'jhora_work.exe')

# 资源文件列表 (文件名不含后缀)
RESOURCE_FILES = ['translated_menu', 'translated_dialog', 'translated_stringtable']

# ANSI Color Codes
class Color:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'

def get_visible_width(text):
    """计算字符串在终端显示的实际宽度 (处理中文字符)"""
    import unicodedata
    width = 0
    for char in text:
        if unicodedata.east_asian_width(char) in ('W', 'F'):
            width += 2
        else:
            width += 1
    return width

def print_status(step_name, status="Pending", color=Color.END):
    # 手动填充空格以对齐中文字符串
    target_width = 45
    current_width = get_visible_width(step_name)
    padding = " " * (target_width - current_width)
    print(f"  {step_name}{padding} [{color}{status}{Color.END}]")

def run_translate():
    print(f"  {Color.BOLD}正在执行翻译...{Color.END}", end="\r")
    try:
        subprocess.run(['python', 'translate.py'], check=True, cwd=BASE_DIR, capture_output=True, text=True)
        print_status("1. 提取与翻译文本资源", "完成", Color.GREEN)
    except Exception as e:
        print_status("1. 提取与翻译文本资源", "失败", Color.RED)
        print(f"     错误详情: {e}")
        exit(1)

def convert_encoding():
    try:
        for name in RESOURCE_FILES:
            input_path = os.path.join(TOOLS_DIR, f"{name}.rc")
            output_path = os.path.join(TOOLS_DIR, f"{name}_utf16.rc")
            with open(input_path, 'r', encoding='utf-8') as f:
                content = f.read()
            with open(output_path, 'w', encoding='utf-16-le') as f:
                f.write(content)
        print_status("2. 转换资源编码 (UTF-8 -> UTF-16)", "完成", Color.GREEN)
    except Exception as e:
        print_status("2. 转换资源编码", "失败", Color.RED)
        exit(1)

def compile_resources():
    try:
        for name in RESOURCE_FILES:
            rc_file = os.path.join(TOOLS_DIR, f"{name}_utf16.rc")
            res_file = os.path.join(TOOLS_DIR, f"{name}.res")
            subprocess.run([RH_EXE, '-open', rc_file, '-save', res_file, '-action', 'compile'], 
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
        print_status("3. 编译资源文件 (.rc -> .res)", "完成", Color.GREEN)
    except Exception as e:
        print_status("3. 编译资源文件", "失败", Color.RED)
        exit(1)

def inject_and_publish():
    try:
        # 准备底板
        shutil.copy2(SOURCE_BIN, WORK_EXE)
        
        # 注入
        for name in RESOURCE_FILES:
            res_file = os.path.join(TOOLS_DIR, f"{name}.res")
            subprocess.run([RH_EXE, '-open', WORK_EXE, '-save', WORK_EXE, '-action', 'addoverwrite', '-resource', res_file], 
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # 发布
        shutil.copy2(WORK_EXE, TARGET_BIN)
        print_status("4. 注入汉化资源并生成程序", "完成", Color.GREEN)
    except Exception as e:
        print_status("4. 注入汉化资源", "失败", Color.RED)
        print(f"     错误详情: {e}")
        exit(1)

def main():
    os.system('') # 初始化 ANSI
    
    print(f"\n{Color.BLUE}{Color.BOLD}>>> Jagannatha Hora 汉化构建程序{Color.END}")
    print("-" * 50)
    
    run_translate()
    convert_encoding()
    compile_resources()
    inject_and_publish()
    
    print("-" * 50)
    print(f"{Color.GREEN}{Color.BOLD}成功完成！{Color.END} 生成位置: {TARGET_BIN}\n")

if __name__ == '__main__':
    main()

