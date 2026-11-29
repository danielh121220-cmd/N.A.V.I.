import asyncio
import functools
import http.server
import subprocess
import sys
import threading

from playwright.async_api import async_playwright

DIR = sys.argv[1]
PAGE = sys.argv[2]
MODE = sys.argv[3]
ARG = sys.argv[4]


def server():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=DIR)
    h.log_message = lambda *a: None
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


async def main():
    s = server()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        pg.on("console", lambda m: print("console:", m.text) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: print("pageerror:", e))
        await pg.goto(f"http://127.0.0.1:{s.server_address[1]}/{PAGE}")
        await pg.wait_for_function("window.ready === true", timeout=180000)
        await pg.evaluate("document.fonts.ready")
        if MODE == "frames":
            ts = [float(x) for x in ARG.split(",")]
            for t in ts:
                await pg.evaluate(f"render({t})")
                await pg.screenshot(path=f"/tmp/prev_{t:.2f}.jpg", type="jpeg", quality=90)
        else:
            secs, fps, out = float(ARG.split(":")[0]), 30, ARG.split(":")[1]
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
                                   "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out + ".tmp.mp4"], stdin=subprocess.PIPE)
            n = int(round(secs * fps))
            for f in range(n):
                await pg.evaluate(f"render({f / fps})")
                ff.stdin.write(await pg.screenshot(type="jpeg", quality=93))
                if f % 30 == 0:
                    print("frame", f, n, flush=True)
            ff.stdin.close()
            if ff.wait() == 0:
                import os
                os.replace(out + ".tmp.mp4", out)
                print("ok", out)
        await b.close()

asyncio.run(main())
