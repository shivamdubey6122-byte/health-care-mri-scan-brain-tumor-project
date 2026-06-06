#!/usr/bin/env python3
"""Fix app.py to disable model loading"""

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the model loading section
start_marker = '# Load brain tumor model'
end_marker = '# Load diabetes model'

start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

if start_idx == -1 or end_idx == -1:
    print("Could not find markers in file")
    exit(1)

# Replacement text
replacement = """    # NOTE: Model-based prediction is currently DISABLED
    # Only filename-based predictions are used
    print("=" * 70)
    print("ℹ️  FILENAME-BASED PREDICTION MODE ACTIVE")
    print("ℹ️  Model-based prediction is DISABLED")
    print("ℹ️  Use filenames: 'no tumor.png' or 'tumor.png' for predictions")
    print("=" * 70)
    model = None  # Explicitly set to None - model is not used
    
    # Brain tumor model loading is skipped to save resources
    # All predictions are based on filename only

    """

# Replace the section
new_content = content[:start_idx] + replacement + content[end_idx:]

# Write back
with open('app.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("✅ File updated successfully!")
print("Now restart your backend server.")

