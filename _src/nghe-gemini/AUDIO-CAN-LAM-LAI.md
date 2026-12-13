# Audio không minh hoạ đúng điều thẻ đang dạy

Gemini nghe ra trong bước 2, Claude đo kiểm ở những chỗ ghi "đã đo". Những câu này nên sinh lại audio (ElevenLabs).
Trước khi thay audio phải sửa cách lưu đệm gói audio trên điện thoại (`sw.js` dùng tên đệm cố định), nếu không điện thoại sẽ phát nhầm đoạn.

| Thẻ | Câu | Audio | Vấn đề | Nguồn |
|---|---|---|---|---|
| s1c câu mẫu | I love CHOCOLATE. | jon/566127f96875.mp3 | Vẫn nhấn LOVE như câu "I LOVE chocolate"; chocolate thấp, rè | Gemini + đã đo cao độ |
| s2b câu mẫu | It's FOR you, not for her. | jon/84bd516c5bd2.mp3 | "for" đọc yếu, đỉnh giọng rơi vào "you" | Gemini + đo nghiêng về đúng |
| s2a bảng từ yếu (his) | It's his car. | jon/1b218935cc06.mp3 | Đọc HIZ mạnh, không cho nghe dạng yếu "ɪz" | Gemini |
| s2c câu mẫu, s2a (he) | Did he call? | jon/56860b07e0f1.mp3 | Còn rõ h trong "he" (thẻ dạy h rụng) | Gemini, mức "vừa chắc" |
| s8h câu mẫu | I'm thirteen years old. | jon/a7e4a0c5c4cf.mp3 | Nhấn THIR-teen (dời trọng âm trước "years"), không cho nghe -TEEN | Gemini |

Hai câu đầu đang giữ dòng phiên âm theo luật (xem `GIU_LUAT` trong `_src/ap_dung_gemini.py`); khi audio mới đạt thì ghi dòng nghe được vào `_src/h_da_duyet.json`.
