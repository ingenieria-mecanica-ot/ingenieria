import gmsh, numpy as np, pyvista as pv, sys
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.open('malla.med'); t,x,_=gmsh.model.mesh.getNodes(); x=x.reshape(-1,3); inv=np.zeros(int(t.max())+1,int); inv[t.astype(int)]=np.arange(len(t))
C=[];T=[]
for et,_,el in zip(*gmsh.model.mesh.getElements(3)):
    n=gmsh.model.mesh.getElementProperties(et)[3]; k={10:4,15:6}[n]; c=inv[el.astype(int)].reshape(-1,n)[:,:k]; C.append(np.c_[np.full(len(c),k),c].ravel()); T.append(np.full(len(c),{4:10,6:13}[k]))
g=pv.UnstructuredGrid(np.concatenate(C),np.concatenate(T),x); s=g.extract_surface()
p=pv.Plotter(off_screen=True,shape=(1,2),window_size=(2400,1300),border=False)
for i,(pos,z) in enumerate((([(-900,500,900),(-60,-90,0),(0,1,0)],1.5),([(-420,-40,330),(-60,-85,70),(0,1,0)],2.0))):
    p.subplot(0,i); p.set_background('white'); p.add_mesh(s,color='#cfe3d6',show_edges=True,edge_color='#1f3d2b',line_width=1); p.camera_position=pos; p.camera.zoom(z)
p.screenshot(sys.argv[1])
