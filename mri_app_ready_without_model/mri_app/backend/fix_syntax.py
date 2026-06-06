#!/usr/bin/env python3
"""Fix syntax error - remove orphaned except blocks"""

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    
    # Check if this is an orphaned except (except without matching try)
    if 'except Exception as e:' in line and i > 0:
        # Check if previous non-empty line is a try
        prev_line_idx = i - 1
        while prev_line_idx >= 0 and lines[prev_line_idx].strip() == '':
            prev_line_idx -= 1
        
        if prev_line_idx >= 0 and 'try:' not in lines[prev_line_idx]:
            # This is an orphaned except - skip it and its content until we find the next valid code
            print(f"Found orphaned except at line {i+1}, removing...")
            # Skip this except line
            i += 1
            # Skip indented lines that follow (they're part of the except block)
            while i < len(lines) and (lines[i].startswith(' ') or lines[i].startswith('\t') or lines[i].strip() == ''):
                i += 1
            continue
    
    new_lines.append(line)
    i += 1

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("✅ Fixed syntax errors!")
print("Now restart your backend server.")

