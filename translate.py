#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Jagannatha Hora 汉化脚本
"""

import os
import json

SOURCE_DIR = 'Source'
TOOLS_DIR = 'Tools'
JSON_FILE = 'translations.json'

if not os.path.exists(TOOLS_DIR):
    os.makedirs(TOOLS_DIR)

# === 读取 JSON ===
def load_translations():
    json_path = os.path.join(os.path.dirname(__file__), JSON_FILE)
    if not os.path.exists(json_path):
        print(f"警告: 找不到翻译文件 {JSON_FILE}")
        return {}
        
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)

# 初始化 TRANSLATIONS 变量
TRANSLATIONS = load_translations()

def translate_file(input_file, output_filename):
    """翻译资源文件并保存"""
    source_path = os.path.join(SOURCE_DIR, input_file)
    output_path = os.path.join(TOOLS_DIR, output_filename)
    
    if not os.path.exists(source_path):
        print(f"Error: {source_path} not found")
        return

    # 读取文件
    try:
        with open(source_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except UnicodeDecodeError:
         with open(source_path, 'r', encoding='utf-16') as f:
            content = f.read()

    # 记录替换次数
    count = 0
    # 应用翻译
    for eng, chn in TRANSLATIONS.items():
        if eng in content:
            content = content.replace(eng, chn)
            count += 1
        elif len(eng) > 12 and '\\' not in eng and eng.strip('"') in content:
             pass
            
    # 写入 UTF-8
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"已生成: {output_path} (替换条目: {count})")

if __name__ == '__main__':
    translate_file('menu_source.rc', 'translated_menu.rc')
    translate_file('dialog_source.rc', 'translated_dialog.rc')
    translate_file('stringtable_source_utf8.rc', 'translated_stringtable.rc')
    print("资源文件处理完毕！")
