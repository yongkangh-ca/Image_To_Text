# Makes an "Image To Text" shortcut with the app icon, normally on the Desktop.
#
# Windows cannot give a .bat file its own icon. A shortcut can have one, so this
# shortcut starts the app. It uses pythonw.exe, which shows no black console window.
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
$PythonWindowedExe = Join-Path $ProjectFolder '.venv\Scripts\pythonw.exe'
$MainScript = Join-Path $ProjectFolder 'app.py'
$IconFile = Join-Path $ProjectFolder 'assets\image-to-text-white.ico'
$ShortcutPath = Join-Path $ShortcutFolder 'Image To Text.lnk'

if (-not (Test-Path -LiteralPath $PythonWindowedExe)) {
    throw 'The app is not set up yet. Double-click "Start Image To Text.bat" once, then try again.'
}
if (-not (Test-Path -LiteralPath $IconFile)) {
    throw 'assets\image-to-text-white.ico is missing. Run: uv run python tools/make_icon.py assets/image-to-text-white.ico, then try again.'
}

$windowsShell = New-Object -ComObject WScript.Shell
$shortcut = $windowsShell.CreateShortcut($ShortcutPath)
$shortcut.TargetPath = $PythonWindowedExe
# Quotes keep the path in one piece when a folder name has spaces
$shortcut.Arguments = '"' + $MainScript + '"'
$shortcut.WorkingDirectory = $ProjectFolder
# ",0" means the first picture in the icon file
$shortcut.IconLocation = $IconFile + ',0'
$shortcut.Description = 'Read the text in a picture, without internet'
$shortcut.Save()

# Windows remembers old icons. This tells the Desktop to draw the shortcut again.
Add-Type -Namespace ImageToText -Name Shell -MemberDefinition @'
[DllImport("shell32.dll", CharSet = CharSet.Unicode)]
public static extern void SHChangeNotify(int whatChanged, uint textKind, string path, IntPtr unused);
'@
$ItemWasUpdated = 0x2000
$PathAsUnicodeText = 0x0005
[ImageToText.Shell]::SHChangeNotify($ItemWasUpdated, $PathAsUnicodeText, $ShortcutPath, [IntPtr]::Zero)

Write-Host "Shortcut created: $ShortcutPath"
