import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "ops" / "tools"))
import uptime


def test_ok_on_second():
    with patch.object(uptime, "fetch", side_effect=[OSError(), 200]), patch("time.sleep"):
        r = uptime.check("api1", "http://x", expect=200, timeout=3, retries=2)

    assert r["ok"] is True and r["attempts"] == 2


def test_ok_on_third():
    with (
        patch.object(uptime, "fetch", side_effect=[OSError(), OSError(), 200]),
        patch("time.sleep"),
    ):
        r = uptime.check("api2", "http://x", expect=200, timeout=3, retries=2)

    assert r["ok"] is True and r["attempts"] == 3
