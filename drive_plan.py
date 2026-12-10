"""Compara los PDF del repo contra drive_sync.json y lista lo que falta subir a Google Drive.
Uso: python3 drive_plan.py            -> imprime JSON con acciones (new / changed / removed)
     python3 drive_plan.py --commit   -> marca como sincronizado el estado actual (correr solo tras subir todo)
     --folder <Subcarpeta>            -> limita el plan y el --commit a esa subcarpeta (p. ej. Reporte_Ejecutivo);
                                         el estado de las demás subcarpetas en drive_sync.json no se toca."""
import json, hashlib, glob, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open('drive_sync.json'))
folder = sys.argv[sys.argv.index('--folder') + 1] if '--folder' in sys.argv else None
pat = f'{folder}/*.pdf' if folder else '*/*.pdf'
cur = {p: hashlib.sha256(open(p, 'rb').read()).hexdigest() for p in sorted(glob.glob(pat))}
in_scope = lambda p: folder is None or p.split('/')[0] == folder
if '--commit' in sys.argv:
    synced = {p: h for p, h in m['synced'].items() if not in_scope(p)}
    synced.update(cur)
    m['synced'] = dict(sorted(synced.items()))
    json.dump(m, open('drive_sync.json', 'w'), indent=1); print('ok', len(cur)); sys.exit()
acts = []
for p, h in cur.items():
    if p not in m['synced'] or m['synced'][p] != h:
        sub, name = p.split('/')
        acts.append({"action": "new" if p not in m['synced'] else "changed", "title": name,
                     "folder": sub, "parentId": m['drive_folders'].get(sub), "sha256": h,
                     "path": os.path.abspath(p)})
for p in m['synced']:
    if in_scope(p) and p not in cur:
        sub, name = p.split('/'); acts.append({"action": "removed", "title": name, "folder": sub, "parentId": m['drive_folders'].get(sub)})
print(json.dumps(acts, indent=1, ensure_ascii=False))
