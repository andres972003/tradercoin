"""
Script to run the Streamlit frontend.
"""
import subprocess
import sys
import os
from pathlib import Path

if __name__ == "__main__":
    # Get the directory where this script is located
    script_dir = Path(__file__).parent.absolute()
    
    # Set PYTHONPATH to include the trader directory
    env = os.environ.copy()
    if 'PYTHONPATH' in env:
        env['PYTHONPATH'] = str(script_dir) + os.pathsep + env['PYTHONPATH']
    else:
        env['PYTHONPATH'] = str(script_dir)
    
    # Change to the script directory to ensure correct imports
    subprocess.run([
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(script_dir / "frontend" / "app.py"),
        "--server.port=8501"
    ], cwd=str(script_dir), env=env)

