from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options as ChromeOptions
import requests
import os
import time
from collections import Counter
from deep_translator import GoogleTranslator


BROWSERSTACK_USERNAME = "shravaniappasury_K1DULP"
BROWSERSTACK_ACCESS_KEY = "QXSVmaqMhz2UWQDwsMzo"


browsers = [
    {"browserName": "Chrome", "os": "Windows", "osVersion": "11", "sessionName": "ElPais Chrome Win11"},
    {"browserName": "Firefox", "os": "Windows", "osVersion": "10", "sessionName": "ElPais Firefox Win10"},
    {"browserName": "Edge", "os": "Windows", "osVersion": "11", "sessionName": "ElPais Edge Win11"},
    {"browserName": "Safari", "os": "OS X", "osVersion": "Monterey", "sessionName": "ElPais Safari Mac"},
    {"browserName": "Chrome", "os": "OS X", "osVersion": "Ventura", "sessionName": "ElPais Chrome Mac"}
]


def run_scraper(browser):
    print(f"\n=== Starting Browser: {browser['browserName']} ===", flush=True)

    options = ChromeOptions()  
    options.set_capability("browserName", browser["browserName"])
    options.set_capability("browserVersion", "latest")
    options.set_capability("bstack:options", {
        "os": browser["os"],
        "osVersion": browser["osVersion"],
        "sessionName": browser["sessionName"]
    })

    driver = webdriver.Remote(
        command_executor=f"https://{BROWSERSTACK_USERNAME}:{BROWSERSTACK_ACCESS_KEY}@hub.browserstack.com/wd/hub",
        options=options
    )

    driver.get("https://elpais.com/opinion/")
    time.sleep(5)

    try:
        cookie_button = driver.find_element(By.XPATH, "//button[contains(., 'Aceptar')]")
        cookie_button.click()
        time.sleep(2)
    except:
        pass

    os.makedirs("images", exist_ok=True)

    articles = driver.find_elements(By.CSS_SELECTOR, "article")[:5]
    article_links = [a.find_element(By.TAG_NAME, "a").get_attribute("href") for a in articles]

    translated_titles = []

    for i, link in enumerate(article_links):
        driver.get(link)
        time.sleep(4)

        
        try:
            title = driver.find_element(By.CSS_SELECTOR, 'meta[property="og:title"]').get_attribute("content")
        except:
            try:
                title = driver.find_element(By.CSS_SELECTOR, 'article h1').text
            except:
                title = "No title found"

        print(f"\n--- Article {i+1} ---", flush=True)
        print("Title (Spanish):", title, flush=True)

        
        try:
            translated = GoogleTranslator(source='es', target='en').translate(title)
        except:
            translated = title
        print("Title (English):", translated, flush=True)
        translated_titles.append(translated)

        
        paragraphs = driver.find_elements(By.CSS_SELECTOR, "p")
        print("\nContent Preview:", flush=True)
        count = 0
        for p in paragraphs:
            text = p.text.strip()
            if text:
                print("-", text, flush=True)
                count += 1
            if count == 3:
                break

        
        try:
            img = driver.find_element(By.TAG_NAME, "img")
            img_url = img.get_attribute("src")
            img_data = requests.get(img_url, timeout=10).content
            img_path = f"images/article_{i+1}_{browser['browserName']}.jpg"
            with open(img_path, "wb") as f:
                f.write(img_data)
            print("Image saved:", img_path, flush=True)
        except:
            print("No image found", flush=True)

    
    all_words = []
    for t in translated_titles:
        words = t.lower().replace(',', '').replace('.', '').split()
        all_words.extend(words)

    word_counts = Counter(all_words)
    print(f"\nRepeated words (more than twice) | {browser['browserName']}:", flush=True)
    for word, count in word_counts.items():
        if count > 2:
            print(f"{word}: {count}", flush=True)

    try:
        driver.quit()
    except:
        pass

    print(f"\n Scraping complete on {browser['browserName']}!\n", flush=True)


if __name__ == "__main__":
    print("Starting BrowserStack scraping script...\n", flush=True)
    for b in browsers:
        run_scraper(b)
    print("\nAll browser sessions completed!", flush=True)
