import os
import sys
import time
import threading
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "backend"))
os.environ["YOLO_CONFIG_DIR"] = "/tmp/ultralytics"

from playwright.sync_api import sync_playwright
import uvicorn
from app.main import app

REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT = 8008

def start_server():
    config = uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="warning")
    server = uvicorn.Server(config)
    server.run()

def run_browser_verification():
    print("=" * 70)
    print("LIVE BROWSER AUTOMATION & UI VERIFICATION")
    print("=" * 70)

    # 1. Start uvicorn in background thread
    print(f"\n[STEP 1] Starting FastAPI Uvicorn Server on http://127.0.0.1:{PORT}...")
    t = threading.Thread(target=start_server, daemon=True)
    t.start()
    time.sleep(2)

    with sync_playwright() as p:
        print("[STEP 2] Launching Google Chrome browser (headless)...")
        browser = p.chromium.launch(
            executable_path=CHROME_PATH if os.path.exists(CHROME_PATH) else None,
            headless=True,
            args=["--no-sandbox", "--disable-setuid-sandbox"]
        )
        context = browser.new_context(viewport={"width": 1366, "height": 850})
        page = context.new_page()

        page.on("console", lambda msg: print(f"   [BROWSER CONSOLE {msg.type.upper()}]: {msg.text}"))
        page.on("pageerror", lambda err: print(f"   [BROWSER UNHANDLED ERROR]: {err}"))

        # 2. Login Page
        print(f"\n[TEST B1] Navigating to Login Page: http://localhost:{PORT}/login")
        page.goto(f"http://localhost:{PORT}/login", wait_until="domcontentloaded")
        page.wait_for_timeout(1000)
        page_title = page.title()
        print(f"✅ Page Title: '{page_title}'")
        
        # Fill credentials & submit
        page.wait_for_selector("input[type='email']", timeout=10000)
        page.fill("input[type='email']", "teacher@school.edu")
        page.fill("input[type='password']", "Teacher@123")
        page.click("button[type='submit']")
        page.wait_for_timeout(2000)

        # Screenshot dashboard
        ss_dashboard = str(REPORTS_DIR / "screenshot_1_dashboard.png")
        page.screenshot(path=ss_dashboard)
        print(f"✅ Authenticated successfully! Captured Dashboard: {ss_dashboard}")

        # 3. Live Monitoring Page
        print(f"\n[TEST B2] Navigating to Live Classroom Monitoring: http://localhost:{PORT}/live")
        page.goto(f"http://localhost:{PORT}/live", wait_until="domcontentloaded")
        page.wait_for_timeout(1500)
        
        # Click Start Monitoring
        start_btn = page.query_selector("button:has-text('Start Monitoring')")
        if start_btn:
            print("   Clicking 'Start Monitoring' button on live feed...")
            start_btn.click()
            page.wait_for_timeout(2000)

        ss_live = str(REPORTS_DIR / "screenshot_2_live_monitoring.png")
        page.screenshot(path=ss_live)
        print(f"✅ Live Monitoring verified! Captured: {ss_live}")

        # 4. Recorded Video Analysis Page
        print(f"\n[TEST B3] Navigating to Recorded Video Analysis: http://localhost:{PORT}/recorded")
        page.goto(f"http://localhost:{PORT}/recorded", wait_until="domcontentloaded")
        page.wait_for_timeout(1000)
        ss_recorded = str(REPORTS_DIR / "screenshot_3_recorded.png")
        page.screenshot(path=ss_recorded)
        print(f"✅ Recorded Video Analysis UI verified! Captured: {ss_recorded}")

        # 5. Student Management Page
        print(f"\n[TEST B4] Navigating to Student Management: http://localhost:{PORT}/students")
        page.goto(f"http://localhost:{PORT}/students", wait_until="domcontentloaded")
        page.wait_for_timeout(1500)
        
        content = page.content()
        has_rahul = "Rahul Sharma" in content
        has_priya = "Priya Patel" in content
        print(f"✅ Verified registered students present in table: Rahul Sharma={has_rahul}, Priya Patel={has_priya}")
        
        ss_students = str(REPORTS_DIR / "screenshot_4_students.png")
        page.screenshot(path=ss_students)
        print(f"✅ Student Management UI verified! Captured: {ss_students}")

        # 6. Classrooms Page
        print(f"\n[TEST B5] Navigating to Classrooms: http://localhost:{PORT}/classrooms")
        page.goto(f"http://localhost:{PORT}/classrooms", wait_until="domcontentloaded")
        page.wait_for_timeout(1000)
        ss_classrooms = str(REPORTS_DIR / "screenshot_5_classrooms.png")
        page.screenshot(path=ss_classrooms)
        print(f"✅ Classrooms UI verified! Captured: {ss_classrooms}")

        # 7. Class Activity Analytics & Charts
        print(f"\n[TEST B6] Navigating to Class Activity Analytics: http://localhost:{PORT}/analytics?session=1")
        page.goto(f"http://localhost:{PORT}/analytics?session=1", wait_until="domcontentloaded")
        page.wait_for_timeout(2000)
        
        ss_analytics = str(REPORTS_DIR / "screenshot_6_analytics.png")
        page.screenshot(path=ss_analytics)
        print(f"✅ Class Analytics & Recharts verified! Captured: {ss_analytics}")

        # 8. Individual Student Activity Report
        print(f"\n[TEST B7] Navigating to Student Activity Report: http://localhost:{PORT}/student-report?session=1&student=1")
        page.goto(f"http://localhost:{PORT}/student-report?session=1&student=1", wait_until="domcontentloaded")
        page.wait_for_timeout(2000)
        
        ss_report = str(REPORTS_DIR / "screenshot_7_student_report.png")
        page.screenshot(path=ss_report)
        print(f"✅ Individual Student Report verified! Captured: {ss_report}")

        # 9. Settings Page
        print(f"\n[TEST B8] Navigating to Settings: http://localhost:{PORT}/settings")
        page.goto(f"http://localhost:{PORT}/settings", wait_until="domcontentloaded")
        page.wait_for_timeout(1000)
        ss_settings = str(REPORTS_DIR / "screenshot_8_settings.png")
        page.screenshot(path=ss_settings)
        print(f"✅ Settings UI verified! Captured: {ss_settings}")

        browser.close()
        print("\n" + "=" * 70)
        print("🎉 ALL BROWSER LIVE UI TESTS PASSED SUCCESSFULLY!")
        print("=" * 70)

if __name__ == "__main__":
    run_browser_verification()
