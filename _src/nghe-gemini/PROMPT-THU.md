# Nghe thử audio làm lại (lô thu-01)

Cùng luật với `PROMPT-GEMINI.md`: nghe mù, chỉ mở `_src\nghe-gemini\vao\thu-01.json`, các file mp3 trong đó và `CONNECTED_GUIDE.md`; chỉ ghi vào `_src\nghe-gemini\ra\`.

Mỗi câu có 2 bản thử (giọng Chris). Nghe từng file **riêng rẽ** và trả lời câu hỏi ở trường `cau_hoi` theo cái thực sự nghe được, không theo cái câu chữ muốn.

Ghi `_src\nghe-gemini\ra\thu-01.json`: một mục cho mỗi `key`, đúng thứ tự:

```json
[
 {
  "key": "<key y như file vào>",
  "nghe": "<cả câu bằng KE-rə-vɪz, đúng như audio>",
  "nhan_manh_nhat": "<từ được nhấn mạnh nhất>",
  "tra_loi": "<trả lời câu hỏi, ngắn>",
  "chac": "cao | vua | thap",
  "ghi_chu": ""
 }
]
```

Xong thì báo ngắn và dừng.
