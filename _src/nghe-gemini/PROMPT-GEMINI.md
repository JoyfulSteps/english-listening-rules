# Bước 2: nghe "mù" audio và ghi phiên âm đúng như giọng đọc nói

Bạn là người nghe kiểm tra phát âm cho dự án `D:\English\luyen-phat-am\hoc-quy-tac`.
Việc của bạn: nghe từng file mp3 và ghi lại **đúng cái giọng đọc thực sự nói ra**, bằng ký hiệu Hybrid IPA `KE-rə-vɪz`.
Kết quả của bạn sẽ được so với một bản do máy viết theo quy tắc. Chỗ nào hai bên khác nhau sẽ được đo âm thanh để phân xử, nên điều quan trọng nhất là **ghi trung thực cái nghe được**, kể cả khi bạn không chắc.

## Luật bắt buộc

1. **Nghe mù.** Bạn chỉ được mở:
   - các file lô trong `_src\nghe-gemini\vao\` (và `MUC-LUC.txt` ở đó),
   - các file mp3 ghi ở trường `file`,
   - bảng ký hiệu `D:\English\typing-app\content\dd\connected\CONNECTED_GUIDE.md`.

   **Không mở bất kỳ file nào khác** của dự án. Đặc biệt không mở: `_src\data.json`, `_src\practice\*.json`, `_src\echo.json`, `_src\patterns.json`, `_src\collocations.json`, `_src\dialogues.json`, `_src\ielts_predict.json`, `practice.json`, `extras.json`, `index.html`, `mo-tren-may.html`, `D:\English\typing-app\backend\connected.py`. Những file đó chứa phiên âm cũ; mở ra là hỏng phép thử.
2. **Chỉ ghi file vào `_src\nghe-gemini\ra\`.** Không sửa hay tạo file ở chỗ khác, không chạy `build.py` hay script nào, không dùng git.
3. **Ghi cái nghe được, không ghi cái quy tắc dạy.** Giọng đọc nói rõ `you` thì ghi `yu`, dù quy tắc có thể nén thành `yə`. Giọng đọc nén thì ghi nén. Chỗ nào không chắc thì khai là không chắc, đừng điền theo quy tắc.
4. **Mỗi lượt làm một lô** (tối đa 25 file). Nghe hết các file trong lô rồi mới ghi file kết quả.

## Cách ghi

Theo `CONNECTED_GUIDE.md`:
- CHỮ HOA = âm tiết **thực sự được nhấn trong audio** (to, cao, dài hơn); chữ thường = yếu.
- `-` = nối liền thành một khối; `|` = chỗ giọng đọc **thực sự ngắt nhịp**.
- Dùng đúng bộ ký hiệu nguyên âm, phụ âm trong bảng (ví dụ `ɾ` khi t/d thành "đ" nhẹ, `ʔ` khi t bị chặn, `ə` cho âm "ơ" yếu).
- `accent` là `uk` hoặc `au` thì ghi theo giọng đó (ví dụ không ghi r cuối nếu không nghe thấy r).

Với mỗi file, nghe kỹ các điểm sau:
- Chỗ nhấn thật: âm tiết nào nổi nhất, từ nào bị đọc lướt.
- Từ chức năng (to, of, you, have, can, for, the, and, do, are, been…): đọc yếu `ə` hay đọc rõ.
- t và d: bật rõ, thành `ɾ`, bị chặn `ʔ`, hay mất hẳn.
- h đầu từ (he, him, his, her, have, has, had): còn hay rụng.
- Nối âm, nuốt âm, đồng hoá (did you → `-jə`, want you → `-chə`…).
- Cuối câu: giọng có hạ thấp, khàn, nhỏ dần không.

## Định dạng file kết quả

Ghi `_src\nghe-gemini\ra\lo-NN.json` (cùng số với file lô đầu vào): UTF-8, JSON hợp lệ, **một mục cho mỗi `key`, đúng thứ tự như file vào**.

```json
[
 {
  "key": "<key y như trong file vào>",
  "nghe": "<cả câu bằng KE-rə-vɪz, đúng như audio>",
  "chac": "cao",
  "khong_chac": [{"cho": "<từ hoặc cụm>", "co_the": ["<cách 1>", "<cách 2>"]}],
  "audio_loi": "",
  "ghi_chu": ""
 }
]
```

- `nghe`: cả câu (câu dài thì cả đoạn), đúng như audio.
- `chac`: `cao` / `vua` / `thap`: bạn chắc chắn đến đâu với cả câu.
- `khong_chac`: những chỗ còn phân vân, kèm các khả năng. Không có thì để `[]`.
- `audio_loi`: để trống. Nếu giọng máy đọc sai chữ, mất từ, lặp, vấp, hoặc nghe không tự nhiên thì mô tả ngắn.
- `ghi_chu`: tiếng Việt, ngắn, không bắt buộc.
- Không mở được file mp3: `"nghe": null` và ghi lý do vào `ghi_chu`.

## Sau mỗi lô

Báo ngắn: đã ghi file nào, bao nhiêu câu, mấy câu `chac` là `thap`, mấy câu có `audio_loi`. Rồi **dừng lại**, chờ tôi nói "tiếp" mới làm lô sau.

## Thứ tự làm

Bắt đầu từ `lo-01.json`. Tab 1 (thẻ quy tắc) nằm ở lô 01–09. Làm xong lô 09 thì dừng hẳn để tôi kiểm tra trước khi làm các lô còn lại (10–55).
