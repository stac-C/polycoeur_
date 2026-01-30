import pytest
from playwright.sync_api import sync_playwright

# Marked skip by default so CI doesn't try to run Playwright browsers.
@pytest.mark.skipif(True, reason='Playwright test - run locally')
def test_mobile_shows_login_button():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 375, "height": 812})
        page = context.new_page()
        page.goto('http://127.0.0.1:8000/')
        # wait for hamburger and open menu
        page.wait_for_selector('.hamburger')
        page.click('.hamburger')
        # wait for mobile menu to become visible/open
        page.wait_for_selector('.mobile-menu.open')
        # assert login button present in mobile menu
        login_buttons = page.locator('.mobile-menu a.btn-login')
        assert login_buttons.count() >= 1, 'Expected a .btn-login inside .mobile-menu for guests'
        browser.close()
