"""End-to-end Playwright browser verification for Conceptual Atlas (static atlases, hubs, Dominator Map & isolated Sandbox Workbench).

Run with a Python interpreter that has `playwright` installed, e.g.:
  /opt/homebrew/bin/python3.11 -B -m unittest tests/test_frontend_e2e.py -v

Automatically skips cleanly if `playwright` or local Chrome is unavailable so `unittest discover`
stays green on stdlib-only Python environments.
Never writes to live ~/kb/ or ~/Library/Application Support/Conceptual Atlas.
"""
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME_PATH = os.environ.get(
    'CA_CHROME_PATH',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
)
WB_PYTHON = os.environ.get('CA_WB_PYTHON') or shutil.which('python3') or sys.executable

try:
    from playwright.sync_api import sync_playwright  # type: ignore
    HAVE_PLAYWRIGHT = True
except ImportError:
    HAVE_PLAYWRIGHT = False


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def _wait_port(port: int, timeout: float = 15.0) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with socket.create_connection(('127.0.0.1', port), timeout=0.5):
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError(f'Port {port} did not open within {timeout}s')


def _start_static_server(directory: Path) -> tuple[ThreadingHTTPServer, int]:
    port = _free_port()

    class QuietHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(directory), **kwargs)

        def log_message(self, fmt, *args):
            pass

    srv = ThreadingHTTPServer(('127.0.0.1', port), QuietHandler)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    return srv, port


@unittest.skipUnless(HAVE_PLAYWRIGHT, 'playwright not installed in this Python environment')
@unittest.skipUnless(Path(CHROME_PATH).exists(), f'Chrome binary not found at {CHROME_PATH}')
@unittest.skipUnless((ROOT / 'dist' / 'public' / 'freud.html').exists(), 'dist/public/ not built yet')
class TestFrontendE2E(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp_data = Path(tempfile.mkdtemp(prefix='ca-e2e-wb-'))
        cls.static_srv, cls.static_port = _start_static_server(ROOT / 'dist')
        cls.wb_port = _free_port()
        cls.wb_proc = subprocess.Popen(
            [WB_PYTHON, '-B', str(ROOT / 'run.py'), '--port', str(cls.wb_port), '--no-open', '--data-dir', str(cls.tmp_data)],
            cwd=str(ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        _wait_port(cls.wb_port)
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=CHROME_PATH, headless=True)
        cls.base_s = f'http://127.0.0.1:{cls.static_port}'
        cls.base_w = f'http://127.0.0.1:{cls.wb_port}'

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, 'browser', None):
            cls.browser.close()
        if getattr(cls, 'pw', None):
            cls.pw.stop()
        if getattr(cls, 'wb_proc', None):
            cls.wb_proc.terminate()
            try:
                cls.wb_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                cls.wb_proc.kill()
        if getattr(cls, 'static_srv', None):
            cls.static_srv.shutdown()
            cls.static_srv.server_close()
        if getattr(cls, 'tmp_data', None):
            shutil.rmtree(cls.tmp_data, ignore_errors=True)

    def _new_page(self, width=1440, height=900, color_scheme='light'):
        ctx = self.browser.new_context(viewport={'width': width, 'height': height}, color_scheme=color_scheme)
        pg = ctx.new_page()
        console_errors, page_errors = [], []
        pg.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: page_errors.append(str(e)))
        return ctx, pg, console_errors, page_errors

    def _assert_clean(self, pg, console_errors, page_errors, check_overflow=True):
        self.assertEqual(console_errors, [], f'Console errors on {pg.url}: {console_errors}')
        self.assertEqual(page_errors, [], f'Page errors on {pg.url}: {page_errors}')
        if check_overflow:
            ov = pg.evaluate('() => document.documentElement.scrollWidth - window.innerWidth')
            self.assertLessEqual(ov, 1, f'Horizontal overflow of {ov}px on {pg.url}')

    def test_public_and_private_hubs(self):
        ctx, pg, cerr, perr = self._new_page()
        try:
            pg.goto(f'{self.base_s}/public/index.html', wait_until='networkidle')
            self.assertGreaterEqual(pg.locator('.hub-card').count(), 2)
            self._assert_clean(pg, cerr, perr)
            if (ROOT / 'dist' / 'private' / 'index.html').exists():
                pg.goto(f'{self.base_s}/private/index.html', wait_until='networkidle')
                self.assertEqual(pg.locator('.hub-card').count(), 5)
                self._assert_clean(pg, cerr, perr)
        finally:
            ctx.close()

    def test_freud_masthead_dominator_search_drawer_theme_and_back(self):
        ctx, pg, cerr, perr = self._new_page()
        try:
            pg.goto(f'{self.base_s}/public/freud.html', wait_until='networkidle')
            tb_h = pg.locator('.topbar').bounding_box()['height']
            self.assertLess(tb_h, 130, f'Masthead wrapped too tall: {tb_h}px')

            # First-class Dominator Map: 39 nodes (incl. explains), ablation, Compare Both, Audit Walk, u shortcut
            pg.locator('#mode-dominator_map').click()
            pg.wait_for_timeout(150)
            self.assertGreaterEqual(pg.locator('.dom-node').count(), 35)
            pg.locator('.dom-insp .pill-btn.danger').click()
            pg.wait_for_timeout(100)
            self.assertTrue(pg.locator('.dom-ablation').is_visible())
            pg.locator('.dom-insp .pill-btn.danger').click()

            pg.locator('.dom-toolbar .seg button', has_text='Compare Both').click()
            pg.wait_for_timeout(150)
            self.assertIn('DUAL DIFF', pg.locator('.dom-hud-kicker').text_content())

            pg.locator('.dom-toolbar .pill-btn', has_text='Audit Walk').click()
            pg.wait_for_timeout(120)
            self.assertTrue(pg.locator('.dom-walk-dock').is_visible())

            # Browser Back returns to initial mode cleanly
            pg.go_back()
            pg.wait_for_timeout(150)
            self.assertEqual(pg.locator('#mode-stratified_atlas').get_attribute('aria-selected'), 'true')

            # Search combobox: / shortcut, sibling empty status, aria-activedescendant, modal drawer inert
            pg.keyboard.press('/')
            self.assertEqual(pg.evaluate('() => document.activeElement && document.activeElement.id'), 'quick-q')
            pg.fill('#quick-q', 'zzzznohit')
            self.assertTrue(pg.locator('#quick-empty').is_visible())
            self.assertTrue(pg.locator('#quick-res').is_hidden())
            pg.fill('#quick-q', 'Oedipus')
            self.assertTrue(bool(pg.locator('#quick-q').get_attribute('aria-activedescendant')))
            pg.keyboard.press('Enter')
            pg.wait_for_timeout(280)
            self.assertTrue(pg.locator('#drawer.is-open').is_visible())
            self.assertTrue(pg.evaluate('() => document.getElementById("ca-main-content").inert === true'))
            pg.keyboard.press('Escape')
            pg.wait_for_timeout(280)
            self.assertTrue(pg.evaluate('() => document.getElementById("ca-main-content").inert === false'))

            # 3-state theme persistence across reload
            pg.locator('#btn-theme').click()  # Auto -> Light
            pg.locator('#btn-theme').click()  # Light -> Dark
            self.assertEqual(pg.evaluate('() => document.documentElement.getAttribute("data-theme")'), 'dark')
            pg.reload(wait_until='networkidle')
            self.assertEqual(pg.evaluate('() => document.documentElement.getAttribute("data-theme")'), 'dark')
            self._assert_clean(pg, cerr, perr)
        finally:
            ctx.close()

    def test_cognitive_ladder_profiles_collapses_and_dominator(self):
        ctx, pg, cerr, perr = self._new_page()
        try:
            pg.goto(f'{self.base_s}/public/cognitive-feasibility.html', wait_until='networkidle')
            pg.locator('#mode-cog_atlas').click()
            pg.wait_for_timeout(150)
            # Ladder cell click updates calculator without opening Drawer
            pg.locator('.ladder .cell[data-cell="01-3"]').click()
            pg.wait_for_timeout(150)
            self.assertTrue(pg.locator('#drawer').is_hidden())
            self.assertIn('01', pg.locator('.calc-fold summary').text_content())
            self.assertIn('Profiles (5)', pg.locator('#cog-sub-profiles').text_content())
            pg.locator('#cog-sub-collapses').click()
            pg.wait_for_timeout(150)
            self.assertEqual(pg.locator('.scatter .dot').count(), 24)
            pg.locator('#mode-dominator_map').click()
            pg.wait_for_timeout(150)
            self.assertGreaterEqual(pg.locator('.dom-node').count(), 5)
            self._assert_clean(pg, cerr, perr)
        finally:
            ctx.close()

    def test_epistemic_verifier_filters_slices_and_dominator(self):
        if not (ROOT / 'dist' / 'private' / 'epistemic-verifier.html').exists():
            self.skipTest('dist/private/epistemic-verifier.html not built')
        ctx, pg, cerr, perr = self._new_page()
        try:
            pg.goto(f'{self.base_s}/private/epistemic-verifier.html', wait_until='networkidle')
            self.assertEqual(pg.locator('button.pill').count(), 0)
            self.assertGreaterEqual(pg.locator('button.pill-btn').count(), 6)
            pg.locator('#mode-multi_dimension').click()
            pg.wait_for_timeout(120)
            self.assertGreaterEqual(pg.locator('.dim-card').count(), 8)
            pg.locator('#mode-dominator_map').click()
            pg.wait_for_timeout(150)
            self.assertGreaterEqual(pg.locator('.dom-node').count(), 8)
            self._assert_clean(pg, cerr, perr)
        finally:
            ctx.close()

    def test_mobile_390px_zero_horizontal_overflow(self):
        ctx, pg, cerr, perr = self._new_page(width=390, height=844)
        try:
            urls = [
                f'{self.base_s}/public/index.html',
                f'{self.base_s}/public/freud.html',
                f'{self.base_s}/public/cognitive-feasibility.html',
                f'{self.base_w}/c/freud',
                f'{self.base_w}/c/interest-profile',
            ]
            if (ROOT / 'dist' / 'private' / 'epistemic-verifier.html').exists():
                urls.append(f'{self.base_s}/private/epistemic-verifier.html')
            for url in urls:
                pg.goto(url, wait_until='networkidle')
                pg.wait_for_timeout(120)
                self._assert_clean(pg, cerr, perr, check_overflow=True)
            # Also check Dominator Map at 390px
            pg.goto(f'{self.base_s}/public/freud.html', wait_until='networkidle')
            pg.locator('#mode-dominator_map').click()
            pg.wait_for_timeout(150)
            self._assert_clean(pg, cerr, perr, check_overflow=True)
        finally:
            ctx.close()

    def test_workbench_six_op_sandbox_ui_roundtrip(self):
        ctx, pg, cerr, perr = self._new_page()
        try:
            pg.goto(f'{self.base_w}/c/interest-profile', wait_until='networkidle')
            # Open linked node Drawer -> verify Unlink see_also buttons exist
            pg.locator('.nchip[data-id="ISP.2"]').click()
            pg.wait_for_timeout(280)
            self.assertGreaterEqual(pg.locator('.wb-edit-box button', has_text='×').count(), 1)

            # Rename -> reload -> Drawer must NOT trap tray behind scrim
            pg.locator('.wb-edit-box input[aria-label="New title"]').fill('Administrative schemas (E2E sandbox)')
            with pg.expect_navigation(wait_until='networkidle'):
                pg.locator('.wb-edit-box button', has_text='Rename').click()
            pg.wait_for_timeout(180)
            self.assertTrue(pg.locator('#drawer').is_hidden())

            # Preview Diff & Accept… -> verify diff modal & both files
            pg.locator('.wb-tray button', has_text='Preview Diff & Accept').click()
            pg.wait_for_timeout(250)
            self.assertTrue(pg.locator('#wb-diff-dlg[open]').is_visible())
            self.assertGreaterEqual(pg.locator('#wb-diff-dlg .wb-diff-block').count(), 2)

            # Accept -> verify persisted toast + Undo button
            with pg.expect_navigation(wait_until='networkidle'):
                pg.locator('#wb-diff-dlg button', has_text='Accept & Write Files').click()
            pg.wait_for_timeout(180)
            self.assertTrue(pg.locator('#wb-toast').is_visible())
            self.assertTrue(pg.locator('.wb-tray button', has_text='Undo last accept').is_visible())

            # Verify Domain drawer + Add node and Tray + Add new domain controls exist
            pg.locator('.dcard-head[data-id="PL"]').click()
            pg.wait_for_timeout(260)
            self.assertTrue(pg.locator('.wb-edit-box button', has_text='+ Add node').is_visible())
            pg.keyboard.press('Escape')
            pg.wait_for_timeout(260)
            self.assertEqual(pg.locator('.wb-inline-add').count(), 1)
            self._assert_clean(pg, cerr, perr)
        finally:
            ctx.close()


if __name__ == '__main__':
    unittest.main()
