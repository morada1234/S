"""Official Steam trailer montages (video only) and an original synthesized music bed."""
import array, math, random, subprocess, wave

def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True, timeout=900)

def seconds(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())

def download(url, out):
    # -an: trailer music is never reused (it is the usual cause of copyright claims)
    hls = ["-allowed_extensions", "ALL"] if ".m3u8" in url else []
    ff(*hls, "-user_agent", "Mozilla/5.0", "-i", url, "-an", "-t", "150", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", out)

def montage(movies, tmp, seed, parts=10, length=3.0):
    """Cuts short shots from a game's trailers. Returns a clip path, or None."""
    rng = random.Random(seed)
    urls = [[m[k] for k in ("hls_h264", "dash_h264") if str(m.get(k, "")).startswith("https://")] for m in movies]
    urls = [u for u in urls if u]
    if not urls:
        raise RuntimeError(f"Steam returned {len(movies)} trailers but no stream link")
    start = seed % len(urls)
    shots, used, error = [], 0, "trailers are too short"
    for n, formats in enumerate((urls[start:] + urls[:start])[:5]):
        src = tmp/f"trailer{n}.mp4"
        for url in formats:  # HLS first, then DASH
            try:
                download(url, src)
                total = seconds(src)
                break
            except Exception as e:
                error = str(e)[-200:]
        else:
            continue
        used += 1
        first, last = min(6, total * .15), total - 9  # skip rating screens and closing logos
        count = min(parts - len(shots), int((last - first) // length))
        if count < 1:
            continue
        step = (last - first) / count
        for i in range(count):
            at = first + i * step + rng.random() * max(0, step - length)
            shot = tmp/f"shot{len(shots)}.mp4"
            ff("-ss", f"{at:.2f}", "-i", src, "-t", length, "-vf",
               "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1",
               "-an", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", shot)
            shots.append(shot)
        if len(shots) >= parts or used >= 2:
            break
    if not shots:
        raise RuntimeError(f"could not cut any shot: {error}")
    rng.shuffle(shots)
    listing = tmp/"shots.txt"
    listing.write_text("".join(f"file '{s}'\n" for s in shots))
    out = tmp/"montage.mp4"
    ff("-f", "concat", "-safe", "0", "-i", listing, "-c", "copy", out)
    return out

def music(path, length, seed, whoosh_at):
    """Original beat generated from code, so there is nothing to claim. Adds a whoosh before the end card."""
    rate = 24000
    rng = random.Random(seed)
    beat = 60 / rng.choice([96, 104, 112])
    roots = rng.choice([[55.0, 43.65, 65.41, 49.0], [49.0, 58.27, 43.65, 55.0], [65.41, 55.0, 43.65, 49.0]])
    noise = [rng.uniform(-1, 1) for _ in range(rate)]
    data = array.array("h")
    for i in range(int(length * rate)):
        t = i / rate
        b = t % beat
        root = roots[int(t / (beat * 4)) % len(roots)]
        kick = math.sin(2 * math.pi * (50 + 60 * math.exp(-b * 30)) * b) * math.exp(-b * 9)
        hat = noise[i % rate] * math.exp(-((t + beat / 2) % beat) * 60) * .25
        bass = math.sin(2 * math.pi * root * t) * .35
        arp = math.sin(2 * math.pi * root * 4 * [1, 1.5, 2, 1.5][int(t / (beat / 2)) % 4] * t) * math.exp(-(t % (beat / 2)) * 8) * .18
        v = (kick * .7 + hat + bass + arp) * .5
        d = t - whoosh_at
        if -.4 < d < .3:
            v += noise[(i * 3) % rate] * (1 - abs(d + .05) / .4) * .5
        fade = min(1, t / .5, (length - t) / 1.5)
        data.append(int(max(-1, min(1, v)) * max(0, fade) * 30000))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(data.tobytes())
