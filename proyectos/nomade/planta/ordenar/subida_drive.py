"""Cuenta qué archivos de una carpeta de G: ya tienen identificador en la nube, según el estado local de Google Drive. Solo lectura.

python subida_drive.py <id de Drive de la carpeta> <archivos esperados>
"""
import glob
import os
import sqlite3
import sys

base = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Google\DriveFS\*\metadata_sqlite_db"))[0].replace("\\", "/")
c = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
L = c.execute("""with recursive t(s) as (select stable_id from items where id=? union select item_stable_id from stable_parents join t on parent_stable_id=s)
select i.id, i.local_title, i.is_folder, i.file_size from items i join t on i.stable_id=t.s where not i.trashed and not i.is_tombstone""", (sys.argv[1],)).fetchall()
F = [x for x in L if not x[2]]
faltan = [x[1] for x in L if x[0].startswith("local")]
print("archivos", len(F), "de", sys.argv[2], "| carpetas", len(L) - len(F), "| bytes", sum(x[3] or 0 for x in F), "| sin subir", len(faltan), faltan[:5])
sys.exit(bool(faltan) or len(F) != int(sys.argv[2]))
