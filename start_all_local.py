"""
Lanceur unifié des 4 microservices AgriSense en mode local (Sans Docker).
Démarre :
  1. processing-service (FastAPI -> http://127.0.0.1:8002)
  2. collection-service (FastAPI -> http://127.0.0.1:8001)
  3. simulator          (Python  -> envoie vers 8001 toutes les 4s)
  4. dashboard          (Streamlit -> http://127.0.0.1:8501)
Et ouvre automatiquement le navigateur dès que le port 8501 répond.
"""
import os
import sys
import time
import socket
import webbrowser
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
PYTHON_EXE = sys.executable

RUNTIME_DIR = Path("E:/AgriSense_Runtime") if Path("E:/").exists() else (ROOT / ".runtime")
(RUNTIME_DIR / "db").mkdir(parents=True, exist_ok=True)
(RUNTIME_DIR / "temp").mkdir(parents=True, exist_ok=True)

DB_PATH = (RUNTIME_DIR / "db" / "agrisense_local.db").as_posix()

env = os.environ.copy()
env["DATABASE_URL"] = f"sqlite:///{DB_PATH}"
env["COLLECTION_SERVICE_URL"] = "http://127.0.0.1:8001"
env["PROCESSING_SERVICE_URL"] = "http://127.0.0.1:8002"
env["THRESHOLD_TEMPERATURE_MAX"] = "35.0"
env["THRESHOLD_SOIL_HUMIDITY_MIN"] = "25.0"
env["THRESHOLD_AIR_HUMIDITY_MIN"] = "30.0"
env["SIMULATION_INTERVAL_SECONDS"] = "4"
env["SIMULATION_ANOMALY_PROBABILITY"] = "0.25"
env["TEMP"] = str(RUNTIME_DIR / "temp")
env["TMP"] = str(RUNTIME_DIR / "temp")


def is_port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def main():
    procs = []
    try:
        if not is_port_open(8002):
            print("[1/4] Démarrage de processing-service sur http://127.0.0.1:8002 ...")
            procs.append(
                subprocess.Popen(
                    [PYTHON_EXE, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8002"],
                    cwd=str(ROOT / "processing-service"),
                    env=env,
                )
            )
            time.sleep(2)

        if not is_port_open(8001):
            print("[2/4] Démarrage de collection-service sur http://127.0.0.1:8001 ...")
            procs.append(
                subprocess.Popen(
                    [PYTHON_EXE, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8001"],
                    cwd=str(ROOT / "collection-service"),
                    env=env,
                )
            )
            time.sleep(2)

        print("[3/4] Démarrage du simulateur IoT ...")
        procs.append(
            subprocess.Popen(
                [PYTHON_EXE, "-u", "-m", "app.main"],
                cwd=str(ROOT / "simulator"),
                env=env,
            )
        )

        if not is_port_open(8501):
            print("[4/4] Démarrage du dashboard Streamlit sur http://127.0.0.1:8501 ...")
            procs.append(
                subprocess.Popen(
                    [
                        PYTHON_EXE,
                        "-m",
                        "streamlit",
                        "run",
                        "app.py",
                        "--server.port=8501",
                        "--server.address=127.0.0.1",
                        "--server.headless=true",
                        "--browser.gatherUsageStats=false",
                    ],
                    cwd=str(ROOT / "dashboard"),
                    env=env,
                )
            )

        # Attendre que le port 8501 soit effectivement ouvert puis ouvrir le navigateur
        for _ in range(30):
            if is_port_open(8501):
                break
            time.sleep(0.5)

        print("\n============================================================")
        print("Tous les services AgriSense sont en ligne !")
        print(" -> Tableau de bord : http://127.0.0.1:8501")
        print(" -> API Collecte    : http://127.0.0.1:8001/docs")
        print(" -> API Traitement  : http://127.0.0.1:8002/docs")
        print("============================================================\n")

        try:
            webbrowser.open("http://127.0.0.1:8501")
        except Exception:
            pass

        while True:
            time.sleep(5)
    except KeyboardInterrupt:
        for p in procs:
            p.terminate()


if __name__ == "__main__":
    main()
