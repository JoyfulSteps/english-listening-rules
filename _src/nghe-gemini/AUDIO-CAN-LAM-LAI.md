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
| s2b luyện nói | I *was* there, I promise. | jon/e8ca1d6fdd0b.mp3 | "was" đọc yếu wəz, nhấn dồn sang "there" | Gemini (lô 14) |
| s9a luyện nói | It's a green house. | hope/68ee35cf0590.mp3 | Nhấn GREEN, nghe thành "greenhouse" (nhà kính) thay vì green HOUSE | Gemini (lô 32) |

Câu 1, 2 và câu "I was there" đang giữ dòng phiên âm theo luật (xem `GIU_LUAT` trong `_src/ap_dung_gemini.py`); khi audio mới đạt thì ghi dòng nghe được vào `_src/h_da_duyet.json`.

## Chưa làm được (13/12/2026)

ElevenLabs trả lỗi 402: tài khoản đang ở gói miễn phí, gói này không cho dùng giọng thư viện (Jon, Hope…) qua API. Lần thử không tốn credit; còn 359 credit.
Cần: nâng lên gói trả phí (Starter trở lên). Mỗi câu ngắn tốn khoảng 5–10 credit, 6 câu khoảng 60 credit, tính cả vài lần thử.

Lệnh khi đã có gói trả phí (key đặt trong biến môi trường `ELEVENLABS_API_KEY`):

```
python -I _src/lam_lai_audio.py thu jon/566127f96875.mp3 0.0     # thử, file nháp ở audio/_thu/
python -I _src/lam_lai_audio.py chon audio/_thu/jon-566127f96875-1.mp3   # đạt thì thay; bản cũ ở audio/_cu/
python -I _src/build.py
```

Gói audio nào đổi nội dung sẽ có địa chỉ mới (`?v=…`), điện thoại tự tải lại đúng gói đó (đã sửa `build.py` và `sw.js` ngày 13/12).

## 13/12/2026, key mới (vẫn gói miễn phí, 10.000 credit)

Giọng Jon vẫn bị chặn (402), nên làm lại bằng **Chris** (giọng có sẵn của ElevenLabs, gói miễn phí dùng được), file vẫn giữ tên cũ.
Đã có 12 bản thử ở `audio/_thu/` (2 bản cho mỗi câu, cả cặp "I LOVE chocolate / I love CHOCOLATE" để cùng giọng).
Giọng Chris hay rè cuối câu nên đo cao độ không đọc ra được; chờ Gemini nghe mù (`PROMPT-THU.md`, lô `thu-01`) rồi mới chọn.

Câu "I was there, I promise." trước đây đưa cho giọng máy không có chữ hoa, nên máy không nhấn "was". Khi chọn được bản thử:
thêm `"say": "I WAS there, I promise."` vào câu đó trong `_src/practice/p1_s1_s2.json` (thẻ s2b), rồi
`python -I _src/lam_lai_audio.py chon audio/_thu/jon-8d574066fa20-N.mp3` (file mới, tên theo câu có chữ hoa).

## Kết quả bản thử giọng Chris (Gemini nghe mù, thu-01, 13/12/2026)

| Câu | Kết quả | Quyết định |
|---|---|---|
| Did he call? | Bản 1: `dɪ-ɾi KAWL`, không nghe h, dính liền | **Đã thay** (bản Jon cũ ở `audio/_cu/jon-56860b07e0f1.mp3`) |
| I love CHOCOLATE. | Cả 2 bản vẫn nhấn LOVE | Giữ Jon, chưa đạt |
| It's FOR you, not for her. | Cả 2 bản đọc "for" yếu, nhấn YOU | Giữ Jon, chưa đạt |
| I WAS there, I promise. | Cả 2 bản đọc "was" yếu dù chữ viết hoa | Giữ Jon, chưa đạt |
| It's his car. | Cả 2 bản đọc HIZ mạnh | Giữ Jon, chưa đạt |

ElevenLabs (cả Jon lẫn Chris) không làm theo chữ viết hoa để nhấn tương phản. Hướng còn lại cho các câu này:
đổi cách viết câu đưa cho máy đọc (ví dụ ngắt "I love... CHOCOLATE."), đổi câu ví dụ khác, hoặc dùng giọng người thật (YouGlish).
"I'm thirteen years old." và "It's a green house." chưa thử.
