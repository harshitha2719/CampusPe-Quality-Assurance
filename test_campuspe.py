"""
CampusPe UI automation – 5 starter Selenium tests
Install: python -m pip install selenium pytest
Run:     pytest -v test_campuspe.py
Target:  https://preprod-5927.campuspe.com/

These tests are intentionally conservative. They do not submit forms, change data,
apply for jobs, bypass authentication, or test other users' accounts.
A test is skipped if a corresponding visible navigation element is not available.
"""
import os
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = os.getenv("CAMPUSPE_URL", "https://preprod-5927.campuspe.com/")
WAIT_SECONDS = 15

@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1366,900")
    # Selenium Manager (bundled with modern Selenium) resolves the driver.
    browser = webdriver.Chrome(options=options)
    browser.set_page_load_timeout(40)
    yield browser
    browser.quit()

def open_home(driver):
    driver.get(BASE_URL)
    WebDriverWait(driver, WAIT_SECONDS).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )

def visible_links(driver):
    return [a for a in driver.find_elements(By.TAG_NAME, "a") if a.is_displayed()]

def test_1_homepage_loads(driver):
    """Smoke: homepage loads and has a non-empty title/body."""
    open_home(driver)
    assert driver.title.strip(), "Homepage title is empty"
    assert driver.find_element(By.TAG_NAME, "body").is_displayed()
    assert len(driver.find_element(By.TAG_NAME, "body").text.strip()) > 0

def test_2_jobs_navigation_is_available(driver):
    """Navigation: follow a visible Jobs link if the page exposes one."""
    open_home(driver)
    candidates = [a for a in visible_links(driver)
                  if "job" in (a.text + " " + (a.get_attribute("href") or "")).lower()]
    if not candidates:
        pytest.skip("No visible Jobs navigation link on the unauthenticated homepage.")
    old_url = driver.current_url
    candidates[0].click()
    WebDriverWait(driver, WAIT_SECONDS).until(lambda d: d.current_url != old_url or
                                               "job" in d.current_url.lower())
    assert driver.find_element(By.TAG_NAME, "body").is_displayed()

def test_3_responsive_viewports(driver):
    """Responsive smoke: homepage remains renderable at 375, 768 and 1366 CSS px."""
    open_home(driver)
    for width in (375, 768, 1366):
        driver.set_window_size(width, 900)
        WebDriverWait(driver, WAIT_SECONDS).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        body = driver.find_element(By.TAG_NAME, "body")
        assert body.is_displayed(), f"Body not visible at {width}px"
        dimensions = driver.execute_script(
            "return {vw: document.documentElement.clientWidth, sw: document.documentElement.scrollWidth}"
        )
        assert dimensions["sw"] <= dimensions["vw"] + 2, (
            f"Horizontal overflow at {width}px: {dimensions}"
        )

def test_4_keyboard_tab_focus(driver):
    """Accessibility smoke: keyboard Tab reaches a focusable element."""
    open_home(driver)
    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.TAB)
    active = driver.switch_to.active_element
    tag = active.tag_name.lower()
    assert tag in ("a", "button", "input", "select", "textarea"), (
        f"Tab did not move focus to a standard interactive element (active tag: {tag})"
    )

def test_5_visible_navigation_links_have_destinations(driver):
    """Navigation smoke: visible links should have a non-empty href."""
    open_home(driver)
    links = visible_links(driver)
    if not links:
        pytest.skip("No visible links found on homepage.")
    missing = [a.text.strip() or "<unnamed link>" for a in links
               if not (a.get_attribute("href") or "").strip()]
    assert not missing, f"Visible links without destinations: {missing}"
