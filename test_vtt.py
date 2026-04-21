import re

text = """WEBVTT
Kind: captions
Language: en

00:00:00.080 --> 00:00:01.670 align:start position:0%
 
In<00:00:00.320><c> all</c><00:00:00.480><c> my</c><00:00:00.719><c> work</c><00:00:00.880><c> with</c><00:00:01.040><c> some</c><00:00:01.199><c> of</c><00:00:01.280><c> the</c><00:00:01.439><c> most</c>

00:00:01.670 --> 00:00:01.680 align:start position:0%
In all my work with some of the most
 
00:00:01.680 --> 00:00:03.510 align:start position:0%
In all my work with some of the most
successful<00:00:02.240><c> people</c><00:00:02.480><c> in</c><00:00:02.720><c> the</c><00:00:02.879><c> world,</c><00:00:03.280><c> one</c><00:00:03.520><c> of</c>

00:00:03.510 --> 00:00:03.520 align:start position:0%
successful people in the world, one of
"""

# Remove WEBVTT headers
content = re.sub(r'^(WEBVTT|Kind:|Language:|Style:|Region:).*\n?', '', text, flags=re.MULTILINE)

# My previous failing regex:
# content = re.sub(r'^\d{2}:\d{2}:\d{2}\.\d{3} -->.*?\n', '', content, flags=re.MULTILINE)

# Improved regex:
content = re.sub(r'^\d{2}:\d{2}:\d{2}\.\d{3} -->.*$', '', content, flags=re.MULTILINE)
content = re.sub(r'^\d{2}:\d{2}\.\d{3} -->.*$', '', content, flags=re.MULTILINE)
content = re.sub(r'<[^>]+>', '', content)

lines = [line.strip() for line in content.split('\n') if line.strip()]

final_lines = []
for i in range(len(lines)):
    current = lines[i]
    # Only skip if the exact current line is the prefix of the next line
    if i + 1 < len(lines) and lines[i+1].startswith(current) and current != lines[i+1]:
        continue
    if not final_lines or final_lines[-1] != current:
        final_lines.append(current)

print("FINAL:")
print('\n'.join(final_lines))
