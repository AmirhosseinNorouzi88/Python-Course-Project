import os
import requests
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright

CAR_MODELS = {
    "206": "206",
    "207": "207",
    "peugeot_405": "پژو 405",
    "pride": "پراید"
}

BASE_URL = "https://divar.ir/s/tehran/vehicles"


def create_folder(folder_name):
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)


def download_image(url, path):
    try:
        response = requests.get(url, timeout=10)
        with open(path, "wb") as f:
            f.write(response.content)
        print("Downloaded:", path)
    except:
        print("Failed:", url)


def scrape_model(model_name, search_keyword):
    create_folder(f"images/{model_name}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        search_url = f"https://divar.ir/s/tehran?q={search_keyword}"
        page.goto(search_url)
        page.wait_for_load_state("networkidle")

        ads = page.query_selector_all("article")

        image_links = []

        for ad in ads:
            img = ad.query_selector("img")
            if img:
                src = img.get_attribute("src")
                if src and "http" in src:
                    image_links.append(src)

            if len(image_links) >= 10:
                break

        browser.close()

    for i, img_url in enumerate(image_links):
        file_path = f"images/{model_name}/{model_name}_{i+1}.jpg"
        download_image(img_url, file_path)


def main():
    create_folder("images")

    with ThreadPoolExecutor(max_workers=4) as executor:
        for model_name, keyword in CAR_MODELS.items():
            executor.submit(scrape_model, model_name, keyword)


if __name__ == "__main__":
    main()