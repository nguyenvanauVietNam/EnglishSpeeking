# Audio privacy, security và UX

- Xin quyền rõ ràng trước khi bật microphone; KHÔNG tự động ghi âm và KHÔNG tự động gửi audio lên Google.
- Hiển thị trạng thái `Recording / Processing / Saved / Error` và nơi dữ liệu đi đến. Nêu rõ bản ghi có thể được xử lý bởi Google Cloud nếu dùng provider này.
- Default: xử lý tạm, xóa audio ngay sau khi nhận transcript; nếu người học chọn lưu lịch sử, lưu metadata thay vì audio khi có thể. Có nút xóa toàn bộ history/notes của ứng dụng.
- HTTPS trên production; `localhost` để dùng dev mic. Không dùng `file://` cho backend recording flow; mở site bằng Python local server.
- Validate MIME thật, giới hạn file, duration, chống filename/path traversal, CSRF/CORS theo origin chặt, rate limiting và safe error messages.
- Credentials chỉ ở backend; không đưa transcript/audio/raw provider error vào log production nếu không cần. Có thể mã hóa các bản ghi khi lưu và cấm public access.
- Phân biệt quyền microphone, consent upload, consent lưu dữ liệu; các quyền này không đồng nghĩa.
- Có hỗ trợ xóa dữ liệu, ghi chú chính sách lưu/xử lý để user quyết định; không tuyên bố tuân thủ pháp luật cụ thể nếu chưa audit.

# Google Cloud integration (chính thức)

## 1. Dịch thuật
Sử dụng **Cloud Translation API** (Advanced v3) từ **backend Python**, không gọi API không chính thức của trang Google Translate và không scrape web. Có thể dùng thư viện `google-cloud-translate` hoặc REST v3 `projects/{project}/locations/global:translateText` qua OAuth. Ngôn ngữ `en ↔ vi`, cache theo `(text,source,target)`; cho người học chọn nghĩa, nhưng không dịch mọi câu một cách máy móc.
Tài liệu: https://docs.cloud.google.com/translate/docs/reference/rest/v3/projects/translateText

## 2. Nhận dạng giọng nói
Sử dụng Google Cloud **Speech-to-Text**, mẫu v1/v2 dựa theo API được kích hoạt và chứng minh hoạt động. Luồng: frontend thu âm -> Python kiểm tra MIME/chuyển mã -> STT -> transcript. Cấu hình `en-US` hoặc `en-GB`, word timestamps/confidence khi được hỗ trợ. Google STT cung cấp nhận dạng từ, KHÔNG cung cấp mặc định điểm đánh giá từng phoneme chuẩn sư phạm.
Tài liệu: https://docs.cloud.google.com/speech-to-text/docs/reference/rest/v1/speech/recognize

## 3. TTS (tùy chọn)
MVP sử dụng Web Speech `speechSynthesis`; giọng có thể khác theo hệ điều hành. Nếu muốn kiểm soát giọng chuẩn, thêm Google Cloud Text-to-Speech bằng credentials backend, lưu cache mẫu câu được phép. Không mô tả là 'giọng giáo viên nổi tiếng' hoặc giả mạo giọng của cá nhân.

## 4. Auth và billing
- Google Cloud project + bật Cloud Translation và Speech-to-Text, billing nếu dịch vụ yêu cầu.
- Xác thực backend bằng Application Default Credentials (ADC) / service account tối thiểu quyền cần dùng; không commit JSON key, không nhúng key vào HTML/JS, không đưa secrets vào console logs.
- `.env.example` chỉ chứa tên biến, không có credential. Không giả định các dịch vụ Google được miễn phí; theo dõi usage/cost và quota.
- Cấu hình `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`, `STT_PROVIDER`, `TRANSLATION_PROVIDER`, `AUDIO_RETENTION`, `MAX_AUDIO_SECONDS`, `MAX_UPLOAD_BYTES`.
- Định nghĩa lỗi khi project chưa cấu hình; có mock adapter dùng để chạy unit tests và giao diện không cần kết nối Cloud.

## 5. Chi phí và an toàn
Throttling, per-user quota, server-side text cache, cancel requests, timeout/retry giới hạn, budget alert. Nếu dùng phiên bản API mới, đọc docs chính thức tại thời điểm cài đặt; không hardcode pricing.
