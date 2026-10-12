import os
import re

IGNORE_DIRS = {'.git', 'node_modules', '__pycache__', '.data', 'dist', 'build'}

def replace_in_string(content):
    # Specific replacements
    content = content.replace("Google Gemini", "Google Gemini")
    content = content.replace("Gemini AI", "Gemini AI")
    content = content.replace("Gemini Agent", "Gemini Agent")
    content = content.replace("GEMINI_API_KEY", "GEMINI_API_KEY")
    content = content.replace("GEMINI_API_URL", "GEMINI_API_URL")
    content = content.replace("GEMINI_MODEL", "GEMINI_MODEL")
    content = content.replace("GEMINI_TIMEOUT_SECONDS", "GEMINI_TIMEOUT_SECONDS")
    content = content.replace("GEMINI_MODE", "GEMINI_MODE")
    
    # Generic replacements
    # This might catch things like "bob_orange" -> "gemini_orange"
    content = re.sub(r'\bbob\b', 'gemini', content)
    content = re.sub(r'\bBob\b', 'Gemini', content)
    content = re.sub(r'\bBOB\b', 'GEMINI', content)
    
    return content

def rename_and_replace(start_dir):
    # First, gather all files to rename
    for root, dirs, files in os.walk(start_dir, topdown=False):
        # Filter dirs
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        
        for name in files + dirs:
            if 'gemini' in name.lower() and name not in IGNORE_DIRS:
                old_path = os.path.join(root, name)
                new_name = name.replace('gemini', 'gemini').replace('Gemini', 'Gemini').replace('GEMINI', 'GEMINI')
                new_path = os.path.join(root, new_name)
                print(f"Renaming {old_path} -> {new_path}")
                os.rename(old_path, new_path)

    # Now do content replacement
    for root, dirs, files in os.walk(start_dir):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        
        for name in files:
            file_path = os.path.join(root, name)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            except UnicodeDecodeError:
                continue # Skip binary files
            
            new_content = replace_in_string(content)
            
            if new_content != content:
                print(f"Modifying content of {file_path}")
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)

if __name__ == "__main__":
    rename_and_replace(".")
