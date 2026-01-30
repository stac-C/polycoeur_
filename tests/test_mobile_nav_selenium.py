from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time

def test_mobile_nav_selenium():
    # Requires chromedriver in PATH and chrome installed
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--window-size=375,812')
    service = Service()
    driver = webdriver.Chrome(service=service, options=options)
    try:
        driver.get('http://127.0.0.1:8000/')
        time.sleep(1)
        btn = driver.find_element(By.CSS_SELECTOR, '.hamburger')
        btn.click()
        time.sleep(0.5)
        menu = driver.find_element(By.CSS_SELECTOR, '.mobile-menu')
        assert 'open' in menu.get_attribute('class')
        # click first link
        first = menu.find_element(By.CSS_SELECTOR, 'a')
        first.click()
        time.sleep(0.5)
        assert 'open' not in menu.get_attribute('class')
    finally:
        driver.quit()
