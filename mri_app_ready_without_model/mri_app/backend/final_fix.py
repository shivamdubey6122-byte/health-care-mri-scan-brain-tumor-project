#!/usr/bin/env python3
"""Final fix to remove model.predict code"""

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and remove from "preds = model.predict" to "except Exception as e:"
start_marker = 'preds = model.predict'
end_marker = 'except Exception as e:'

start_idx = content.find(start_marker)
if start_idx != -1:
    # Find the exception handler after this
    end_idx = content.find(end_marker, start_idx)
    if end_idx != -1:
        # Remove everything from start to just before the exception handler
        new_content = content[:start_idx] + content[end_idx:]
        with open('app.py', 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("✅ Removed model.predict code!")
    else:
        print("Could not find exception handler")
else:
    print("Could not find model.predict - might already be removed")

print("Now restart your backend server.")

