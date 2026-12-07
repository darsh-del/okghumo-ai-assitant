import os
import subprocess
import sys

for line in open(os.path.join(os.path.dirname(__file__), ".env")):
    line = line.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    k, v = line.split("=", 1)
    os.environ[k] = v

subprocess.run([sys.executable, "-m", "uvicorn", "app.main:app", "--port", "8000"], cwd=os.path.dirname(__file__))
