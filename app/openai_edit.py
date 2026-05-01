import os
import base64
import time
from openai import OpenAI

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))


def build_prompt(options: list) -> str:
    base = (
        "Professional real estate photo correction for listing. "
        "Fix vertical and horizontal lines precisely. "
        "Correct perspective gently without distortion. "
        "Balance exposure, remove blown highlights, lift shadows naturally. "
        "Increase clarity and sharpness moderately, reduce noise and haze. "
        "Enhance colors to be vivid but natural (no oversaturation). "
        "Create a clean, bright, premium look. "
        "Keep geometry and layout EXACTLY the same. "
        "Do NOT move walls. Do NOT redesign the interior. "
        "Do NOT add or remove furniture unless explicitly instructed below."
    )

    modifiers = {
        # 1) Убрать всю мебель
        "empty": (
            "Remove ALL furniture and personal items completely. "
            "Keep walls, floor, ceiling and layout unchanged. "
            "Fill removed areas realistically without artifacts."
        ),
        # 2) Убрать бытовые мелочи
        "declutter": (
            "Remove small household items and clutter such as wires, dishes, "
            "personal items, trash and visual noise. Keep main furniture."
        ),
        # 3) Придомовая территория (сочность)
        "yard": (
            "Enhance surrounding outdoor area: grass, sky, paths, greenery. "
            "Increase color richness and contrast to a vivid but still realistic level. "
            "Do not change layout or add unrealistic elements."
        ),
        # 4) Фасад
        "facade": (
            "Enhance building facade details, textures and lighting. "
            "Keep architecture unchanged and realistic."
        ),
        # 5) Upgrade (усиленный общий пресет)
        "pro": (
            "Apply premium grading: perfectly balanced exposure, "
            "even contrast across the frame, soft highlight roll-off, "
            "clean whites, rich but natural colors, crisp details. "
            "Make it look like high-end professional photography."
        ),
    }

    for opt in options:
        if opt in modifiers:
            base += " " + modifiers[opt]

    return base


def improve_image_logic(input_path: str, output_path: str, options: list):
    prompt = build_prompt(options)

    for attempt in range(3):
        try:
            with open(input_path, "rb") as image_file:
                response = client.images.edit(
                    model="gpt-image-1",
                    image=image_file,
                    prompt=prompt,
                    size="1024x1024"
                )

            image_base64 = response.data[0].b64_json

            with open(output_path, "wb") as out:
                out.write(base64.b64decode(image_base64))

            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return

        except Exception as e:
            print(f"OpenAI attempt {attempt+1} failed: {e}")
            time.sleep(2)

    raise Exception("Ошибка обработки изображения")