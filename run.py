# Run from the project folder:  python run.py
# First run creates .venv and installs Flask. The site is at http://localhost:8000
import os
import subprocess
import venv

if os.name == "nt":
    python = os.path.join(".venv", "Scripts", "python.exe")
else:
    python = os.path.join(".venv", "bin", "python")

if not os.path.exists(".venv"):
    print("Setting up .venv...")
    venv.create(".venv", with_pip=True)
    subprocess.run([python, "-m", "pip", "install", "-r", "requirements.txt"], check=True)

try:
    subprocess.run([python, "-m", "flask", "--app", "app", "run", "--port", "8000"])
except KeyboardInterrupt:
    pass
