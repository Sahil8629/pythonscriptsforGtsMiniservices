import pyautogui
import time
import random

def move_mouse_random():
    x = random.randint(-40, 40)
    y = random.randint(-40, 40)
    pyautogui.moveRel(x, y, duration=0.2)

def alt_tab_multi(times):
    # Hold ALT first
    pyautogui.keyDown("alt")
    # Press TAB multiple times
    for _ in range(times):
        pyautogui.press("tab")
        time.sleep(0.1)
    # Release ALT
    pyautogui.keyUp("alt")

print("Automation started... (CTRL + C to stop)")

last_mouse_move = time.time()
last_alt_tab = time.time()

# Start with 3 tabs, then alternate between 3 and 5
tab_cycle = 3

while True:
    now = time.time()

    # Move mouse every 4 seconds
    if now - last_mouse_move >= 4:
        move_mouse_random()
        last_mouse_move = now

    # Alt+Tab (3 then 5 then 3 then 5...)
    if now - last_alt_tab >= 20:
        alt_tab_multi(tab_cycle)
        last_alt_tab = now

        # Switch cycle 3 → 5 → 3 → 5 ...
        tab_cycle = 5 if tab_cycle == 3 else 3

    time.sleep(0.1)
