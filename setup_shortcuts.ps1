$WshShell = New-Object -ComObject WScript.Shell

$desktop = [System.Environment]::GetFolderPath('Desktop')
$startMenu = [System.Environment]::GetFolderPath('StartMenu') + "\Programs"
$projectDir = "C:\Users\Agastya\Downloads\HourJournal"
$appPath = "$projectDir\app.py"
$pythonw = "C:\Users\Agastya\AppData\Local\Programs\Python\Python312\pythonw.exe"
$icon = "$projectDir\assets\app.ico"

# 1. Desktop Shortcut
$desktopShortcut = $WshShell.CreateShortcut("$desktop\HourJournal.lnk")
$desktopShortcut.TargetPath = $pythonw
$desktopShortcut.Arguments = "`"$appPath`""
$desktopShortcut.WorkingDirectory = $projectDir
$desktopShortcut.IconLocation = "$icon,0"
$desktopShortcut.Description = "HourJournal - Hourly Accountability & Progress Tracker"
$desktopShortcut.Save()
Write-Output "Desktop shortcut created at $desktop\HourJournal.lnk"

# 2. Start Menu Shortcut (enables searching 'HourJournal' in Windows Start Menu)
$startShortcut = $WshShell.CreateShortcut("$startMenu\HourJournal.lnk")
$startShortcut.TargetPath = $pythonw
$startShortcut.Arguments = "`"$appPath`""
$startShortcut.WorkingDirectory = $projectDir
$startShortcut.IconLocation = "$icon,0"
$startShortcut.Description = "HourJournal - Hourly Accountability & Progress Tracker"
$startShortcut.Save()
Write-Output "Start Menu shortcut created at $startMenu\HourJournal.lnk"

# 3. Project Directory Shortcut
$localShortcut = $WshShell.CreateShortcut("$projectDir\HourJournal.lnk")
$localShortcut.TargetPath = $pythonw
$localShortcut.Arguments = "`"$appPath`""
$localShortcut.WorkingDirectory = $projectDir
$localShortcut.IconLocation = "$icon,0"
$localShortcut.Description = "HourJournal - Hourly Accountability & Progress Tracker"
$localShortcut.Save()
Write-Output "Local folder shortcut created at $projectDir\HourJournal.lnk"
