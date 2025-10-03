import time

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Настройки Chrome
options = Options()
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option("useAutomationExtension", False)
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--no-sandbox")
options.add_argument("--disable-infobars")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-browser-side-navigation")
options.add_argument("--disable-gpu")
# options.add_argument("--headless=new")

driver = webdriver.Chrome(service=Service("./chromedriver.exe"), options=options)
driver.maximize_window()

# Список кошельков
with open("wallets.txt", "r") as f:
    keys = [row.strip() for row in f if row.strip()]

total = 0

for i, address in enumerate(keys, start=1):
    try:
        driver.get(f"https://debank.com/profile/{address}")

        # Ждём, пока баланс изменится (не равен "$0")
        WebDriverWait(driver, 25).until(
            lambda d: d.find_element(By.CSS_SELECTOR, "div[class*='HeaderInfo_totalAssetInner']").text.strip() != "$0"
        )

        time.sleep(8)

        # Берём текст элемента
        raw_text = driver.find_element(By.CSS_SELECTOR, "div[class*='HeaderInfo_totalAssetInner']").text
        value_text = raw_text.split("\n")[0]  # только сумма

        # Число
        clean_value = float(value_text.replace("$", "").replace(",", ""))
        total += clean_value

        # Печатаем
        print(f"[{i}] {address} → {clean_value}")

        # Записываем сразу в файл
        with open("results.txt", "a", encoding="utf-8") as out:
            out.write(f"{address}:{clean_value}\n")

        time.sleep(10)

    except Exception as err:
        print(f"[{i}] {address} → Ошибка: {err}")
        with open("results.txt", "a", encoding="utf-8") as out:
            out.write(f"{address}:ERROR\n")

print("=" * 40)
print("ИТОГО:", total)
