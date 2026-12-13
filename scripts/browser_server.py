import subprocess
import sys

# Starts a Playwright browser server in Docker, on port 3000 of this
# computer, for a run with SHOPLAB_BROWSER_SERVER=ws://127.0.0.1:3000/
# (lessons 2.8.8 and A2.15). Ctrl + C stops it, and --rm removes the
# container.
#
#   uv run python scripts/browser_server.py
#
# --detach starts it in the background and returns, for the pipeline;
# docker stop with the container's ID stops it then.
#
# The server is Microsoft's Playwright image for Node.js, run with npx,
# as in the TypeScript suite. Its version must share the first two
# numbers with the suite's Playwright (1.65.x), or the tests refuse to
# connect. It is the TypeScript suite's own server, image and version
# alike, so one server draws the pictures of both suites.
# tests/test_code_rules.py checks the version.
VERSION = "1.65.1"
IMAGE = (
    f"mcr.microsoft.com/playwright:v{VERSION}-noble@sha256:"
    "1507cbfc550a63a6b7396791ca4f00df17beb56342d2447b3f106c306f525579"
)


def main(arguments: list[str]) -> int:
    print(f"Starting Playwright {VERSION}'s server: {IMAGE}", flush=True)
    detach = ["--detach"] if "--detach" in arguments else []
    command = [
        "docker",
        "run",
        *detach,
        "--rm",
        "--init",
        "--ipc=host",
        "--publish",
        "127.0.0.1:3000:3000",
        "--user",
        "pwuser",
        IMAGE,
        "npx",
        "-y",
        f"playwright@{VERSION}",
        "run-server",
        "--port",
        "3000",
        "--host",
        "0.0.0.0",
    ]
    try:
        return subprocess.run(command, check=False).returncode
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
