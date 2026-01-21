from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from typing import Optional, Callable
import time


def wait_for_element(
    page: Page,
    selector: str,
    timeout: int = 30000,
    state: str = 'visible'
) -> bool:
    """Wait for an element to appear"""
    try:
        page.wait_for_selector(selector, state=state, timeout=timeout)
        return True
    except PlaywrightTimeoutError:
        return False


def wait_for_navigation(
    page: Page,
    timeout: int = 30000,
    wait_until: str = 'networkidle'
) -> bool:
    """Wait for page navigation"""
    try:
        page.wait_for_load_state(wait_until, timeout=timeout)
        return True
    except PlaywrightTimeoutError:
        return False


def wait_for_condition(
    page: Page,
    condition: Callable[[], bool],
    timeout: int = 30000,
    interval: int = 500
) -> bool:
    """Wait for a custom condition to be true"""
    start_time = time.time()
    while time.time() - start_time < timeout / 1000:
        if condition():
            return True
        time.sleep(interval / 1000)
    return False
