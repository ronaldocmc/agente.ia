from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1]
base=ROOT/"laboratorios/paperclip-13"
dest=base/"kit-laboratorios.zip"
with ZipFile(dest,"w",ZIP_DEFLATED) as z:
    for f in sorted(base.rglob("*")):
        if f.is_file() and f!=dest and "__pycache__" not in f.parts and f.name!="referencia.json":
            z.write(f,Path("paperclip-13")/f.relative_to(base))
print(dest)
