"""Cliente minimo de la API REST de IDEA StatiCa Connection 26.1. El servicio se arranca aparte: IDEA_URL o puerto 5055."""
import json, os, urllib.error, urllib.request, uuid

B = os.environ.get('IDEA_URL', 'http://localhost:5055') + '/api/5'
CID = urllib.request.urlopen(B + '/clients/connect-client', timeout=60).read().decode().strip().strip('"')


def req(m, p, body=None, raw=False, hdr=None, data=None, t=115):
    h = {'ClientId': CID, **(hdr or {})}
    if body is not None: data = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
    try: b = urllib.request.urlopen(urllib.request.Request(B + p, data=data, method=m, headers=h), timeout=t).read()
    except urllib.error.HTTPError as e: raise RuntimeError(f'{m} {p} {e.code}: ' + e.read().decode(errors='replace')[:600])
    return b if raw else (json.loads(b) if b else None)


def _archivo(p, campo, path):
    bd = uuid.uuid4().hex
    q = (f'--{bd}\r\nContent-Disposition: form-data; name="{campo}"; filename="{os.path.basename(path)}"\r\n'
         'Content-Type: application/octet-stream\r\n\r\n').encode() + open(path, 'rb').read() + f'\r\n--{bd}--\r\n'.encode()
    return req('POST', p, data=q, hdr={'Content-Type': 'multipart/form-data; boundary=' + bd})


def abrir(path): return _archivo('/projects/open', 'ideaConFile', path)['projectId']
def importar(path): return _archivo('/projects/import-iom-file', 'containerXmlFile', path)['projectId']
def cerrar(pid): req('GET', f'/projects/{pid}/close', raw=True)


def guardar(pid, path):
    with open(path, 'wb') as f: f.write(req('GET', f'/projects/{pid}/download', raw=True))
