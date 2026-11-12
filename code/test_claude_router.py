
import os
import json
import shutil
import subprocess

from pathlib import Path
from tempfile import gettempdir
from dotenv import load_dotenv


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT / ".env"

load_dotenv(ENV_PATH)

API_KEY = os.getenv("AGENT_ROUTER_TOKEN")
MODEL = os.getenv("AGENT_ROUTER_MODEL", "gpt-5.6-sol")
BASE_URL = os.getenv(
    "AGENT_ROUTER_BASE_URL",
    "https://agentrouter.org",
)

TIMEOUT = 60
PROMPT = "Reply with exactly OK."

DEBUG_FILE = Path(gettempdir()) / "claude-router-debug.log"


# ============================================================
# 2. VALIDATE CONFIGURATION
# ============================================================

def validate_configuration():
    print("[CONFIG] Validating configuration...")

    print(f"[ENV] Path: {ENV_PATH}")
    print(f"[ENV] Exists: {ENV_PATH.exists()}")
    print(f"[API KEY] Loaded: {bool(API_KEY)}")
    print(f"[MODEL] {MODEL}")
    print(f"[GATEWAY] {BASE_URL}")

    if not API_KEY:
        raise ValueError(
            "AGENT_ROUTER_TOKEN tidak ditemukan di .env"
        )

    claude_cli = shutil.which("claude")

    if not claude_cli:
        raise RuntimeError(
            "Claude Code CLI belum terinstall"
        )

    print(f"[CLI] {claude_cli}")

    return claude_cli


# ============================================================
# 3. SETUP CLIENT ENVIRONMENT
# ============================================================


def create_client_environment():
    env = os.environ.copy()

    env["ANTHROPIC_AUTH_TOKEN"] = API_KEY.strip()
    env["ANTHROPIC_BASE_URL"] = BASE_URL.rstrip("/")
    env["ANTHROPIC_MODEL"] = MODEL

    # Kurangi fitur yang tidak dibutuhkan untuk tes
    env["MAX_THINKING_TOKENS"] = "0"
    env["CLAUDE_CODE_DISABLE_TERMINAL_TITLE"] = "1"

    env.pop("ANTHROPIC_API_KEY", None)

    return env


# ============================================================
# 4. EXECUTE AGENT
# ============================================================

def test_connection(claude_cli, env):
    print("\n[START] Testing Claude Code via AgentRouter")
    print(f"[MODEL] {MODEL}")
    print(f"[PROMPT] {PROMPT}")
    print(f"[TIMEOUT] {TIMEOUT}s")
    print(f"[DEBUG] {DEBUG_FILE}")

    command = [
        claude_cli,
        "--print",
        "--model", MODEL,
        "--output-format", "json",
        "--tools", "",
        "--disallowedTools", "mcp__*",
        "--max-turns", "1",
        "--no-session-persistence",
        "--debug-file", str(DEBUG_FILE),
        PROMPT,
    ]

    try:
        result = subprocess.run(
            command,
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
        )

        print(f"\n[EXIT CODE] {result.returncode}")

        if result.returncode != 0:
            print("[FAILED] Agent request failed")
            print("[STDOUT]", result.stdout[:2000])
            print("[STDERR]", result.stderr[:2000])
            return False

        try:
            response = json.loads(result.stdout)

            print("[SUCCESS] Response received")
            print("[RESULT]", response.get("result"))
            print("[SESSION]", response.get("session_id"))
            print("[ERROR]", response.get("is_error"))

            return not response.get("is_error", False)

        except json.JSONDecodeError:
            print("[SUCCESS] Raw response:")
            print(result.stdout[:2000])
            return True

    except subprocess.TimeoutExpired as error:
        print(f"\n[TIMEOUT] Exceeded {TIMEOUT}s")
        print(f"[DEBUG FILE] {DEBUG_FILE}")

        if error.stderr:
            stderr = error.stderr
            if isinstance(stderr, bytes):
                stderr = stderr.decode(
                    "utf-8", errors="replace"
                )

            print("[STDERR]", stderr[:2000])

        return False

    except Exception as error:
        print("\n[EXCEPTION]")
        print(f"[TYPE] {type(error).__name__}")
        print(f"[MESSAGE] {error}")
        return False


# ============================================================
# 5. MAIN
# ============================================================

def main():
    print("=" * 60)
    print("AGENTROUTER CONNECTION TEST")
    print("=" * 60)

    try:
        claude_cli = validate_configuration()
        env = create_client_environment()

        success = test_connection(
            claude_cli=claude_cli,
            env=env,
        )

        print("\n" + "=" * 60)

        if success:
            print("[FINAL] CONNECTION SUCCESS")
        else:
            print("[FINAL] CONNECTION FAILED")
            print(f"[DEBUG] {DEBUG_FILE}")

        print("=" * 60)

    except Exception as error:
        print(f"[FATAL] {error}")


if __name__ == "__main__":
    main()
