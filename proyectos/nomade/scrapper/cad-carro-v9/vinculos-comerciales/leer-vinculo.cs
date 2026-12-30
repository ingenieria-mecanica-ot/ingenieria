using System; using System.Runtime.InteropServices; using System.Runtime.InteropServices.ComTypes; using SolidWorks.Interop.sldworks;
class V {
  [DllImport("ole32.dll")] static extern int GetRunningObjectTable(int r, out IRunningObjectTable p);
  [DllImport("ole32.dll")] static extern int CreateBindCtx(int r, out IBindCtx p);
  static ISldWorks Sw(int pid){ IRunningObjectTable t; GetRunningObjectTable(0,out t); IBindCtx c; CreateBindCtx(0,out c); IEnumMoniker e; t.EnumRunning(out e); var m=new IMoniker[1];
    while(e.Next(1,m,IntPtr.Zero)==0){ string n; m[0].GetDisplayName(c,null,out n); if(n.EndsWith("SolidWorks_PID_"+pid)){ object o; t.GetObject(m[0],out o); return (ISldWorks)o; } } return null; }
  [STAThread] static int Main(string[] a){ Console.OutputEncoding=System.Text.Encoding.UTF8; var sw=Sw(int.Parse(a[0])); if(sw==null){Console.WriteLine("sin SolidWorks propio");return 2;}
    var d=(IModelDoc2)sw.ActiveDoc; if(!d.GetPathName().Equals(a[1],StringComparison.OrdinalIgnoreCase)){Console.WriteLine("activo otro: "+d.GetPathName());return 3;}
    var f=(Feature)d.FirstFeature(); while(f!=null && f.GetTypeName2()!="MBimport") f=(Feature)f.GetNextFeature(); if(f==null){Console.WriteLine("sin importada");return 4;}
    f.Select2(false,0); Console.WriteLine(f.Name+" interconnect "+f.Is3DInterconnectFeature+" desactualizado "+f.Is3DInterconnectUpdateAvailable); object o2; int r=f.GetImportedFeatureParameters(out o2); var x=o2 as IImport3DInterconnectData; Console.WriteLine("lee "+r+" "+(x==null?"nulo":x.GetReferencedFileName())); if(x==null) return 5;
    if(a.Length>2){ x.SetReferencedFileName(a[2]); Console.WriteLine("cambia "+f.SetImportedFeatureParameters(x)); f.GetImportedFeatureParameters(out o2); Console.WriteLine("queda "+((IImport3DInterconnectData)o2).GetReferencedFileName()); } return 0; } }
