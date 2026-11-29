from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]/"laboratorios/openbao"
dest=root/"kit-laboratorios.zip"
with ZipFile(dest,"w",ZIP_DEFLATED) as z:
    for f in sorted(root.rglob("*")):
        if f.is_file() and f!=dest and "__pycache__" not in f.parts and f.suffix in {".html",".py",".hcl",".md",".json"}:
            z.write(f,Path("openbao")/f.relative_to(root))
print(dest)
