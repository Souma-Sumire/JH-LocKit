import subprocess
import os
import time

rh_path = 'ResourceHacker.exe'
files = ['translated_menu', 'translated_dialog', 'translated_stringtable']

for name in files:
    rc_file = f"{name}_utf16.rc"
    res_file = f"{name}.res"
    log_file = f"{name}.log"
    
    if os.path.exists(res_file):
        os.remove(res_file)
        
    cmd = [rh_path, '-open', rc_file, '-save', res_file, '-action', 'compile', '-log', log_file]
    print(f"Compiling {rc_file}...")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        print(f"Return code: {result.returncode}")
    except subprocess.TimeoutExpired:
        print("Timeout!")
    except Exception as e:
        print(f"Error: {e}")

    if os.path.exists(log_file):
        try:
            with open(log_file, 'r', errors='ignore') as f:
                print(f"Log content:\n{f.read()}")
        except:
             with open(log_file, 'r', encoding='utf-16', errors='ignore') as f:
                print(f"Log content (utf16):\n{f.read()}")
    else:
        print("Log file not found.")
        
    if os.path.exists(res_file):
        print(f"Success! {res_file} size: {os.path.getsize(res_file)} bytes")
    else:
        print(f"Failed to generate {res_file}")
    print("-" * 50)
