Write-Host "Running before_install.ps1 script..."

# Stop the running application (if any)
Write-Host "Stopping any running Python applications..."
try {
    taskkill /F /IM python.exe /T
} catch {
    Write-Host "No running Python processes found, or taskkill failed."
}

# Remove any old app files if necessary
Write-Host "Removing old application files..."
try {
    if (Test-Path -Path "C:\users\user\myapp\") {
        Remove-Item -Recurse -Force "C:\users\user\myapp\*"
        Write-Host "Old files successfully removed."
    } else {
        Write-Host "Application directory not found; skipping file removal."
    }
} catch {
    Write-Host "Error removing old files: $_"
}

Write-Host "before_install.ps1 script completed."


