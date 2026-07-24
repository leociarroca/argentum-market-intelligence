import subprocess
import sys
import webbrowser
import time

def main():
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    process = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py"])
    time.sleep(4)
    webbrowser.open("http://localhost:8501")
    process.wait()

if __name__ == "__main__":
    main()
