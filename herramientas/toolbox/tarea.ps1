# Alta o baja de la tarea «Toolbox al día» para el usuario actual. Uso en LEEME.md.
param([ValidateSet('Alta', 'Baja')][string]$Accion = 'Alta', [string]$Carpeta = 'C:\ingenieria\toolbox-log')
$ErrorActionPreference = 'Stop'
$tarea = 'Toolbox al día'
try {
    if ($Accion -eq 'Baja') {
        Unregister-ScheduledTask -TaskName $tarea -Confirm:$false
        "OK: tarea «$tarea» dada de baja. El registro queda en $Carpeta."
        exit 0
    }
    # La tarea usa una copia fija: el repo puede estar en una rama que no tenga el script.
    New-Item -ItemType Directory -Path $Carpeta -Force | Out-Null
    Copy-Item -LiteralPath "$PSScriptRoot\toolbox.ps1" -Destination $Carpeta -Force
    $usuario = [Security.Principal.WindowsIdentity]::GetCurrent().Name
    # conhost --headless: sin él, PowerShell muestra una ventana cada vez.
    $hacer = New-ScheduledTaskAction -Execute "$env:SystemRoot\System32\conhost.exe" -Argument "--headless powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$Carpeta\toolbox.ps1`" -Accion Actualizar"
    $cada2h = New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Hours 2)
    $alEntrar = New-ScheduledTaskTrigger -AtLogOn -User $usuario
    $ajustes = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
    $quien = New-ScheduledTaskPrincipal -UserId $usuario -LogonType Interactive -RunLevel Limited
    try { Register-ScheduledTask -TaskName $tarea -Action $hacer -Trigger $alEntrar, $cada2h -Settings $ajustes -Principal $quien -Force | Out-Null; $cuando = 'al iniciar sesión y cada 2 horas' }
    catch {
        # Sin administrador, Windows puede negar el disparo al iniciar sesión.
        Register-ScheduledTask -TaskName $tarea -Action $hacer -Trigger $cada2h -Settings $ajustes -Principal $quien -Force | Out-Null; $cuando = 'cada 2 horas'
    }
    Start-ScheduledTask -TaskName $tarea
    "OK: tarea «$tarea» dada de alta, corre $cuando. Primera corrida en marcha; registro en $Carpeta\toolbox.log"
    exit 0
}
catch { "FALLA: $($_.Exception.Message)"; exit 2 }
