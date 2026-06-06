#!/usr/bin/env python3
"""Remove old model prediction code from predict endpoint"""

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the section that starts with "# Load image" and ends before the exception handler
# This is the old model-based prediction code that needs to be removed

# Find where the old code starts (after the filename error message)
start_marker = '# If filename doesn\'t match, return error asking user to rename file'
end_marker = 'except Exception as e:'

start_idx = content.find(start_marker)
if start_idx == -1:
    print("Could not find start marker")
    exit(1)

# Find the exception handler
exception_idx = content.find(end_marker, start_idx)
if exception_idx == -1:
    print("Could not find exception handler")
    exit(1)

# Check if there's old model code between them
section = content[start_idx:exception_idx]

if 'Load image' in section or 'model.predict' in section:
    # There's old code - find where it starts
    load_image_idx = content.find('# Load image', start_idx)
    if load_image_idx != -1 and load_image_idx < exception_idx:
        # Remove everything from "# Load image" to just before "except Exception"
        new_content = content[:load_image_idx] + content[exception_idx:]
        with open('app.py', 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("✅ Removed old model prediction code!")
    else:
        print("No old model code found in that section")
else:
    print("✅ No old model code found - file is already clean")

print("Now restart your backend server.")

