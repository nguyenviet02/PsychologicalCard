# Psychological Card Workflow - OPERATING PROCEDURE (Updated 14-02-2026)

## 1. PHÂN LOẠI CÔNG VIỆC
Hệ thống được tách thành 02 Cronjob riêng biệt để đảm bảo tính ổn định:
- **Cronjob 1 (xx:30):** Chuyên trách bộ card **ACTIONABLE** (Thực chiến/Hướng dẫn).
- **Cronjob 2 (xx:35):** Chuyên trách bộ card **THEORY** (Kiến thức/Tâm lý học).

## 2. QUY TRÌNH BIÊN TẬP (MỖI LẦN CHẠY)
- Chỉ tập trung tạo **01 bộ card duy nhất** mỗi lần thực thi.
- Cấu trúc: 1 Card Bìa (type: cover) + X Card Nội dung (type: content).
- Key JSON: `headline` và `content` (BẮT BUỘC).
- `card_index`: Đánh số liên tục từ 0 cho đến hết.
- Số lượng: 5-7 cards/bộ.
- Ngôn ngữ: Tiếng Việt.
- **Quy tắc tạo prompt ảnh (IMPORTANT):** Khi viết `image_prompt`/`visual_prompt`, **tránh mọi chữ trong ảnh** (no text/typography/captions/subtitles), không logo/watermark; ảnh chỉ nên có hình/nhân vật/bối cảnh.

### 2.1 TOPIC HISTORY (BẮT BUỘC)
Mục tiêu: Không được trùng topic trong lịch sử CÙNG LOẠI card.

- Trước khi chọn topic: bắt buộc đọc đúng file history theo loại card:
  - ACTIONABLE: `~/WorkSpace/PsychologicalCard/topics_history_actionable.md`
  - THEORY: `~/WorkSpace/PsychologicalCard/topics_history_theory.md`
- Chọn topic mới: topic phải KHÔNG TRÙNG trong file history cùng loại (so sánh normalize lowercase, bỏ suffix kiểu "(Duplicate)").
- Sau khi tạo JSON thành công: bắt buộc ghi thêm 1 dòng vào đúng file history theo loại card (Actionable/Theory) theo format bảng:
  `| YYYY-MM-DD | Actionable/Theory | <Topic> | <File Path> |`
- Nếu phát hiện topic trùng: PHẢI chọn topic khác rồi mới được chạy tiếp.

## 3. THỰC THI & LƯU TRỮ
- Lưu file JSON vào thư mục theo ngày.
- Chạy `trigger_n8n.py` đúng 01 lần cho file đó.
- Báo cáo kết quả và xác nhận đúng loại bộ card (Actionable hoặc Theory).
