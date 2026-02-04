import subprocess
import sys
import os


def start_app():
    # Finder den absolutte sti til denne fil (run.py)
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # Da app.py ligger i ui/app.py i forhold til run.py
    app_path = os.path.join(current_dir, "ui", "app.py")

    if not os.path.exists(app_path):
        print(f"❌ FEJL: Kunne ikke finde app.py på stien: {app_path}")
        return

    print(f"🚀 Starter Streamlit fra: {app_path}")

    try:
        # Kører streamlit
        subprocess.run([sys.executable, "-m", "streamlit", "run", app_path], check=True)
    except KeyboardInterrupt:
        print("\nAppen er lukket.")
    except Exception as e:
        print(f"Fejl ved opstart: {e}")


if __name__ == "__main__":
    start_app()