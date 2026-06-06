#!/usr/bin/env python3
"""Remove old model.predict code"""

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and remove the section from "# Load image" to just before "except Exception as e:"
new_lines = []
skip_mode = False
skip_count = 0

for i, line in enumerate(lines):
    if '# Load image' in line and not skip_mode:
        # Start skipping - this is old model code
        skip_mode = True
        skip_count = 0
        continue
    elif skip_mode:
        # We're in the old model code section
        if 'except Exception as e:' in line:
            # End of old code, keep this line
            skip_mode = False
            new_lines.append(line)
        else:
            # Skip this line
            continue
    else:
        # Normal line, keep it
        new_lines.append(line)

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("✅ Removed old model prediction code!")
print("Now restart your backend server.")

