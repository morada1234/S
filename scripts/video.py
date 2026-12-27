"""Renders a video: scene.html frames (Chromium) + optional gameplay clip + voice-over (FFmpeg)."""
import base64, mimetypes, pathlib, subprocess, wave
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
FPS = 30
END_SECONDS = 6

def data_url(path):
    mime = mimetypes.guess_type(str(path))[0] or "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(pathlib.Path(path).read_bytes()).decode()

def audio_seconds(path):
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()

def render(out, voice, scene, vertical=True, footage=None):
    w, h = (1080, 1920) if vertical else (1920, 1080)
    duration = audio_seconds(voice) + 0.4
    total = duration + END_SECONDS
    scene = dict(scene, duration=duration, footage=bool(footage))
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if footage:
        cmd += ["-stream_loop", "-1", "-i", str(footage)]
    cmd += ["-f", "image2pipe", "-framerate", str(FPS), "-i", "-", "-i", str(voice)]
    if footage:
        fc = (f"[0:v]fps={FPS},split[a][b];"
              f"[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20:2[blur];"
              f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];"
              "[blur][fg]overlay=(W-w)/2:(H-h)/2[bg];[bg][1:v]overlay=0:0,setsar=1[v]")
        cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "2:a"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    cmd += ["-af", "apad", "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-movflags", "+faststart", str(out)]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": w, "height": h})
        page.set_content((HERE/"scene.html").read_text(encoding="utf-8"))
        page.evaluate("d => setup(d)", scene)
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(int(total * FPS) + 1):
            page.evaluate("t => seek(t)", i / FPS)
            shot = (page.screenshot(type="png", omit_background=True) if footage
                    else page.screenshot(type="jpeg", quality=90))
            try:
                ff.stdin.write(shot)
            except BrokenPipeError:
                break
        try:
            ff.stdin.close()
        except BrokenPipeError:
            pass
        browser.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    return total
