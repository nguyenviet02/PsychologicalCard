import sys
import json
import requests
import os
from datetime import datetime

def trigger_n8n(file_path):
    # ĐỊA CHỈ WEBHOOK CHÍNH XÁC CHO PSYCHOLOGICAL CARD
    webhook_url = "http://localhost:5678/webhook/psy-card"
    
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} not found.")
        return

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Đảm bảo dữ liệu gửi đi có cấu trúc metadata đầy đủ
    if "series_metadata" not in data:
        payload = {
            "series_metadata": {
                "title": data.get("series_title", "Psychological Card"),
                "date": datetime.now().strftime("%d-%m-%Y"),
                "total_cards": len(data.get("cards", []))
            },
            "cards": data.get("cards", [])
        }
    else:
        payload = data

    print(f"Sending {len(payload['cards'])} psychological cards to n8n Webhook: {webhook_url}")
    
    try:
        response = requests.post(webhook_url, json=payload, timeout=60)
        response.raise_for_status()
        print("Successfully triggered n8n workflow.")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Failed to trigger n8n: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 trigger_n8n.py [json_file]")
    else:
        trigger_n8n(sys.argv[1])
