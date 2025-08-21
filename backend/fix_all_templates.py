import os
import re

template_dir = 'app/templates'

for filename in os.listdir(template_dir):
    if filename.endswith('.html'):
        filepath = os.path.join(template_dir, filename)
        with open(filepath, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Find all url_for calls that don't have 'main.' prefix
        pattern = r"url_for\('([a-zA-Z_][a-zA-Z0-9_]*)'\)"
        matches = re.findall(pattern, content)
        
        if matches:
            print(f"Found in {filename}: {matches}")
            # Replace all url_for calls with main. prefix
            content = re.sub(pattern, r"url_for('main.\1')", content)
            
            with open(filepath, 'w', encoding='utf-8') as file:
                file.write(content)
            
            print(f"Updated {filename}")

print("All templates should be fixed now!")