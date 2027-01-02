"""Copia a la Toolbox maestra el tornillo DIN EN 24018 (con M5x10) y la arandela elástica DIN 6905, y actualiza sus dos listas.
Autorizado por Fede: tarjetas del 31/12/2026 01:09 y 01:27."""
import hashlib, os, shutil, time
L = r"C:\SOLIDWORKS Data"
M = r"G:\Unidades compartidas\Ingeniería\Recursos\REC-Componentes CAD Standard\REC.CAD.BUL-Bulonería\Toolbox Maestra"
B = r"C:\ingenieria\respaldo-toolbox-20261231-M5\maestra"
F = {r"browser\DIN\bolts and screws\hex bolts and screws\hex screw gradec_din.sldprt": "B07890988A9B32BC7F4108E9FFA6733A9F206342",
     r"browser\DIN\washers\spring lock washers\spring lock washer 2_din.sldprt": "E525BF753F6BABB0BC031E4E290EAF84B76C4FC4"}
LISTAS = ("lista-sha1.csv", "piezas-propias.csv")
h = lambda f: hashlib.sha1(open(f, "rb").read()).hexdigest().upper()
DM = os.path.join(M, "SOLIDWORKS Data")
foto = lambda: {os.path.join(a, n): (os.path.getsize(os.path.join(a, n)), os.path.getmtime(os.path.join(a, n))) for a, _, x in os.walk(M) for n in x}
os.makedirs(B, exist_ok=True)
for r, v in F.items():
    assert h(os.path.join(DM, r)) == v, r
antes = foto()
for f in [os.path.join(DM, r) for r in F] + [os.path.join(M, n) for n in LISTAS]:
    d = os.path.join(B, os.path.basename(f)); assert not os.path.exists(d), d
    shutil.copy2(f, d); assert h(d) == h(f)
assert h(os.path.join(L, list(F)[0])) == h(r"C:\ingenieria\planta-20261230\toolbox-m5\trabajo\hex screw gradec_din.sldprt")
lin = {}
for r in F:
    o, d = os.path.join(L, r), os.path.join(DM, r)
    shutil.copyfile(o, d); os.utime(d, (os.path.getatime(o), os.path.getmtime(o))); s = h(d); assert s == h(o)
    st = os.stat(d); lin[r] = (str(st.st_size), time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(st.st_mtime)), s)
p = os.path.join(M, LISTAS[0]); T = open(p, "rb").read().split(b"\r\n")
for r, (n, m, s) in lin.items():
    i = [k for k, l in enumerate(T) if l.startswith(f'"{r}",'.encode())]; assert len(i) == 1
    T[i[0]] = f'"{r}","{n}","{m}","True","{s}"'.encode()
open(p, "wb").write(b"\r\n".join(T))
p = os.path.join(M, LISTAS[1]); b = open(p, "rb").read(); assert b.endswith(b"\r\n")
open(p, "ab").write(b"".join(f'"2-otra modificada despues de la instalacion","{os.path.dirname(r)}","{os.path.basename(r)}","{n}","{m}","{s}"\r\n'.encode() for r, (n, m, s) in lin.items()))
time.sleep(3); des = foto()
print("cambiados", [k[len(M) + 1:] for k in des if antes.get(k) != des[k]], "faltan", [k for k in antes if k not in des])
for r in F: print(os.path.basename(r), h(os.path.join(DM, r)) == h(os.path.join(L, r)), lin[r])
for n in LISTAS:
    a, c = open(os.path.join(B, n), "rb").read().split(b"\r\n"), open(os.path.join(M, n), "rb").read().split(b"\r\n"); print(n, len(a), len(c), "líneas nuevas o distintas", len(set(c) - set(a)))
