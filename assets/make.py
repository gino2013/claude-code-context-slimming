"""Rebuild the images and video. Needs Pillow and ffmpeg. Numbers are the measured ones in the README."""
import os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

os.chdir(os.path.dirname(os.path.abspath(__file__)))
FONT = "/System/Library/Fonts/STHeiti Medium.ttc"  # macOS; change on other systems
BG, FG, DIM, BLUE, GREEN, RED, OFF = "#0d1117", "#e6edf3", "#8b949e", "#4c8dff", "#3fb950", "#f85149", "#21262d"
F = lambda s: ImageFont.truetype(FONT, s)
T = {
 "en": dict(title="Startup context, before you type a word", sq="1 square = 1k tokens", off="artifacts off", on="artifacts on",
            saved="saved on every model call", cmp="Three things we tried", rows=["Skills name-only + memory", "Artifacts off", "Disconnect connectors"],
            br="Where the 3.8k came from", cats=["System prompt", "System tools", "Memory files", "Skills"], before="before", after="after",
            cum="8.8k adds up (plain arithmetic)", calls="model calls", note="Cached reads are billed cheaper, but still fill the window."),
 "zh": dict(title="你還沒打字，上下文就用掉這麼多", sq="一格 = 1k tokens", off="artifacts 關閉", on="artifacts 開啟",
            saved="每次呼叫模型都省", cmp="試過的三招", rows=["技能只列名稱＋縮記憶", "關閉 artifacts", "斷開連接器"],
            br="3.8k 是從哪裡省的", cats=["系統提示", "系統工具", "記憶檔", "技能"], before="前", after="後",
            cum="8.8k 會一直累加（單純乘法）", calls="次呼叫", note="快取讀取比較便宜，但一樣佔上下文。"),
}

def canvas(title, h=520):
    im = Image.new("RGB", (900, h), BG); d = ImageDraw.Draw(im)
    d.text((40, 30), title, font=F(32), fill=FG)
    return im, d

def squares(t, gone):  # 33 squares; the last 9 fade out as artifacts turn off
    im, d = canvas(t["title"])
    d.text((40, 78), t["sq"], font=F(18), fill=DIM)
    for i in range(33):
        x, y = 40 + (i % 11) * 76, 120 + (i // 11) * 76
        lost = i >= 33 - gone
        d.rounded_rectangle((x, y, x + 64, y + 64), 10, fill=OFF if lost else BLUE, outline=RED if lost else None, width=3)
    total = 33.1 - 8.8 * gone / 9
    d.text((40, 370), f"{total:.1f}k", font=F(72), fill=GREEN if gone == 9 else FG)
    d.text((300, 392), t["off" if gone else "on"], font=F(30), fill=DIM)
    if gone == 9: d.text((40, 460), f"-8.8k  {t['saved']}", font=F(30), fill=GREEN)
    return im

def compare(t):
    im, d = canvas(t["cmp"], 440)
    for i, (name, a, b) in enumerate(zip(t["rows"], (22.3, 33.1, 23.2), (18.5, 24.3, 23.2))):
        y = 100 + i * 110
        d.text((40, y), name, font=F(24), fill=FG)
        for j, (v, c) in enumerate(((a, DIM), (b, GREEN if b < a else RED))):
            yy = y + 36 + j * 28
            d.rounded_rectangle((40, yy, 40 + v * 20, yy + 20), 5, fill=c)
            d.text((52 + v * 20, yy - 1), f"{v}k", font=F(20), fill=c)
        d.text((790, y + 45), f"-{a-b:.1f}k" if a > b else "0", font=F(30), fill=GREEN if a > b else RED)
    return im

def breakdown(t):
    im, d = canvas(t["br"], 500)
    for i, (name, a, b) in enumerate(zip(t["cats"], (3.4, 8.7, 4.3, 5.2), (3.4, 8.8, 3.3, 1.6))):
        y = 100 + i * 92
        d.text((40, y + 14), name, font=F(24), fill=FG)
        for j, (v, c, lab) in enumerate(((a, DIM, t["before"]), (b, GREEN if b < a else BLUE, t["after"]))):
            yy = y + j * 32
            d.rounded_rectangle((260, yy, 260 + v * 58, yy + 24), 5, fill=c)
            d.text((272 + v * 58, yy + 1), f"{lab} {v}k", font=F(20), fill=c)
    return im

def cumulative(t):
    im, d = canvas(t["cum"], 440)
    for i, n in enumerate((10, 50, 100, 500)):
        y = 100 + i * 70; v = 8.8 * n
        d.text((40, y + 6), f"{n} {t['calls']}", font=F(24), fill=FG)
        d.rounded_rectangle((230, y, 230 + max(8, v / 4400 * 500), y + 36), 6, fill=GREEN)
        d.text((242 + max(8, v / 4400 * 500), y + 7), f"{v/1000:.2f}M" if v >= 1000 else f"{v:.0f}k", font=F(24), fill=GREEN)
    d.text((40, 395), t["note"], font=F(20), fill=DIM)
    return im

for lang, t in T.items():
    for name, fn in (("compare", compare), ("breakdown", breakdown), ("cumulative", cumulative)):
        fn(t).save(f"{name}.{lang}.png")
    # (frame, seconds)
    clip = [(squares(t, 0), 2.0)] + [(squares(t, g), 0.25) for g in range(1, 9)] + [(squares(t, 9), 2.5),
            (compare(t), 3.5), (breakdown(t), 3.5), (cumulative(t), 3.5)]
    frames = []
    for im, s in clip:
        c = Image.new("RGB", (900, 520), BG); c.paste(im, (0, 0)); frames.append((c, s))
    frames[0][0].save(f"demo.{lang}.gif", save_all=True, append_images=[f for f, _ in frames[1:]],
                      duration=[int(s * 1000) for _, s in frames], loop=0, optimize=True)
    with tempfile.TemporaryDirectory() as tmp:
        lines = []
        for i, (f, s) in enumerate(frames):
            f.save(f"{tmp}/{i}.png"); lines += [f"file '{i}.png'", f"duration {s}"]
        open(f"{tmp}/l.txt", "w").write("\n".join(lines + [f"file '{len(frames)-1}.png'"]))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", f"{tmp}/l.txt",
                        "-vf", "fps=30,format=yuv420p", f"demo.{lang}.mp4"], check=True)
