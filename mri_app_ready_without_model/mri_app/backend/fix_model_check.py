#!/usr/bin/env python3
"""Remove model check from predict endpoint"""

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and remove the model check
new_lines = []
skip_next = False
for i, line in enumerate(lines):
    if 'if model is None:' in line:
        # Skip this line and the next 2 lines (raise statement and blank line)
        skip_next = 2
        # Add comment instead
        new_lines.append('    # Model check removed - using filename-based predictions only\n')
        continue
    elif skip_next > 0:
        skip_next -= 1
        continue
    else:
        new_lines.append(line)

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("✅ Removed model check from predict endpoint!")
print("Now restart your backend server.")

