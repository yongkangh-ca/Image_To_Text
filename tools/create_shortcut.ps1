# Makes an "Image To Text" shortcut with the app icon, normally on the Desktop.
#
# Windows cannot give a .bat file its own icon. A shortcut can have one, so this
# shortcut simply opens "Start Image To Text.bat".
#
# Double-click "Create desktop shortcut.bat", or run:
#   powershell -NoProfile -ExecutionPolicy Bypass -File tools\create_shortcut.ps1
# Run it again after moving this folder. Works in Windows PowerShell 5.1.

param(
    # GetFolderPath finds the real Desktop, also when OneDrive has moved it
    [string]$ShortcutFolder = [Environment]::GetFolderPath('Desktop')
)

$ErrorActionPreference = 'Stop'

$ProjectFolder = Split-Path -Parent $PSScriptRoot
$StartFile = Join-Path $ProjectFolder 'Start Image To Text.bat'
$IconFile = Join-Path $ProjectFolder 'assets\app.ico'
$ShortcutPath = Join-Path $ShortcutFolder 'Image To Text.lnk'

if (-not (Test-Path -LiteralPath $IconFile)) {
    throw 'assets\app.ico is missing. Run: uv run python tools/make_icon.py assets/app.ico, then try again.'
}

$windowsShell = New-Object -ComObject WScript.Shell
$shortcut = $windowsShell.CreateShortcut($ShortcutPath)
$shortcut.TargetPath = $StartFile
$shortcut.WorkingDirectory = $ProjectFolder
# ",0" means the first picture in the icon file
$shortcut.IconLocation = $IconFile + ',0'
$shortcut.Description = 'Read the text in a picture, without internet'
$shortcut.Save()

Write-Host "Shortcut created: $ShortcutPath"
