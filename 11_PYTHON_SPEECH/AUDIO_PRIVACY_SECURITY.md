# Audio privacy, security và UX

- Xin quyền rõ ràng trước khi bật microphone; KHÔNG tự động ghi âm và KHÔNG tự động gửi audio lên Google.
- Hiển thị trạng thái `Recording / Processing / Saved / Error` và nơi dữ liệu đi đến. Nêu rõ bản ghi có thể được xử lý bởi Google Cloud nếu dùng provider này.
- Default: xử lý tạm, xóa audio ngay sau khi nhận transcript; nếu người học chọn lưu lịch sử, lưu metadata thay vì audio khi có thể. Có nút xóa toàn bộ history/notes của ứng dụng.
- HTTPS trên production; `localhost` để dùng dev mic. Không dùng `file://` cho backend recording flow; mở site bằng Python local server.
- Validate MIME thật, giới hạn file, duration, chống filename/path traversal, CSRF/CORS theo origin chặt, rate limiting và safe error messages.
- Credentials chỉ ở backend; không đưa transcript/audio/raw provider error vào log production nếu không cần. Có thể mã hóa các bản ghi khi lưu và cấm public access.
- Phân biệt quyền microphone, consent upload, consent lưu dữ liệu; các quyền này không đồng nghĩa.
- Có hỗ trợ xóa dữ liệu, ghi chú chính sách lưu/xử lý để user quyết định; không tuyên bố tuân thủ pháp luật cụ thể nếu chưa audit.
