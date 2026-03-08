import re

with open('Mindora_voice-main/nindex.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Replace absolute API paths to point to /mindora prefix
html = re.sub(r'"/api/([^"]+)"', r'"/mindora/api/\1"', html)
html = re.sub(r"'/api/([^']+)'", r"'/mindora/api/\1'", html)
html = re.sub(r'"/webhook/([^"]+)"', r'"/mindora/webhook/\1"', html)
html = re.sub(r"'/webhook/([^']+)'", r"'/mindora/webhook/\1'", html)

with open('Mindora_voice-main/nindex.html', 'w', encoding='utf-8') as f:
    f.write(html)
print('Patched nindex.html successfully.')
