# ==============================================================================
# Pak9een TVBox Windows Kiosk Installer & Deployer
# Target: Windows 10 / 11 (GMKTEC NucBox KB1 - Intel Celeron J4125)
# ==============================================================================

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " Memulakan Pemasangan Pak9een TVBox (Windows Edition)" -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Cyan

$KodiAppdata = "$env:APPDATA\Kodi"
$KodiProgramFiles = "$env:ProgramFiles\Kodi\kodi.exe"
$SourceDir = Split-Path -Parent $PSScriptRoot

# Jika dijalankan secara standalone/one-liner dari web:
if (-not (Test-Path "$SourceDir\addons\skin.pak9een")) {
    Write-Host "[*] Memuat turun pakej ekosistem Pak9een dari GitHub..." -ForegroundColor Yellow
    $ZipUrl = "https://github.com/besideofme000-cmd/pak9een-repo/archive/refs/heads/main.zip"
    $ZipPath = "$env:TEMP\pak9een-main.zip"
    $ExtractPath = "$env:TEMP\pak9een-extracted"
    
    Invoke-WebRequest -Uri $ZipUrl -OutFile $ZipPath -UseBasicParsing
    Expand-Archive -Path $ZipPath -DestinationPath $ExtractPath -Force
    $SourceDir = "$ExtractPath\pak9een-repo-main"
    Write-Host "[V] Pakej berjaya dimuat turun!" -ForegroundColor Green
}

# 1. Semak & Pasang Kodi v21 Omega (64-bit)
if (-not (Test-Path $KodiProgramFiles)) {
    Write-Host "[*] Kodi belum dipasang. Memuat turun Kodi v21.2 Omega (x64)..." -ForegroundColor Yellow
    $KodiInstallerUrl = "https://mirrors.kodi.tv/releases/windows/win64/kodi-21.2-Omega-x64.exe"
    $InstallerPath = "$env:TEMP\kodi-installer.exe"
    
    Invoke-WebRequest -Uri $KodiInstallerUrl -OutFile $InstallerPath -UseBasicParsing
    Write-Host "[*] Memasang Kodi secara senyap (Silent Install)..." -ForegroundColor Yellow
    Start-Process -FilePath $InstallerPath -ArgumentList "/S" -Wait
    Remove-Item $InstallerPath -Force
    Write-Host "[V] Pemasangan Kodi selesai!" -ForegroundColor Green
} else {
    Write-Host "[V] Kodi sedia ada dikesan: $KodiProgramFiles" -ForegroundColor Green
}

# 2. Hentikan Kodi jika sedang berjalan
Get-Process -Name "kodi*" -ErrorAction SilentlyContinue | Stop-Process -Force

# 3. Cipta direktori sasaran dalam AppData
New-Item -ItemType Directory -Path "$KodiAppdata\addons\skin.pak9een" -Force | Out-Null
New-Item -ItemType Directory -Path "$KodiAppdata\addons\repository.pak9een" -Force | Out-Null
New-Item -ItemType Directory -Path "$KodiAppdata\userdata" -Force | Out-Null

# 4. Salin Skin Pak9een & Ikon 3D Neon
Write-Host "[*] Menyuntik Custom Skin Pak9een & Ikon 3D Neon..." -ForegroundColor Yellow
Copy-Item -Path "$SourceDir\addons\skin.pak9een\*" -Destination "$KodiAppdata\addons\skin.pak9een" -Recurse -Force

# 5. Salin Repositori Pak9een
Write-Host "[*] Menyuntik Repositori Rasmi repository.pak9een..." -ForegroundColor Yellow
Copy-Item -Path "$SourceDir\repo\repository.pak9een\*" -Destination "$KodiAppdata\addons\repository.pak9een" -Recurse -Force

# 6. Salin Konfigurasi Userdata (PVR, AdvancedSettings, Keymaps, Playlists)
Write-Host "[*] Menyuntik Konfigurasi Siaran TV (M3U & EPG) & Enjin Sarikata..." -ForegroundColor Yellow
Copy-Item -Path "$SourceDir\kodi_profile\userdata\*" -Destination "$KodiAppdata\userdata" -Recurse -Force

# 7. Aktifkan Kodi Autostart (Startup Folder)
$StartupShortcut = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\Pak9eenTVBox.lnk"
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($StartupShortcut)
$Shortcut.TargetPath = $KodiProgramFiles
$Shortcut.Arguments = "-fs" # Fullscreen mode
$Shortcut.WindowStyle = 3  # Maximized
$Shortcut.Save()
Write-Host "[V] Mod TVBox Autostart berjaya diaktifkan!" -ForegroundColor Green

Write-Host "`n==========================================================" -ForegroundColor Cyan
Write-Host " Pemasangan Pak9een TVBox Selesai!" -ForegroundColor Green
Write-Host " Sila buka Kodi untuk melihat antaramuka Pak9een TVBox." -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
