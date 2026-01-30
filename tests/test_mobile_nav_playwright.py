import pytest
from playwright.sync_api import sync_playwright

@pytest.mark.skipif(False, reason='Run locally')
def test_mobile_menu_opens_and_closes():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width":375, "height":812})
        page = context.new_page()
        page.goto('http://127.0.0.1:8000/')
        # wait for hamburger
        page.wait_for_selector('.hamburger')
        page.click('.hamburger')
        # menu should be visible
        assert page.locator('.mobile-menu.open').count() == 1
        # click first link
        first_link = page.locator('.mobile-menu a').first
        first_link.click()
        # menu should be closed
        assert page.locator('.mobile-menu.open').count() == 0
        browser.close()
