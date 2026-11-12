"""Probe whether Claude Code can resolve a local @file reference without tools.

This is an explicit integration probe, not part of the thesis pipeline or test suite.
It creates a harmless temporary text file and sends only its marker to the configured
Claude Code / AgentRouter route. Pass --path only for a file you authorize sending to
the configured provider; the script prints only a boolean result, never file contents.

Run from the repository root:
    ./.venv/Scripts/python.exe scripts/probe_claude_local_attachment.py
    ./.venv/Scripts/python.exe scripts/probe_claude_local_attachment.py --path data/example.mmd
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

MARKER = "LOCAL_ATTACHMENT_PROBE_73E94B"


def configuration(root: Path) -> tuple[str, str, str]:
    load_dotenv(root / ".env", override=False)
    token = os.getenv("AGENT_ROUTER_TOKEN", "").strip()
    model = os.getenv("AGENT_ROUTER_MODEL", "").strip()
    base_url = os.getenv("AGENT_ROUTER_BASE_URL", "https://agentrouter.org").rstrip("/")
    parsed = urlsplit(base_url)
    if not token or not model:
        raise ValueError("AGENT_ROUTER_TOKEN and AGENT_ROUTER_MODEL must be set locally")
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("AGENT_ROUTER_BASE_URL must be a credential-free HTTPS URL")
    return token, model, base_url


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Probe Claude Code local @file references")
    parser.add_argument("--path", type=Path, help="Local file to reference explicitly")
    return parser.parse_args()


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    arguments = parse_arguments()
    token, model, base_url = configuration(root)
    cli = shutil.which("claude")
    if not cli:
        raise RuntimeError("Claude Code CLI was not found on PATH")

    environment = os.environ.copy()
    environment.pop("ANTHROPIC_API_KEY", None)
    environment.pop("CLAUDE_CODE_OAUTH_TOKEN", None)
    environment.update({
        "ANTHROPIC_AUTH_TOKEN": token,
        "ANTHROPIC_BASE_URL": base_url,
        "ANTHROPIC_MODEL": model,
        "MAX_THINKING_TOKENS": "0",
        "CLAUDE_CODE_DISABLE_TERMINAL_TITLE": "1",
    })

    if arguments.path:
        attachment = arguments.path.resolve()
        if not attachment.is_file():
            raise ValueError("--path must name an existing file")
        non_empty_lines = [line.strip() for line in attachment.read_text(encoding="utf-8").splitlines()
                           if line.strip()]
        if not non_empty_lines:
            raise ValueError("--path must not be empty")
        line_number = len(non_empty_lines) // 2 + 1
        expected = non_empty_lines[line_number - 1]
        prompt = (
            f"Reply with non-empty line {line_number} of @{attachment} and nothing else."
        )
        directory = tempfile.TemporaryDirectory(prefix="thesis-attachment-probe-")
    else:
        directory = tempfile.TemporaryDirectory(prefix="thesis-attachment-probe-")
        attachment = Path(directory.name) / "attachment-probe.txt"
        attachment.write_text(MARKER, encoding="utf-8")
        expected = MARKER
        prompt = "Reply with the exact content of @attachment-probe.txt and nothing else."

    with directory as working_directory:
        command = [
            cli, "--print", "--bare", "--model", model, "--output-format", "json",
            "--tools", "", "--max-turns", "1", "--no-session-persistence",
            prompt,
        ]
        result = subprocess.run(
            command, cwd=working_directory, env=environment, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=120, check=False,
        )

    try:
        envelope = json.loads(result.stdout) if result.stdout else {}
    except json.JSONDecodeError:
        envelope = {}
    response = str(envelope.get("result", ""))
    summary = {
        "return_code": result.returncode,
        "api_error_status": envelope.get("api_error_status"),
        "terminal_reason": envelope.get("terminal_reason"),
        "attachment_visible": response.strip() == expected,
    }
    print(json.dumps(summary))
    return 0 if result.returncode == 0 and summary["attachment_visible"] else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        print(json.dumps({"probe_error": type(error).__name__}), file=sys.stderr)
        raise SystemExit(2)
