# start_application.ps1
Write-Host "Running start_application.ps1 script"
# Example: Start the application
# Add your commands to start the application here
# Navigate to the application directory
cd C:\users\user\myapp

# Activate the virtual environment
.\venv\Scripts\activate

# Start the Django server
python manage.py runserver 0.0.0.0:8000
