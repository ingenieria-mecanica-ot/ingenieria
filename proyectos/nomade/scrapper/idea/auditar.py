"""Compara el largo de cada cordon de borde con el del borde recto completo de la placa (aristas alineadas unidas). Uso: python auditar.py <archivo.ideaCon> [...]
Lista los cordones de menos del 80 % de su borde: puede ser a proposito (las dos piezas se tocan en parte) o un borde mal elegido."""
import json, os, re, sys
import numpy as np
import api


def auditar(f):
    pid = api.abrir(f); C = f"/projects/{pid}/connections/{api.req('GET', f'/projects/{pid}/connections')[0]['id']}"
    d = json.loads(api.req('GET', C + '/export-iom-connection-data', raw=True, hdr={'Accept': 'application/json'})); x = api.req('GET', C + '/export-iom', raw=True).decode('utf-8-sig'); api.cerrar(pid); E = []
    for p in d['plates']:
        V = []
        for a, b in re.findall(r'(?:[ML]|A(?: \S+){5}) (\S+) (\S+)', p['region']):
            q = np.array([p['origin'][c] + float(a) * p['axisX'][c] + float(b) * p['axisY'][c] for c in 'xyz']) * 1e3
            if not V or np.linalg.norm(q - V[-1]) > .01: V.append(q)
        if np.linalg.norm(V[0] - V[-1]) < .01: V.pop()
        k = len(V); u = [(V[(i + 1) % k] - V[i]) / np.linalg.norm(V[(i + 1) % k] - V[i]) for i in range(k)]
        V = [V[i] for i in range(k) if np.linalg.norm(np.cross(u[i - 1], u[i])) > 1e-3]; E += [(p['name'], V[i - 1], V[i]) for i in range(len(V))]
    o = []; W = re.findall(r'<WeldData>.*?</WeldData>', x, re.S)
    for w in W:
        q = [float(z) * 1e3 for z in re.findall(r'<[XYZ]>(.*?)</[XYZ]>', w)][:6]
        if len(q) < 6: continue
        a, b = np.array(q[:3]), np.array(q[3:]); l = np.linalg.norm(b - a); mejor = None
        for n, u, v in E:
            L = np.linalg.norm(v - u); t = (v - u) / L; g = max(np.linalg.norm(np.cross(a - u, t)), np.linalg.norm(np.cross(b - u, t))); s = sorted(((a - u) @ t, (b - u) @ t))
            if g < 4 and s[0] > -4 and s[1] < L + 4 and (mejor is None or g < mejor[0] - 1e-6): mejor = (g, n, L)
        if mejor and l < .8 * mejor[2]: o.append((re.search(r'<Name>(.*?)</Name>', w)[1][:34], round(l), round(mejor[2])))
    return len(W), o


if __name__ == '__main__':
    sys.stdout.reconfigure(errors='replace')
    for f in sys.argv[1:]: print(os.path.basename(f)[:26], *auditar(f), flush=True)
