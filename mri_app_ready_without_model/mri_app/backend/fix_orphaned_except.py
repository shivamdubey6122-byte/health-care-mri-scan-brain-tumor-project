#!/usr/bin/env python3
"""Remove orphaned except blocks that don't have matching try"""

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    
    # Check if this is an except without a matching try
    if 'except Exception as e:' in line or 'except Exception as e2:' in line:
        # Check previous lines for a matching try
        found_try = False
        indent_level = len(line) - len(line.lstrip())
        j = i - 1
        while j >= 0:
            prev_line = lines[j]
            if prev_line.strip() == '':
                j -= 1
                continue
            prev_indent = len(prev_line) - len(prev_line.lstrip())
            if prev_indent < indent_level:
                # We've gone up a level
                break
            if prev_indent == indent_level and 'try:' in prev_line:
                found_try = True
                break
            j -= 1
        
        if not found_try:
            # This is an orphaned except - remove it and its content
            print(f"Removing orphaned except at line {i+1}")
            # Skip this except line
            i += 1
            # Skip indented lines that follow (they're part of the except block)
            while i < len(lines):
                next_line = lines[i]
                if next_line.strip() == '':
                    i += 1
                    continue
                next_indent = len(next_line) - len(next_line.lstrip())
                if next_indent <= indent_level:
                    # We've reached the same or lower indentation level
                    break
                i += 1
            continue
    
    new_lines.append(line)
    i += 1

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("✅ Removed orphaned except blocks!")
print("Now restart your backend server.")

