"""Browser lane for DeskPilot - Playwright-based browser control."""
from playwright.sync_api import sync_playwright


class BrowserLane:
    def __init__(self, headless=False):
        self._pw_cm = sync_playwright()
        self.pw = self._pw_cm.__enter__()
        self.browser = self.pw.chromium.launch(headless=headless)
        self.page = self.browser.new_page()

    def navigate(self, url):
        self.page.goto(url, wait_until="domcontentloaded", timeout=60000)
        return {"ok": True, "url": self.page.url}

    def click(self, selector):
        self.page.click(selector, timeout=20000)
        return {"ok": True, "clicked": selector}

    def click_text(self, text):
        self.page.get_by_text(text).first.click(timeout=20000)
        return {"ok": True, "clicked_text": text}

    def type(self, selector, text):
        self.page.fill(selector, text, timeout=20000)
        return {"ok": True, "typed": text}

    def snapshot_text(self):
        return self.page.inner_text("body")[:5000]

    def close(self):
        try:
            self.browser.close()
        finally:
            self._pw_cm.__exit__(None, None, None)