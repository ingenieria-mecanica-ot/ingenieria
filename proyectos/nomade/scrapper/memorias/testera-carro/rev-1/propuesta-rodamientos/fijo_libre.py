import sys,re; sys.path.insert(0,'.')
# compara fijo-libre con los dos rodamientos sujetos, cambiando solo el reparto de calculo.py; uso: libre | libre <corrimiento al apretar, mm> | dos
p=str(__import__('pathlib').Path(__file__).resolve().parents[1]/'calculo.py')
s=open(p,encoding='utf-8').read()
if sys.argv[1]=='libre':
    s=s.replace("r = fax(m - e / 2, F2, cl) + fax(m + e / 2, F1, cl) + ks * (m - u0) - H","r = fax(m, F1, cl) + ks * (m - u0) - H").replace("return ks * (m - u0) / 1e3, fax(m - e / 2, F2, cl) / 1e3, fax(m + e / 2, F1, cl) / 1e3","return ks * (m - u0) / 1e3, 0., fax(m, F1, cl) / 1e3")
    if len(sys.argv)>2: s=s.replace("U_AR = max(","U_AR = "+sys.argv[2]+" + 0 * max(")
    s=re.sub(r"\bassert ([^;\n#]*)",lambda m:"_=("+m[1].rstrip()+")  ",s)
g={'__file__':p,'__name__':'calculo'}
exec(compile(s,p,'exec'),g)
print('UAR',g['U_AR'],'FZ',g['FZ'],g['FZ1'])
for r in g['R']:
    if any(k in r[1] for k in ('a lo largo del eje','Cara vertical','chavetero del red','escalón de la p','vida','oblicuidad','raíz','primera fila')): print('%-100s %.2f %.2f %.2f'%(r[1][:100],r[2],r[3],r[5]))
