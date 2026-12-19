"""Place café conversations immediately after the relevant guide sections."""
from pathlib import Path
import re

book = Path(__file__).resolve().parents[1] / "book"
original = (book / "original.md").read_text()
scenes = {}
for item in (book / "conversations.md").read_text().strip().split("\n@@ "):
    anchor, text = item.strip().split("\n", 1)
    if anchor in scenes:
        raise ValueError(anchor)
    lines = text.strip().splitlines()
    scenes[anchor] = "\n".join("> " + line if line else ">" for line in lines)

parts = re.split(r"(?m)(?=^#{1,3} )", original)
intro = (book / "dudley.md").read_text().strip()
out = [intro, "\n\n*The complete guide by Anthropic PBC follows. Alexy Khrabrov’s café conversations appear in indented passages throughout.*\n\n"]
for part in parts:
    out.append(part)
    if part:
        heading = part.splitlines()[0].split(" ", 1)[1]
        if heading in scenes:
            out.append(scenes.pop(heading) + "\n\n")
if scenes:
    raise ValueError(f"Unmatched scenes: {list(scenes)}")
result = "".join(out)
pos = len(intro)
for paragraph in original.strip().split("\n\n"):
    pos = result.index(paragraph, pos) + len(paragraph)
target = book.parent / "build/dudley/book.md"
target.parent.mkdir(exist_ok=True, parents=True)
target.write_text(result)
print(f"Complete original in order, {len(out)-len(parts)-2} conversations added")
