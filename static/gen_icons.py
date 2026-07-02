"""
PWA用アイコン（192x192 / 512x512）を生成するスクリプト
icon.ico が yajiuu_soundboard にある場合はそれを使用。
なければ文字ベースのアイコンを自動生成。
"""
import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Pillowをインストールします...")
    os.system(f"{sys.executable} -m pip install Pillow")
    from PIL import Image, ImageDraw, ImageFont

OUT_DIR  = os.path.dirname(os.path.abspath(__file__))
ICO_PATH = os.path.join(OUT_DIR, "..", "..", "yajiuu_soundboard", "icon.ico")

def make_icon(size):
    # icon.ico があればそれを使う
    if os.path.exists(ICO_PATH):
        try:
            img = Image.open(ICO_PATH).convert("RGBA").resize((size, size), Image.LANCZOS)
            return img
        except Exception:
            pass

    # なければ文字アイコンを生成
    img  = Image.new("RGBA", (size, size), "#1a1a2e")
    draw = ImageDraw.Draw(img)
    # 背景円
    margin = size // 10
    draw.ellipse([margin, margin, size - margin, size - margin], fill="#e94560")
    # 絵文字テキスト
    text = "🦁"
    font_size = size // 2
    try:
        font = ImageFont.truetype("seguiemj.ttf", font_size)
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size - tw) // 2, (size - th) // 2 - size // 12), text, font=font, embedded_color=True)
    return img

for size, name in [(192, "icon-192.png"), (512, "icon-512.png")]:
    img  = make_icon(size)
    path = os.path.join(OUT_DIR, name)
    img.save(path)
    print(f"✅ {name} 生成完了")

print("アイコン生成完了！")
