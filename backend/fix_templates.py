import os
import re

template_dir = 'app/templates'

for filename in os.listdir(template_dir):
    if filename.endswith('.html'):
        filepath = os.path.join(template_dir, filename)
        with open(filepath, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Remove the extra backslashes
        content = content.replace("\\'", "'")
        
        with open(filepath, 'w', encoding='utf-8') as file:
            file.write(content)
        
        print(f"Fixed {filename}")