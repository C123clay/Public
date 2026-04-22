# after_install.ps
Write-Host "Running after_install.ps1 script"
# Example: Configure the applicatio
# Add your commands to configure the application here
# Navigate to the application directory
Set-Location /home/botadmin/myapp


# Set up a virtual environment
python -m venv venv

# Activate the virtual environment
.\venv\Scripts\activate

# Install required Python packages
pip install --upgrade pip
pip install -r requirements.txt
