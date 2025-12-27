import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from urllib.parse import urlparse
from PIL import Image
from io import BytesIO

CHROMEDRIVER_PATH = os.path.join(os.getcwd(), "chromedriver.exe")
FOUND_DIR = os.path.join(os.getcwd(), "found")

def download_image(img_url, save_path):
    try:
        response = requests.get(img_url, timeout=10)
        if response.status_code == 200:
            image = Image.open(BytesIO(response.content))
            image.save(save_path)
            print(f"✅ Saved: {save_path}")
        else:
            print(f"❌ Failed to download image: {img_url}")
    except Exception as e:
        print(f"❌ Error: {e}")

def process_image_google_lens(image_path, driver):
    driver.get("https://lens.google.com/upload")
    time.sleep(3)

    try:
        upload_input = driver.find_element(By.CSS_SELECTOR, "input[type='file']")
        upload_input.send_keys(image_path)
        print(f"🔍 Uploading: {os.path.basename(image_path)}")

        time.sleep(10)  # wait for results

        # Get image result URLs
        images = driver.find_elements(By.CSS_SELECTOR, "img.Q4LuWd")  # common class for result images
        img_urls = []

        for img in images[:5]:  # limit to top 5 similar images
            src = img.get_attribute("src")
            if src and src.startswith("http"):
                img_urls.append(src)

        # Save images
        if img_urls:
            base_name = os.path.splitext(os.path.basename(image_path))[0]
            for i, url in enumerate(img_urls):
                ext = os.path.splitext(urlparse(url).path)[-1]
                file_name = f"{base_name}_sim_{i+1}.jpg"
                save_path = os.path.join(FOUND_DIR, file_name)
                download_image(url, save_path)
        else:
            print("❌ No image results found.")

    except Exception as e:
        print(f"❌ Error processing {image_path}: {e}")
    print('-' * 50)

def main():
    folder_path = input("Enter full path to your image folder: ").strip('"')

    if not os.path.isdir(folder_path):
        print("❌ Invalid folder path.")
        return

    os.makedirs(FOUND_DIR, exist_ok=True)

    image_extensions = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp")
    image_files = [f for f in os.listdir(folder_path) if f.lower().endswith(image_extensions)]

    if not image_files:
        print("❌ No images found.")
        return

    service = Service(CHROMEDRIVER_PATH)
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(service=service, options=options)

    try:
        for image_file in image_files:
            img_path = os.path.join(folder_path, image_file)
            process_image_google_lens(img_path, driver)
    finally:
        driver.quit()
        print("✅ All done. Images saved in 'found/' folder.")

if __name__ == "__main__":
    main()
