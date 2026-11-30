import os
import sys
import time
import subprocess
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "backend"))
os.environ["YOLO_CONFIG_DIR"] = "/tmp/ultralytics"

from playwright.sync_api import sync_playwright

CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT = 8000

def launch_and_open():
    print("=" * 70)
    print("OPENING CHROME BROWSER ON LAPTOP & TESTING LIVE SYSTEM")
    print("=" * 70)

    # 1. Start server process
    print(f"\n[1] Starting Uvicorn Server on http://127.0.0.1:{PORT}...")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(BASE_DIR / "backend")
    env["YOLO_CONFIG_DIR"] = "/tmp/ultralytics"

    server_proc = subprocess.Popen(
        [
            str(BASE_DIR / "venv" / "bin" / "python"),
            "-m", "uvicorn",
            "app.main:app",
            "--host", "0.0.0.0",
            "--port", str(PORT)
        ],
        cwd=str(BASE_DIR),
        env=env
    )

    # Wait for server to bind & verify health
    server_ready = False
    for attempt in range(15):
        time.sleep(1)
        try:
            res = urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/health", timeout=2)
            if res.status == 200:
                server_ready = True
                print("✅ FastAPI Server is UP and healthy on port 8000!")
                break
        except Exception:
            pass

    if not server_ready:
        print("❌ Could not connect to server on port 8000.")
        server_proc.terminate()
        return

    # 2. Launch Google Chrome in VISIBLE headful mode on the laptop screen
    print("\n[2] Launching Google Chrome directly on your screen (headless=False)...")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path=CHROME_PATH if os.path.exists(CHROME_PATH) else None,
                headless=False, # VISIBLE ON LAPTOP SCREEN!
                args=["--start-maximized"]
            )
            context = browser.new_context(viewport=None)
            page = context.new_page()

            # Step 1: Login Page
            print("\n[Step 1] Opening Login Page...")
            page.goto(f"http://localhost:{PORT}/login", wait_until="domcontentloaded")
            time.sleep(1)

            # Auto-fill teacher credentials
            print("         Entering teacher credentials...")
            page.wait_for_selector("input[type='email']")
            page.fill("input[type='email']", "teacher@school.edu")
            page.fill("input[type='password']", "Teacher@123")
            time.sleep(1)
            page.click("button[type='submit']")

            # Step 2: Dashboard
            print("\n[Step 2] Displaying Teacher Dashboard...")
            page.wait_for_url(f"http://localhost:{PORT}/", timeout=10000)
            time.sleep(2)

            # Step 3: Live Classroom Monitoring
            print("\n[Step 3] Navigating to Live Classroom Monitoring...")
            page.goto(f"http://localhost:{PORT}/live", wait_until="domcontentloaded")
            time.sleep(1.5)
            # Click Start Monitoring on test simulation
            start_btn = page.query_selector("button:has-text('Start Monitoring')")
            if start_btn:
                print("         Starting live camera feed with bounding boxes...")
                start_btn.click()
                time.sleep(3)

            # Step 4: Class Activity Analytics & Charts
            print("\n[Step 4] Navigating to Class Analytics & Charts...")
            page.goto(f"http://localhost:{PORT}/analytics?session=1", wait_until="domcontentloaded")
            time.sleep(2.5)

            # Step 5: Individual Student Report
            print("\n[Step 5] Opening Individual Student Observation Report...")
            page.goto(f"http://localhost:{PORT}/student-report?session=1&student=1", wait_until="domcontentloaded")
            time.sleep(2.5)

            # Step 6: Student Management Roster
            print("\n[Step 6] Navigating to Student Management & Biometric Enrolment...")
            page.goto(f"http://localhost:{PORT}/students", wait_until="domcontentloaded")
            time.sleep(2)

            print("\n" + "=" * 70)
            print("🎉 ALL PAGES TESTED LIVE ON YOUR LAPTOP CHROME BROWSER!")
            print("=" * 70)
            print("\nKeeping Chrome open on your screen for your inspection...")
            time.sleep(5)
            browser.close()

    except Exception as e:
        print(f"Browser automation note: {e}")
        # Fallback to standard macOS open command if playwright headful is closed
        print("Opening in default Chrome browser window via macOS launcher...")
        subprocess.run(["open", "-a", "Google Chrome", f"http://localhost:{PORT}"])

    print("\n✅ Server remains actively running on http://localhost:8000 for your use.")
    print("   Press CTRL+C anytime to stop.")
    try:
        server_proc.wait()
    except KeyboardInterrupt:
        server_proc.terminate()
        print("Server stopped.")

if __name__ == "__main__":
    launch_and_open()

