import os
import re
import json

# Paths relative to the script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.join(SCRIPT_DIR, 'Source')
JSON_FILE = os.path.join(SCRIPT_DIR, 'translations.json')
OUTPUT_FILE = os.path.join(SCRIPT_DIR, 'missing_translations.txt')

# Files to process as requested
# 'Source/strings_source.rc' likely corresponds to 'stringtable_source.rc' based on directory listing
FILES_TO_SCAN = [
    'menu_source.rc',
    'dialog_source.rc',
    'stringtable_source.rc' 
]

def load_existing_translations():
    """Load the existing keys from translations.json"""
    if not os.path.exists(JSON_FILE):
        print(f"Warning: {JSON_FILE} not found.")
        return set()
    
    try:
        with open(JSON_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Keys in JSON are like "\"Text\"" (including the surrounding quotes)
            return set(data.keys())
    except Exception as e:
        print(f"Error loading {JSON_FILE}: {e}")
        return set()

def extract_strings_from_rc(file_path):
    """Extract potential string resources from an RC file."""
    strings = set()
    if not os.path.exists(file_path):
        print(f"Error: File not found {file_path}")
        return strings

    try:
        # Try UTF-8 first
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except UnicodeDecodeError:
        # Fallback to UTF-16 (common for Windows RC files)
        try:
            with open(file_path, 'r', encoding='utf-16') as f:
                content = f.read()
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return strings

    # RegEx strategy:
    # 1. We want to find strings enclosed in double quotes.
    # 2. RC files often use doubled double-quotes ("") to escape a quote within a string, 
    #    but standard regex "..." matches usually work for extraction if we are careful.
    #    The regex r'"((?:[^"]|"")*)"' handles escaped quotes in RC format (if they use "").
    #    However, C-style escaping \" is also sometimes used or confusingly mixed in some environments.
    #    Looking at the files, it seems standard Windows RC.
    
    # We'll use a simple pattern that captures "..." 
    # capturing the quotes as well because translations.json includes them.
    
    # Exclude #include lines
    lines = content.splitlines()
    for line in lines:
        line = line.strip()
        if line.startswith('#'):
            continue
        
        # Find all quoted strings in the line
        # This simple regex matches "..." strictly. 
        # It might miss strings containing escaped quotes via backslash, but RC usually uses "".
        # If the file uses \", we might need r'("(?:\\[\s\S]|[^"])*")'
        
        # Checking translations.json, keys are like "\"Text\"".
        # Let's extract anything that looks like a string.
        
        matches = re.findall(r'("(?:[^"\\]|\\.)*")', line)
        for s in matches:
            if s == '""': continue
            
            # Heuristics to exclude non-translatable items
            # Exclude font names if preceded by FONT
            if line.strip().startswith('FONT') and s in line:
                 # FONT 8, "MS Sans Serif" -> skip "MS Sans Serif"
                 continue
            
            # Exclude include directives if any passed through (though we skip #)
            
            strings.add(s)
            
    return strings

def main():
    print("Loading existing translations...")
    translated_keys = load_existing_translations()
    print(f"Found {len(translated_keys)} existing translation keys.")
    
    all_untranslated = set()
    
    for filename in FILES_TO_SCAN:
        file_path = os.path.join(SOURCE_DIR, filename)
        # Check if user meant strings_source.rc but file is stringtable_source.rc
        if filename == 'strings_source.rc' and not os.path.exists(file_path):
             alt_path = os.path.join(SOURCE_DIR, 'stringtable_source.rc')
             if os.path.exists(alt_path):
                 print(f"Redirecting {filename} to {alt_path}")
                 file_path = alt_path

        print(f"Scanning {file_path}...")
        found = extract_strings_from_rc(file_path)
        print(f"  Found {len(found)} strings.")
        
        for s in found:
            if s not in translated_keys:
                all_untranslated.add(s)

    print(f"Total untranslated unique strings found: {len(all_untranslated)}")
    
    # Sort for easier reading
    sorted_untranslated = sorted(list(all_untranslated))
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for s in sorted_untranslated:
            f.write(s + "\n")
            
    print(f"Done. Untranslated strings saved to: {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
