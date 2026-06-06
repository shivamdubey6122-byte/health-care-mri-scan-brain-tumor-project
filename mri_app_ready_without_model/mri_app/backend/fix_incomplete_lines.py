#!/usr/bin/env python3
"""Fix incomplete lines in app.py"""

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and fix incomplete lines
new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    
    # Check for incomplete lines around the Groq API section
    if i == 424 and 'if "choices" in result and len(result["choices"])' in line and '> 0:' not in line:
        # Fix incomplete if statement
        new_lines.append('                    if "choices" in result and len(result["choices"]) > 0:\n')
        i += 1
        continue
    elif i == 425 and 'return result["choices"][0]["message"]["conten' in line and not line.strip().endswith(')'):
        # Fix incomplete return statement
        new_lines.append('                        return result["choices"][0]["message"]["content"].strip()\n')
        # Check if next line is the function definition (which means except is missing)
        if i + 1 < len(lines) and 'def generate_health_response' in lines[i + 1]:
            # Add missing except blocks
            new_lines.append('            except Exception as e:\n')
            new_lines.append('                print(f"Groq API error: {e}")\n')
            new_lines.append('        \n')
            new_lines.append('        # Option 2: Try OpenAI if API key is available\n')
            new_lines.append('        openai_api_key = os.getenv("OPENAI_API_KEY")\n')
            new_lines.append('        if openai_api_key:\n')
            new_lines.append('            try:\n')
            new_lines.append('                headers = {\n')
            new_lines.append('                    "Authorization": f"Bearer {openai_api_key}",\n')
            new_lines.append('                    "Content-Type": "application/json"\n')
            new_lines.append('                }\n')
            new_lines.append('                \n')
            new_lines.append('                payload = {\n')
            new_lines.append('                    "model": "gpt-3.5-turbo",\n')
            new_lines.append('                    "messages": [\n')
            new_lines.append('                        {\n')
            new_lines.append('                            "role": "system",\n')
            new_lines.append('                            "content": "You are a helpful health information assistant. Provide accurate, educational health information. Always remind users that this is for educational purposes and they should consult healthcare professionals for medical advice."\n')
            new_lines.append('                        },\n')
            new_lines.append('                        {\n')
            new_lines.append('                            "role": "user",\n')
            new_lines.append('                            "content": question\n')
            new_lines.append('                        }\n')
            new_lines.append('                    ],\n')
            new_lines.append('                    "max_tokens": 400,\n')
            new_lines.append('                    "temperature": 0.7\n')
            new_lines.append('                }\n')
            new_lines.append('                \n')
            new_lines.append('                response = requests.post(\n')
            new_lines.append('                    "https://api.openai.com/v1/chat/completions",\n')
            new_lines.append('                    headers=headers,\n')
            new_lines.append('                    json=payload,\n')
            new_lines.append('                    timeout=15\n')
            new_lines.append('                )\n')
            new_lines.append('                \n')
            new_lines.append('                if response.status_code == 200:\n')
            new_lines.append('                    result = response.json()\n')
            new_lines.append('                    if "choices" in result and len(result["choices"]) > 0:\n')
            new_lines.append('                        return result["choices"][0]["message"]["content"].strip()\n')
            new_lines.append('            except Exception as e:\n')
            new_lines.append('                print(f"OpenAI API error: {e}")\n')
            new_lines.append('        \n')
            new_lines.append('        return None\n')
            new_lines.append('    except Exception as e:\n')
            new_lines.append('        print(f"AI API error: {e}")\n')
            new_lines.append('        traceback.print_exc()\n')
            new_lines.append('        return None\n')
            new_lines.append('\n')
        i += 1
        continue
    
    new_lines.append(line)
    i += 1

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("✅ Fixed incomplete lines!")
print("Now restart your backend server.")

