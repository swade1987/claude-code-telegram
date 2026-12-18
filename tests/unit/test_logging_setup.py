"""Logging setup must never write the bot token to the logs.

httpx logs every request at INFO as 'HTTP Request: POST https://api.telegram.org/bot<TOKEN>/...',
so at the default INFO level each Telegram call puts the bot token in plain text in the log.

setup_logging runs in a fresh interpreter here because pytest installs its own root
handlers, which turn logging.basicConfig into a no-op and would hide the leak.
"""

import subprocess
import sys

import pytest

FAKE_TOKEN = "123456789:AAFakeTokenForTestsOnly_abcdefghijklmnop"

SCRIPT = f"""
import logging
from src.main import setup_logging
setup_logging(debug={{debug}})
logging.getLogger("httpx").info(
    'HTTP Request: POST https://api.telegram.org/bot{FAKE_TOKEN}/getUpdates "HTTP/1.1 200 OK"'
)
logging.getLogger("src.probe").info("probe line still logged")
"""


@pytest.mark.parametrize("debug", [False, True])
def test_bot_token_from_httpx_request_lines_is_not_logged(debug):
    result = subprocess.run(
        [sys.executable, "-c", SCRIPT.format(debug=debug)],
        capture_output=True,
        text=True,
        check=True,
    )
    output = result.stdout + result.stderr

    assert "probe line still logged" in output
    assert FAKE_TOKEN not in output
