import os
import sys
import argparse
import subprocess


def _is_png(path: str) -> bool:
    try:
        with open(path, "rb") as f:
            return f.read(8) == b"\x89PNG\r\n\x1a\n"
    except Exception:
        return False


def generate_psy_image(output_path: str, prompt: str) -> None:
    """Generate a psychological card background image.

    IMPORTANT:
    - If image generation fails, exit non-zero so n8n stops (prevents reusing stale /tmp files).
    - Validate that the output exists and is a PNG.
    """

    prompt = (prompt or "").strip()

    # Ép thêm các thông số kỹ thuật để triệt tiêu ánh sáng rực rỡ
    enhanced_prompt = (
        f"{prompt}, portrait orientation, aspect ratio 9:16, "
        "dark moody atmosphere, low-key lighting, deep shadows, charcoal background, "
        "minimalist, high contrast, non-distracting composition, 8k resolution, cinematic, "
        "vignette, focused on subject, dark aesthetic, absolutely no bright white background"
    )

    out_abs = os.path.abspath(output_path)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)

    # Prevent stale reuse: remove existing file before generating.
    if os.path.exists(out_abs):
        try:
            os.remove(out_abs)
        except Exception:
            pass

    cmd = [
        "python3",
        "/home/vietnx/WorkSpace/PsychologicalCard/scripts/generate_image.py",
        out_abs,
        enhanced_prompt,
    ]

    print("Executing:", " ".join([repr(c) for c in cmd]), flush=True)

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.stdout:
        print(res.stdout, end="", flush=True)
    if res.stderr:
        print(res.stderr, end="", file=sys.stderr, flush=True)

    if res.returncode != 0:
        raise SystemExit(res.returncode)

    if (not os.path.exists(out_abs)) or (os.path.getsize(out_abs) < 1024) or (not _is_png(out_abs)):
        print(f"Error: output is missing/invalid: {out_abs}", file=sys.stderr, flush=True)
        raise SystemExit(2)

    print(f"Image OK: {out_abs}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Specialized Image Generator for Psychological Cards")
    parser.add_argument("output", help="Output file path (.png)")
    parser.add_argument("prompt", help="Visual prompt for the AI")

    args = parser.parse_args()
    generate_psy_image(args.output, args.prompt)
