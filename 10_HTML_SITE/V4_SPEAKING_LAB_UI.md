# Speaking Lab UI — HTML + Python

Trên mỗi bài học, hiển thị `Listen` -> `Record` -> `Stop` -> `Replay` -> `Assess` -> `View Feedback` -> `Save to Note`.

Các thành phần: target EN + IPA + nghĩa VI (nếu có), audio mẫu có tốc độ 0.75x/1x, accent selector US/UK, permission indicator, timer <=45s, status, transcript, các token diff và hướng dẫn luyện một chỗ phát âm khó nhất. Có tương tác handoff sang role-play; lịch sử attempt; nút xóa.

Label kết quả: `Độ khớp nội dung được nhận dạng: 84%` và `Đánh giá phát âm âm vị: chưa khả dụng` cho chế độ STT-only. Không ghi `Phát âm chính xác 84%`.

Nếu offline, HTML vẫn có nội dung bài và ghi chú; mic có thể tự ghi/replay cục bộ nếu trình duyệt cho phép, nhưng không nhận dạng/dịch cloud. Hiển thị banner rõ ràng.

Keyboard, screen reader, mobile viewport, light/dark, feedback không chỉ dựa vào màu, contrast và aria-live cho trạng thái thu âm/processing.
