# Test cases và acceptance criteria

## API / Speech
- TC01: câu đúng -> transcript và word alignment đúng (mock) / trả content match; pronunciation score null trong STT-only.
- TC02: thiếu 1 từ -> alignment chỉ đúng vị trí, phản hồi không quy kết phoneme.
- TC03: sai từ/thừa từ -> WER đúng với kiểm tra thủ công.
- TC04: đoạn âm thanh yên lặng -> insufficient_audio, không gán 0 điểm phát âm.
- TC05: denied mic -> giải thích và hướng dẫn bật quyền, vẫn đọc được bài.
- TC06: > giới hạn size/time -> HTTP 413/422, không gọi cloud.
- TC07: MIME mạo danh -> reject trước cloud.
- TC08: lỗi/quota mạng Google -> provider_unavailable, retry UI, không mất notes.
- TC09: 10 lần thu âm liên tục -> server dọn temp files, không rò rỉ audio.
- TC10: không có credentials -> mock/disabled mode và thông báo rõ ràng.
- TC11: accent US vs UK -> không đánh sai biến thể phát âm hợp lệ chỉ do locale.
- TC12: free speech -> không dùng WER như thước đo đúng/sai tuyệt đối.

## Translation
- TC13: EN->VI, VI->EN, empty text, quá 2000 chars, ký tự đặc biệt, lỗi quota, cache hit; không hiển thị HTML nguy hiểm từ bản dịch.
- TC14: API key/credential không có ở HTML/JS, payload, browser network logs.

## Curriculum/Website
- TC15: mỗi bài có ít nhất một bài nghe mẫu, record, replay, assess và feedback; notes lưu an toàn; HTML responsive.
- TC16: 60/120 phút khớp tổng thời gian, Speaking chiếm ít nhất 50% thời lượng.
- TC17: có manual review 20 câu đa dạng bởi giáo viên (minimal pairs, liaison, stress) trước khi tuyên bố điểm pronunciation chính xác.
- TC18: accessibility: keyboard focus, labels, contrast, screen reader status, captions/transcript.

## Done
Không đánh dấu DONE nếu điểm pronunciation được tính từ STT confidence hoặc WER. Unit tests offline phải chạy; cloud integration test chỉ chạy khi có credentials và bật explicit flag. Có báo cáo PASS/FAIL và giới hạn còn tồn tại.
