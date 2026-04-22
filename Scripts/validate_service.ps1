# validate_service.ps1
Write-Host "Running validate_service.ps1 script"
# Example: Check if the service is running
# Add your commands to validate the service here
# Check if the application is responding on the expected port
$response = Invoke-WebRequest -Uri http://localhost:8000 -UseBasicParsing
if ($response.StatusCode -ne 200) {
    Write-Error "Validation failed. Application is not responding correctly."
    exit 1
}
