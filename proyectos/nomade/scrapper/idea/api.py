"""Cliente minimo de la API REST de IDEA StatiCa Connection 26.1. El servicio se arranca aparte: IDEA_URL o puerto 5055."""
import json, os, time, urllib.error, urllib.request, uuid

B = os.environ.get('IDEA_URL', 'http://localhost:5055') + '/api/5'
CID = urllib.request.urlopen(B + '/clients/connect-client', timeout=60).read().decode().strip().strip('"')

GARG = 2 ** -.5      # IDEA guarda la garganta en 'size', no el cateto: size = cateto * GARG


def req(m, p, body=None, raw=False, hdr=None, data=None, t=115):
    h = {'ClientId': CID, **(hdr or {})}
    if body is not None: data = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
    for i in range(6):
        try: b = urllib.request.urlopen(urllib.request.Request(B + p, data=data, method=m, headers=h), timeout=t).read(); break
        except urllib.error.HTTPError as e:
            s = e.read().decode(errors='replace')
            if e.code == 503 and 'quota could not be verified' in s and i < 5: time.sleep(5 * (i + 1)); continue      # el servicio de licencias no contesto: el pedido no se ejecuto
            raise RuntimeError(f'{m} {p} {e.code}: ' + s[:600])
    return b if raw else (json.loads(b) if b else None)


def _archivo(p, campo, path, datos=None):
    bd = uuid.uuid4().hex
    if datos is None: datos = open(path, 'rb').read()
    q = (f'--{bd}\r\nContent-Disposition: form-data; name="{campo}"; filename="{os.path.basename(path)}"\r\n'
         'Content-Type: application/octet-stream\r\n\r\n').encode() + datos + f'\r\n--{bd}--\r\n'.encode()
    return req('POST', p, data=q, hdr={'Content-Type': 'multipart/form-data; boundary=' + bd})


def abrir(path): return _archivo('/projects/open', 'ideaConFile', path)['projectId']


def importar(path):
    b = open(path, 'rb').read()
    if b[:2] not in (b'\xff\xfe', b'\xfe\xff'): b = b.decode('utf-8-sig').encode('utf-16')      # la importacion exige UTF-16 con BOM
    return _archivo('/projects/import-iom-file', 'containerXmlFile', path, b)['projectId']


def cerrar(pid): req('GET', f'/projects/{pid}/close', raw=True)


def guardar(pid, path):
    with open(path, 'wb') as f: f.write(req('GET', f'/projects/{pid}/download', raw=True))
