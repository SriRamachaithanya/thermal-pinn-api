# Quick Start Guide - Flask Server Commands

## ✅ START SERVER

### Method 1: PowerShell (Recommended)
```powershell
cd E:\Thermal-project
venv\Scripts\activate
python app.py
```

### Method 2: Run Batch File in PowerShell
```powershell
cmd /c start_server.bat
```

### Method 3: Double-Click Batch File
- Open File Explorer → Navigate to `E:\Thermal-project`
- Double-click `start_server.bat`

### Method 4: Use PowerShell Script
```powershell
.\start_server.ps1
```

---

## 🛑 STOP SERVER

### Method 1: PowerShell Command (Easiest)
```powershell
# Find and kill process on port 5000
$process = Get-NetTCPConnection -LocalPort 5000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($process) { Stop-Process -Id $process -Force; Write-Host "Server stopped" } else { Write-Host "No server running" }
```

### Method 2: One-Line PowerShell
```powershell
Get-NetTCPConnection -LocalPort 5000 -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

### Method 3: Run Batch File in PowerShell
```powershell
cmd /c stop_server.bat
```

### Method 4: Use PowerShell Script
```powershell
.\stop_server.ps1
```

### Method 5: If Server is Running in Foreground
- Press `Ctrl + C` in the terminal window

### Method 6: Task Manager
- Press `Ctrl + Shift + Esc`
- Find `python.exe` → Right-click → End Task

---

## 📋 Quick Reference Table

| Action | PowerShell Command |
|--------|-------------------|
| **Start** | `venv\Scripts\activate; python app.py` |
| **Stop** | `Get-NetTCPConnection -LocalPort 5000 \| ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }` |
| **Check Status** | `Get-NetTCPConnection -LocalPort 5000` |
| **Test API** | Open Postman: `GET http://localhost:5000/` |

---

## ⚠️ Important Notes

1. **PowerShell doesn't run `.bat` files directly** - Use `cmd /c` prefix or use `.ps1` scripts
2. **Always activate venv first** - Look for `(venv)` in your prompt
3. **Server runs on** - `http://localhost:5000`
4. **Press Ctrl+C** to stop if running in foreground

---

## 🔍 Verify Server is Running

```powershell
# Check if port 5000 is in use
Get-NetTCPConnection -LocalPort 5000

# Or test in browser/Postman
# GET http://localhost:5000/
```
