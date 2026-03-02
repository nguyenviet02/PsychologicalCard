import sys
import json
import requests
import base64
import os
import time
from datetime import datetime

def generate_image(prompt, output_file):
    # Ensure output dir exists
    base_dir = os.path.dirname(output_file)
    if base_dir:
        os.makedirs(base_dir, exist_ok=True)

    url = "https://ai-proxy.vietnx.io.vn/v1beta/models/imagen-4.0-ultra-generate-001:generateContent"
    headers = {"Authorization": "Bearer [API_KEY]", "Content-Type": "application/json"}
    data = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"aspectRatio": "9:16"}}

    print(f"Generating 9:16 image: {prompt[:50]}...", flush=True)

    max_retries = 5
    for attempt in range(max_retries):
        try:
            response = requests.post(url, headers=headers, json=data, timeout=60)
            if response.status_code == 429:
                print(f"Quota exceeded (429). Attempt {attempt+1}/{max_retries}. Retrying in 15 seconds...", flush=True)
                time.sleep(15)
                continue

            response.raise_for_status()
            result = response.json()

            candidates = result.get("candidates", [])
            if not candidates:
                print("Error: No candidates in response", flush=True)
                return False

            image_data_b64 = candidates[0].get("content", {}).get("parts", [{}])[0].get("inlineData", {}).get("data")
            if not image_data_b64:
                print("Error: No image data found in response", flush=True)
                return False

            with open(output_file, "wb") as f:
                f.write(base64.b64decode(image_data_b64))

            print(f"Image saved: {output_file}", flush=True)
            return output_file

        except Exception as e:
            print(f"Error: {e}", flush=True)
            if attempt < max_retries - 1:
                print(f"Retrying in 15 seconds (Attempt {attempt+1}/{max_retries})...", flush=True)
                time.sleep(15)
                continue
            return False

    return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(1)
    filename = sys.argv[1]
    prompt_text = " ".join(sys.argv[2:])
    saved_path = generate_image(prompt_text, filename)
    if not saved_path:
        sys.exit(1)
    print(f"RESULT_PATH:{saved_path}", flush=True)
