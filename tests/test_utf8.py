"""Files and pipes are UTF-8 whatever the system's own encoding is. Windows opens text files as cp1252 unless told
otherwise, which has no minus sign, so there every figure with a negative number failed to save as SVG or HTML."""
from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

SPEC = {"chart": "dotplot", "data": {"n ≥ 100": -0.31, "Zürich": 0.22}, "unit": "", "ref": 0, "title": "Change in score"}


def viz(*args, cwd, stdin=None):
    env = {k: v for k, v in os.environ.items() if k != "PYTHONIOENCODING"}
    env.update(PYTHONUTF8="0", PYTHONCOERCECLOCALE="0", LC_ALL="C")  # ASCII on Linux and macOS, the code page on Windows
    r = subprocess.run([sys.executable, "-m", "viz.cli", *args], cwd=cwd, env=env, input=stdin, capture_output=True)
    assert r.returncode == 0, r.stderr.decode("utf-8", "replace")
    return r.stdout.decode("utf-8")


@pytest.mark.parametrize("ext", ["svg", "html"])
@pytest.mark.parametrize("piped", [False, True])
def test_render_reads_and_writes_utf8(tmp_path, ext, piped):
    spec = json.dumps(SPEC | {"out": f"f.{ext}"}, ensure_ascii=False).encode("utf-8")
    (tmp_path / "spec.json").write_bytes(spec)
    alt = viz("render", "-" if piped else "spec.json", "--alt", cwd=tmp_path, stdin=spec if piped else None)
    saved = (tmp_path / f"f.{ext}").read_bytes().decode("utf-8")
    for text in ("n ≥ 100", "Zürich", "−0.31"):
        assert text in saved and text in alt


def test_a_roles_file_is_utf8(tmp_path):
    (tmp_path / "viz-roles.json").write_bytes('{"control": "Zürich"}'.encode("utf-8"))
    assert "Zürich" in viz("roles", cwd=tmp_path)
