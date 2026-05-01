import os
from PIL import Image


def remove_fake_background(watermark: Image.Image) -> Image.Image:
    watermark = watermark.convert("RGBA")
    pixels = watermark.load()
    width, height = watermark.size

    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]

            if r > 210 and g > 210 and b > 210:
                pixels[x, y] = (255, 255, 255, 0)
            elif abs(r - g) < 12 and abs(g - b) < 12 and r > 165:
                pixels[x, y] = (255, 255, 255, 0)

    return watermark


def apply_tiled_watermark(input_path, output_path, watermark_path):
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Не найден исходный файл: {input_path}")

    if not os.path.exists(watermark_path):
        raise FileNotFoundError(f"Не найден watermark: {watermark_path}")

    base = Image.open(input_path).convert("RGBA")
    watermark = Image.open(watermark_path).convert("RGBA")

    watermark = remove_fake_background(watermark)
    watermark = watermark.resize(base.size)

    alpha = watermark.getchannel("A")
    alpha = alpha.point(lambda p: int(p * 0.55))
    watermark.putalpha(alpha)

    result = Image.alpha_composite(base, watermark).convert("RGB")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    result.save(output_path, "JPEG", quality=95)

    if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
        raise RuntimeError("Watermark не смог сохранить итоговый файл")