from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from urllib.parse import urljoin
import requests
import time
import os

def download_all_pdfs(page_url, output_folder="downloads"):
    os.makedirs(output_folder, exist_ok=True)

    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")

    # IMPORTANT: Use your Chrome profile to avoid login/CAPTCHA
    options.add_argument(r"user-data-dir=C:\Users\GTS\AppData\Local\Google\Chrome\User Data")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    driver.get(page_url)
    time.sleep(3)

    # CLICK THE DROPDOWN BUTTON (required)
    try:
        dropdown_button = driver.find_element(By.CSS_SELECTOR, "a.dropdown-toggle")
        dropdown_button.click()
        time.sleep(2)
    except:
        print("❌ Could not open dropdown - check selector")
        driver.quit()
        return

    # NOW GET ALL PDF LINKS
    pdf_elements = driver.find_elements(By.CSS_SELECTOR, 'a.dropdown-item.f')

    print(f"Found {len(pdf_elements)} PDF links.\n")

    for elem in pdf_elements:
        href = elem.get_attribute("href")

        if not href.lower().endswith(".pdf"):
            continue

        pdf_url = urljoin(page_url, href)
        pdf_name = pdf_url.split("/")[-1]
        save_path = os.path.join(output_folder, pdf_name)

        print(f"📄 Downloading: {pdf_name}")

        try:
            file = requests.get(pdf_url)
            with open(save_path, "wb") as f:
                f.write(file.content)

            print(f"   ✔ Saved: {save_path}")

        except Exception as e:
            print(f"   ❌ Error downloading file: {e}")

    driver.quit()
    print("\n🎉 All PDFs downloaded successfully!")


# -----------------------------
# Run
# -----------------------------
if __name__ == "__main__":
    page = input("Enter page URL: ")
    download_all_pdfs(page)
