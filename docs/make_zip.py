import os
import zipfile
from pathlib import Path

BASE = Path(r"C:\Users\broyl\Documents\gamecraft-ai")
OUT = BASE / "reports" / "GameCraft_AI_project.zip"

exclude_dirs = {".git", "__pycache__", ".ipynb_checkpoints"}
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        for f in files:
            p = Path(root) / f
            if p.name == OUT.name:
                continue
            z.write(p, p.relative_to(BASE))

print("zip:", OUT, round(OUT.stat().st_size / 1024, 1), "KB")
with zipfile.ZipFile(OUT) as z:
    names = z.namelist()
print("files:", len(names))
for n in sorted(names)[:40]:
    print(" ", n)
