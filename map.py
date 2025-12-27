import os
import time
import pandas as pd
import pyautogui
import pygetwindow as gw
import subprocess
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

# ===== CONFIG =====
CHROMEDRIVER_PATH = r"C:\Users\GTS\Downloads\chromedriver-win64\chromedriver-win64\chromedriver.exe"
OBS_PATH = r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\OBS Studio.lnk"
SCREEN_RECORD_DURATION = 20
OBS_HOTKEY = "f9"
MAP_MOVE_DELAY = 0.5

def sanitize_filename(name):
    return "".join(c for c in name if c.isalnum() or c in (" ", "_", "-")).rstrip()

def launch_obs():
    """Launch OBS Studio"""
    try:
        subprocess.Popen(['start', '', OBS_PATH], shell=True)
        print("🎥 Launching OBS Studio...")
        time.sleep(8)  # give OBS time to load
    except Exception as e:
        print(f"❌ Could not start OBS: {e}")

def set_obs_output_path(output_folder):
    """
    Simulate keystrokes to set OBS output path.
    Works by navigating OBS settings UI.
    """
    print(f"⚙️ Setting OBS output folder to: {output_folder}")
    pyautogui.hotkey("alt", "f")  # open File menu
    time.sleep(1)
    pyautogui.press("s")  # go to Settings
    time.sleep(2)
    pyautogui.press("down", presses=3, interval=0.5)  # navigate to "Output"
    pyautogui.press("tab", presses=5, interval=0.3)   # navigate to Recording path
    pyautogui.hotkey("ctrl", "a")
    pyautogui.typewrite(output_folder)
    pyautogui.press("enter")  # apply
    time.sleep(1)
    print("✅ OBS output path updated!")

def open_google_maps(url):
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    driver = webdriver.Chrome(service=Service(CHROMEDRIVER_PATH), options=options)
    driver.get(url)
    return driver

def start_obs_recording():
    pyautogui.press(OBS_HOTKEY)
    time.sleep(1)

def stop_obs_recording():
    pyautogui.press(OBS_HOTKEY)
    time.sleep(1)

def simulate_map_movement(duration=SCREEN_RECORD_DURATION):
    """Simulate moving the map view"""
    print("🗺️ Simulating map movement...")
    start_time = time.time()
    while time.time() - start_time < duration:
        pyautogui.press("right")
        time.sleep(MAP_MOVE_DELAY)
        pyautogui.press("down")
        time.sleep(MAP_MOVE_DELAY)
        pyautogui.press("left")
        time.sleep(MAP_MOVE_DELAY)
        pyautogui.press("up")
        time.sleep(MAP_MOVE_DELAY)

def main():
    launch_obs()

    csv_file = input("📂 CSV file path: ").strip('"')
    final_output_folder = input("📂 Output folder for saved videos: ").strip('"')
    os.makedirs(final_output_folder, exist_ok=True)

    # Update OBS recording folder
    set_obs_output_path(final_output_folder)

    try:
        df = pd.read_csv(csv_file)
    except:
        print("❌ Failed to read CSV")
        return

    if not {"URL", "Code"}.issubset(df.columns):
        print("❌ CSV must have columns: 'URL' and 'Code'")
        return

    for _, row in df.iterrows():
        url = row["URL"].strip()
        name = sanitize_filename(str(row["Code"]).strip())

        driver = open_google_maps(url)
        time.sleep(5)  # wait for map to load

        # Focus Chrome window
        chrome_windows = [w for w in gw.getWindowsWithTitle("Google Chrome") if not w.isActive]
        if chrome_windows:
            chrome_windows[0].activate()
            time.sleep(1)

        # Start recording
        start_obs_recording()
        simulate_map_movement(duration=SCREEN_RECORD_DURATION)
        stop_obs_recording()

        print(f"✅ Finished recording for {name}")
        driver.quit()

    print("\n🎉 All tours recorded and saved in:", final_output_folder)

if __name__ == "__main__":
    main()
