# PowerShell script to start the server
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath
.\venv\Scripts\Activate.ps1
python main.py

