#!/usr/bin/env python3
"""Fix try-except blocks"""

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    
    # Check if this is a try block
    if 'try:' in line and i < len(lines) - 1:
        # Look ahead to see if there's an except
        has_except = False
        indent_level = len(line) - len(line.lstrip())
        j = i + 1
        while j < len(lines):
            next_line = lines[j]
            if next_line.strip() == '':
                j += 1
                continue
            next_indent = len(next_line) - len(next_line.lstrip())
            if next_indent <= indent_level:
                # We've reached the same or lower indentation level
                if 'except' in next_line or 'finally' in next_line:
                    has_except = True
                break
            j += 1
        
        if not has_except:
            # This try block has no except - we need to add one or remove the try
            print(f"Found try without except at line {i+1}")
            # Check if it's the diabetes model loading
            if 'diabetes' in line.lower() or 'Loading diabetes' in ''.join(lines[max(0, i-2):i+3]):
                # Add except block
                new_lines.append(line)
                # Find where the try block ends
                j = i + 1
                while j < len(lines):
                    next_line = lines[j]
                    if next_line.strip() == '':
                        j += 1
                        continue
                    next_indent = len(next_line) - len(next_line.lstrip())
                    if next_indent <= indent_level:
                        # Add except before this line
                        new_lines.append(' ' * indent_level + 'except Exception as e:\n')
                        new_lines.append(' ' * (indent_level + 4) + 'print("❌ Error loading diabetes model:", e)\n')
                        new_lines.append(' ' * (indent_level + 4) + 'traceback.print_exc()\n')
                        new_lines.append(' ' * (indent_level + 4) + 'diabetes_model = None\n')
                        new_lines.append(' ' * (indent_level + 4) + 'diabetes_scaler = None\n')
                        break
                    new_lines.append(next_line)
                    j += 1
                i = j
                continue
    
    new_lines.append(line)
    i += 1

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("✅ Fixed try-except blocks!")

