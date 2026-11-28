"""A PNG is taken from a painted page (issue #14): an installed Chrome sometimes took the screenshot before it had
painted the page at its new viewport size, and the saved image was one part of the figure, repeated as tiles. No
browser runs here: a fake page records the order of the calls."""
from __future__ import annotations

from viz import render


class FakePage:
    def __init__(self):
        self.calls = []

    def evaluate(self, script, *args):
        self.calls.append(("evaluate", script))

    def screenshot(self, **kwargs):
        self.calls.append(("screenshot", kwargs["clip"]))
        return b"png"


class LoadedRenderer(render.Renderer):
    """A renderer whose page is already loaded, so no browser starts."""

    def __init__(self, page):
        self.page = page

    def _load(self, svg, scale):
        return self.page, 10.0, 5.0


def test_png_waits_for_a_painted_page_before_the_screenshot():
    page = FakePage()
    assert LoadedRenderer(page).png("<svg/>") == b"png"
    assert page.calls == [("evaluate", render._PAINTED_JS),
                          ("screenshot", {"x": 0, "y": 0, "width": 10.0, "height": 5.0})]
