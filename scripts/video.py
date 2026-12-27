"""Renders a video: scene.html frames (Chromium) + optional gameplay clip + voice-over (FFmpeg)."""
import base64, mimetypes, pathlib, subprocess, wave
from playwright.sync_api import sync_playwright
import media

HERE = pathlib.Path(__file__).resolve().parent
FPS = 30
END_SECONDS = 6

def data_url(path):
    mime = mimetypes.guess_type(str(path))[0] or "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(pathlib.Path(path).read_bytes()).decode()

def audio_seconds(path):
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()

def thumbnail(out, image, title, name):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.set_content("""<body style="margin:0;width:1280px;height:720px;overflow:hidden;background:#0d1020;font-family:Outfit,'Liberation Sans',Arial;color:#fff">
<img id="i" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">
<div style="position:absolute;inset:0;background:linear-gradient(90deg,#0d1020f2 35%,#0d102000 85%)"></div>
<div style="position:absolute;left:60px;top:0;bottom:0;width:700px;display:flex;flex-direction:column;justify-content:center;gap:28px">
<b id="n" style="background:#c8f542;color:#10130a;font-size:44px;padding:6px 22px;border-radius:12px;align-self:flex-start"></b>
<div id="t" style="font-size:82px;font-weight:900;line-height:1.1"></div></div></body>""")
        page.evaluate("""d => {document.getElementById('n').textContent=d[2]; document.getElementById('t').textContent=d[1];
            const i=document.getElementById('i'); if(!d[0]){i.remove();return} i.src=d[0]; return i.decode().catch(()=>{})}""",
                      [image, title, name])
        page.screenshot(path=str(out), type="jpeg", quality=88)
        browser.close()

def render(out, voice, scene, vertical=True, footage=None, narration=None):
    w, h = (1080, 1920) if vertical else (1920, 1080)
    # the end card starts when the narration ends; the spoken call-to-action plays over it
    duration = (narration or audio_seconds(voice)) + 0.4
    total = max(duration + END_SECONDS, audio_seconds(voice) + 1.5)
    scene = dict(scene, duration=duration, footage=bool(footage))
    bed = pathlib.Path(voice).with_name("music.wav")
    media.music(bed, total, len(scene["name"]) + int(duration * 10), duration)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if footage:
        cmd += ["-stream_loop", "-1", "-i", str(footage)]
    cmd += ["-f", "image2pipe", "-framerate", str(FPS), "-i", "-", "-i", str(voice), "-i", str(bed)]
    v_in = 2 if footage else 1
    mix = (f"[{v_in}:a]aresample=48000,apad=whole_dur={total:.2f}[vo];[{v_in + 1}:a]aresample=48000,volume=0.16[mu];"
           "[vo][mu]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
    if footage:
        fc = (f"[0:v]fps={FPS},split[a][b];"
              f"[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20:2[blur];"
              f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];"
              "[blur][fg]overlay=(W-w)/2:(H-h)/2[bg];[bg][1:v]overlay=0:0,setsar=1[v]")
        cmd += ["-filter_complex", fc + ";" + mix, "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-filter_complex", mix, "-map", "0:v", "-map", "[a]"]
    cmd += ["-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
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
