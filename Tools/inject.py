import subprocess
import os
import shutil

rh_path = 'ResourceHacker.exe'
work_exe = 'jhora_work.exe'
source_exe = '../bin/jhora.exe' # 从上一级目录获取底板

# 1. 准备底板
if os.path.exists(source_exe):
    # 注意：这里我们强制从原始位置复制，避免多次注入导致文件膨胀或损坏
    # 但是，我们希望是一个全新的 jhora.exe
    # 如果 tools 已经在 kit 下，那就是 ../../bin/jhora.exe
    # 让我们假设 tools 是当前工作目录
    
    # Check proper path
    real_src = r"..\..\bin\jhora.exe"
    if not os.path.exists(real_src):
        # Maybe we are in Kit root? No, we will run in Tools
        real_src = r"C:\Program Files (x86)\Jagannatha Hora\bin\jhora.exe"
        
    print(f"Copying {real_src} to {work_exe}...")
    shutil.copy2(real_src, work_exe)
else:
    print("Warning: Source exe not found locally, assuming jhora_work.exe is ready.")

resources = ['translated_menu.res', 'translated_dialog.res', 'translated_stringtable.res']

for res in resources:
    if not os.path.exists(res):
        print(f"Error: {res} missing!")
        continue
        
    log_file = f"inject_{res}.log"
    cmd = [rh_path, '-open', work_exe, '-save', work_exe, '-action', 'addoverwrite', '-resource', res, '-log', log_file]
    
    print(f"Injecting {res}...")
    try:
        subprocess.run(cmd, capture_output=True, timeout=30)
    except Exception as e:
        print(f"Error injecting {res}: {e}")

    # Check log
    if os.path.exists(log_file):
        with open(log_file, 'r', errors='ignore') as f:
            content = f.read()
            if "Success" in content:
                print("  -> Success")
            else:
                print(f"  -> Log: {content}")

# Publish
final_dest = r"..\..\bin\jhora_cn.exe"
print(f"Publishing to {final_dest}...")
try:
    shutil.copy2(work_exe, final_dest)
    print("Done!")
except Exception as e:
    print(f"Publish failed: {e}")
