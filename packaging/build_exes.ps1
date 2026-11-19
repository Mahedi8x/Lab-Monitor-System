<#
.SYNOPSIS
    Rebuilds minimal-size standalone Windows executables for HSTU Lab Monitor:
      - dist\HSTU_Lab_Client.exe
      - dist\HSTU_Lab_Server.exe
#>

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

$VenvDir = Join-Path $env:TEMP "lab_exe_venv"
$UpxDir = Join-Path $env:TEMP "upx_tool"

# 1. Create/reuse clean minimal build venv (avoids pulling unrelated global packages)
if (-not (Test-Path (Join-Path $VenvDir "Scripts\pyinstaller.exe"))) {
    Write-Host "[1/4] Creating clean minimal build venv at $VenvDir ..." -ForegroundColor Cyan
    if (Get-Command uv -ErrorAction SilentlyContinue) {
        uv venv $VenvDir --python python
        uv pip install --python (Join-Path $VenvDir "Scripts\python.exe") pyinstaller PyQt6 psutil mysql-connector-python
    } else {
        python -m venv $VenvDir
        & (Join-Path $VenvDir "Scripts\pip.exe") install --upgrade pyinstaller PyQt6 psutil mysql-connector-python
    }
}

# 2. Locate optional UPX compressor for extra size reduction
$UpxArgs = @()
$UpxExe = Get-ChildItem -Path $UpxDir -Recurse -Filter "upx.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
if ($UpxExe) {
    $UpxArgs = @("--upx-dir", $UpxExe.DirectoryName)
}

$Pyi = Join-Path $VenvDir "Scripts\pyinstaller.exe"

# Stop any running instances so output EXEs are not file-locked
Get-Process -Name "HSTU_Lab_Client", "HSTU_Lab_Server" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 500

# 3. Build Client EXE
Write-Host "[2/4] Building dist\HSTU_Lab_Client.exe ..." -ForegroundColor Cyan
& $Pyi --clean --noconfirm @UpxArgs "packaging\HSTU_Lab_Client.spec"
if ($LASTEXITCODE -ne 0) { throw "Client EXE build failed with exit code $LASTEXITCODE" }

# 4. Build Server EXE
Write-Host "[3/4] Building dist\HSTU_Lab_Server.exe ..." -ForegroundColor Cyan
& $Pyi --clean --noconfirm @UpxArgs "packaging\HSTU_Lab_Server.spec"
if ($LASTEXITCODE -ne 0) { throw "Server EXE build failed with exit code $LASTEXITCODE" }

# Clean intermediate build folder
if (Test-Path "build") {
    Remove-Item -Recurse -Force "build"
}

Write-Host "[4/4] Done! Built executables:" -ForegroundColor Green
Get-Item "dist\*.exe" | Select-Object Name, @{Name="SizeMB";Expression={[math]::Round($_.Length / 1MB, 2)}}, FullName | Format-Table -AutoSize
