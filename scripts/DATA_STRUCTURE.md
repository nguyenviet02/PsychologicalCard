# Data Structure for Psychological Card

Dữ liệu JSON gửi sang n8n qua Webhook (`/webhook/psychological-card`) cần tuân thủ cấu trúc sau:

```json
{
  "series_metadata": {
    "title": "Tên bộ sưu tập (Dùng làm tiêu đề cho Card 0)",
    "date": "12-02-2026",
    "source_url": "https://..."
  },
  "cards": [
    {
      "type": "cover",
      "card_index": 0,
      "headline": "Tiêu đề lớn",
      "content": "",
      "image_prompt": "..."
    },
    {
      "type": "content",
      "card_index": 1,
      "headline": "Tiêu đề phụ",
      "content": "Nội dung...",
      "image_prompt": "..."
    }
  ]
}
```

### Quy tắc quan trọng:
- **Card 0 (type: cover):** Luôn là card đầu tiên, lấy tiêu đề chính của cả bộ.
- **Card 1+ (type: content):** Các card nội dung tiếp theo.
- **card_index:** Phải đánh số từ 0 đến hết series để script render xử lý đúng.
- **Headline:** Tuyệt đối không tự điền số thứ tự vào headline.
