import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


@pytest.fixture
def browser():
    options = Options()
    options.binary_location = os.getenv("CHROME_BIN", "/usr/bin/chromium")
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")

    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(5)
    yield driver
    driver.quit()


def test_homepage_loads(browser):
    browser.get(os.getenv("APP_URL", "http://web:5000"))
    assert "Student Management" in browser.page_source


def test_add_student(browser):
    browser.get(os.getenv("APP_URL", "http://web:5000").rstrip("/") + "/add")

    WebDriverWait(browser, 10).until(
        lambda driver: driver.find_element(By.NAME, "name")
    )

    browser.find_element(By.NAME, "name").send_keys("Selenium Test")

    browser.find_element(By.NAME, "email").send_keys(
        f"selenium-{uuid.uuid4().hex[:8]}@example.com"
    )

    browser.find_element(By.NAME, "department").send_keys("Computer Science")

    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    WebDriverWait(browser, 10).until(
        lambda driver: "Selenium Test" in driver.page_source
    )

    assert "Selenium Test" in browser.page_source
