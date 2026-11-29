from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]/"laboratorios/voz"
dest=root/"kit-laboratorios.zip"
with ZipFile(dest,"w",ZIP_DEFLATED) as z:
    for p in sorted(root.rglob("*")):
        if p.is_file() and p!=dest and not any(x in p.parts for x in (".venv","__pycache__")) and (p.suffix in {".html",".py",".md",".txt",".json"} or p.name==".env.example"):
            z.write(p,Path("voz")/p.relative_to(root))
print(dest)
