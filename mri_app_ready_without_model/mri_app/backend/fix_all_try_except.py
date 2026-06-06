#!/usr/bin/env python3
"""Fix all try-except blocks in the file"""

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find all try and except blocks with their line numbers and indentation
try_blocks = []
except_blocks = []

for i, line in enumerate(lines):
    stripped = line.lstrip()
    if stripped.startswith('try:'):
        indent = len(line) - len(stripped)
        try_blocks.append((i, indent, line))
    elif stripped.startswith('except') and ':' in stripped:
        indent = len(line) - len(stripped)
        except_blocks.append((i, indent, line))

print(f"Found {len(try_blocks)} try blocks and {len(except_blocks)} except blocks")

# Match try blocks with except blocks
matched_tries = set()
for try_idx, try_indent, _ in try_blocks:
    # Find the next except at the same or lower indentation
    for except_idx, except_indent, _ in except_blocks:
        if except_idx > try_idx and except_indent <= try_indent:
            matched_tries.add(try_idx)
            break

# Find unmatched try blocks
unmatched = [t for t in try_blocks if t[0] not in matched_tries]
print(f"Unmatched try blocks: {[t[0]+1 for t in unmatched]}")

# For each unmatched try, add an except block
new_lines = []
i = 0
unmatched_idx = 0

while i < len(lines):
    line = lines[i]
    
    # Check if this is an unmatched try
    if unmatched_idx < len(unmatched) and i == unmatched[unmatched_idx][0]:
        try_indent = unmatched[unmatched_idx][1]
        new_lines.append(line)
        i += 1
        
        # Find where the try block ends (next line at same or lower indentation that's not empty)
        while i < len(lines):
            next_line = lines[i]
            if next_line.strip() == '':
                new_lines.append(next_line)
                i += 1
                continue
            
            next_indent = len(next_line) - len(next_line.lstrip())
            if next_indent <= try_indent:
                # Add except block before this line
                new_lines.append(' ' * try_indent + 'except Exception as e:\n')
                new_lines.append(' ' * (try_indent + 4) + 'print(f"Error: {e}")\n')
                new_lines.append(' ' * (try_indent + 4) + 'traceback.print_exc()\n')
                new_lines.append(' ' * (try_indent + 4) + 'pass\n')
                break
            
            new_lines.append(next_line)
            i += 1
        
        unmatched_idx += 1
        continue
    
    new_lines.append(line)
    i += 1

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("✅ Fixed all try-except blocks!")

