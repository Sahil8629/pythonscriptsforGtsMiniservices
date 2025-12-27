import pyautogui
import time
import random

def move_mouse_random():
    x = random.randint(-40, 40)
    y = random.randint(-40, 40)
    pyautogui.moveRel(x, y, duration=0.2)

def ctrl_tab_once():
    pyautogui.keyDown("ctrl")
    pyautogui.press("tab")
    pyautogui.keyUp("ctrl")

print("Automation started... (CTRL + C to stop)")

last_mouse_move = time.time()
last_ctrl_tab = time.time()

while True:
    now = time.time()

    # Move mouse every 30 seconds
    if now - last_mouse_move >= 30:
        move_mouse_random()
        last_mouse_move = now

    # Press CTRL + TAB every 40 seconds
    if now - last_ctrl_tab >= 40:
        ctrl_tab_once()
        last_ctrl_tab = now

    time.sleep(0.1)
