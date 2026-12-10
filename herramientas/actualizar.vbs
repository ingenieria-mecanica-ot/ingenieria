Rem Corre actualizar.bat sin abrir ventana (lo llama el Programador de tareas).
CreateObject("WScript.Shell").Run """" & Replace(WScript.ScriptFullName, ".vbs", ".bat") & """", 0, False
