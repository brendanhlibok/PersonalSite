"""Run once:  python download_images.py

Saves every photo from your Framer site into images/ and points the pages at
the local copies, so the site no longer depends on Framer. Safe to re-run:
photos that are already saved are skipped.
"""
import shutil
import subprocess
import sys
import time
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen

BASE = "https://framerusercontent.com/images/"
SIZE = "?scale-down-to=2048"  # longest side in pixels; plenty for a web page
IMAGES = {
    "headshot.jpg": "wJBzsp2yDxVDEE5kUjrROO7T8.jpg",
    "about.jpg": "bIf8Gh8tG7m4p2us6tJ6LC73C08.jpg",
    "project-wrist.jpg": "WPkkxmdAoTTddkPNsN3xqSColwg.jpg",
    "project-belt.png": "eOuJRmSjOt8gpNmQ8DN4P6wug.png",
    "belt-device.jpg": "ve7moUYZuGBUB7c2FLWMcjQ7cO4.jpg",
    "belt-walker.png": "hBzOic4mH0iK7WivZ54fd7lLWk.png",
    "belt-insole.jpg": "l14BOos2L7Dc5lIT8v6LLKUTqg.jpg",
    "belt-enclosure.jpg": "RFw8XOvGbeEVfOFCEu23m3NeGc.jpg",
    "belt-motors.jpg": "V0jEN6cXZ78PCIP1mBuxi4Jp0w.jpg",
    "belt-insole-closeup.jpg": "yX0U5Hp3ppWtQxhm6A23fSgX4E.jpg",
    "chart-force.png": "z1z9ljkwIlWf5K3TkeRYXl9r9D8.png",
    "chart-cop.png": "bDdznOdPk1V2epirUTvkoBRwKE8.png",
    "chart-vibration.png": "oxh9KAT7M3aKVDUBwCPWwGi3h08.png",
    "belt-motor-strip.jpg": "ArbbPJ4X4rVJvropYthH7KiwYU.jpg",
    "schematic.png": "3DcpwlaXhjq09je7IkPvXNMew4.png",
    "arduino-shield.jpg": "BZtlpWoJAQxapvBWGlefZ2P0rcw.jpg",
    "pcb-layout.png": "f2FQyBPfWOdU3470Vf5Jav8hhcY.png",
    "pcb-resistors.jpg": "ERSVHoOk1bnwiL0oVXNFGswv0A.jpg",
    "pcb-led.jpg": "3JwOTdlcv7u2MkAbsdl0moD1eT4.jpg",
    "test-bench.jpg": "CIsqYbDaP4OiePxVn1dCtvLGg.jpg",
    "wrist-exploded.png": "iFj9HmBsCpmGiKfcygVUeEU0UE.png",
    "wrist-flex-band.png": "C2FnIozbjLYN8HAQTSqc4wcyAVE.png",
    "wrist-band-wiring.png": "rn4yFecvBSKALLfkz1bU2CS4nk.png",
    "wrist-prototype.jpg": "yZIJnWvnekrAmqEBAedGOZbOBQ.jpg",
    "wrist-on-user.png": "6nhy3ofrfJxCyg0zScFFp8jukQ.png",
    "wrist-mechanism.png": "mep3hpdDztiiCrElJquzHVDevAU.png",
    "wrist-cord-routing.png": "k0fz8ow85audxKauUUplfDKl6Y.png",
    "wrist-ring.png": "J2y2WY7ATDbF8V90vRSaXPeDLI4.png",
    "wrist-force-plot.png": "247aHznu65eBuJMw7RKZg9I0ft0.png",
    "module-wiring.png": "FuI4MX8Yu33DwBJ6bPkiJykmOHg.png",
    "module-pcb.png": "SYKKG2a9IIS0CbGHmvmTwLS8U.png",
    "module-exploded.png": "USUzrENVHVwzyNUovEO7GFbwBS4.png",
    "vr-archery.png": "9tMbpYC6XTuiU7TXOWf9GOhaEV8.png",
    "vr-command-room.png": "H24AAYqrmIdAWNFM1wEWEznxUM.png",
    "arrow.png": "sqUugzpr4vVqP2BONKXg4zYo.png",
    "demo-conference.jpg": "D5jWQFJDDpiwJTSdYGYnTTj78nQ.jpg",
    "unity-architecture.png": "SvIZgEFu15XdwZ1ztoURM7Mk8og.png",
    "motor-control-loop.png": "c4WPTHsm22MRxVhcuHg7qsZppME.png",
}

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"


def with_python(url):
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "image/*"})
    with urlopen(request, timeout=60) as response:
        return response.read()


def with_curl(url):
    """curl ships with Windows and connects differently from Python."""
    curl = shutil.which("curl")
    if not curl:
        raise OSError("curl not found")
    result = subprocess.run(
        [curl, "-sSfL", "--max-time", "60", "-A", USER_AGENT, url], capture_output=True
    )
    if result.returncode:
        raise OSError(result.stderr.decode(errors="replace").strip())
    return result.stdout


def download(url):
    error = None
    for attempt in range(4):
        for method in (with_python, with_curl):
            try:
                data = method(url)
                if data.startswith((b"\xff\xd8", b"\x89PNG")):  # JPEG or PNG
                    return data
                error = "the server sent something that isn't an image"
            except (OSError, HTTPException) as problem:
                error = problem
        time.sleep(2 * (attempt + 1))
    print(f"    last error: {error}")
    return None


site = Path(__file__).resolve().parent
folder = site / "images"
folder.mkdir(exist_ok=True)

failed = []
for name, source in IMAGES.items():
    target = folder / name
    if target.exists() and target.stat().st_size:
        continue
    data = download(BASE + source + SIZE)
    if data is None:
        print(f"FAILED images/{name}")
        failed.append(name)
        if len(failed) == 3:
            print("Stopping: three photos failed.")
            break
        continue
    target.write_bytes(data)
    print(f"saved images/{name} ({len(data) // 1024} KB)")

if failed:
    sys.exit("Not finished, and the pages were not changed. Run the script again to pick up where it left off.")

# Only reached if every download worked.
for page in site.glob("*.html"):
    html = page.read_text(encoding="utf-8")
    for name, source in IMAGES.items():
        html = html.replace(BASE + source + SIZE, "images/" + name)
    page.write_text(html, encoding="utf-8")

print("Done. All pages now use the files in images/.")
