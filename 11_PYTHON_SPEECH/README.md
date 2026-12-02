# Python Speech & Pronunciation Engine — yêu cầu V4

Ứng dụng hiện chạy bằng `py scripts/serve_english.py --open`. Trình duyệt thu WAV mono 16 kHz với AudioWorklet. Máy chủ Python nhận dạng bằng Vosk qua `POST /api/speech/check` và đối chiếu bản chép nhập tay qua `POST /api/speech/map`. Người học có thể chọn dùng thêm Speech-to-Text v1 và Cloud Translation Basic v2. Các mục kiến trúc và giai đoạn bên dưới giữ đặc tả V4 ban đầu. [Kết nối dự án và API Google Cloud](GOOGLE_CLOUD_SETUP.md)

## Mục tiêu
Website học tiếng Anh đọc bài từ Markdown, thu âm trực tiếp trên HTML, gửi âm thanh đến backend Python, nhận transcript, so sánh nội dung với câu mẫu, đưa phản hồi luyện nói có căn cứ. Hỗ trợ Google Cloud Translation chính thức để tra nghĩa và dịch ví dụ. Phát âm là mục tiêu cốt lõi; người học có lựa chọn US/UK và 60/120 phút/ngày.

## Phân định đánh giá bắt buộc
1. **Speech recognition (STT):** nghe âm thanh -> transcript được máy nhận dạng; không suy ra người dùng phát âm đúng từng âm vị chỉ vì STT đoán đúng.
2. **Content accuracy:** so sánh transcript với target: từ thiếu, từ thừa, sai thứ tự; có thể tính word error rate (WER) và hiển thị tỷ lệ khớp nội dung.
3. **Pronunciation assessment:** chỉ gán điểm pronunciation/phoneme/stress nếu có engine đánh giá phát âm thật, đã được thử nghiệm và có dữ liệu trả về. Không tái nhãn STT confidence hoặc string similarity thành 'điểm phát âm'.
4. Trường hợp âm thanh kém, âm quá ngắn, speech không nhận được, phát biểu ngoài chủ đề: kết luận `insufficient_audio` hoặc `unable_to_assess`, không tự động NG.
5. Không dùng giọng bản xứ làm chuẩn duy nhất; cho phép accent hợp lệ, phân biệt vấn đề dễ hiểu với sai lệch âm vị có thể gây hiểu lầm.

## Kiến trúc
`LESSONS/*.md -> parser/build -> HTML/CSS/JS -> getUserMedia + MediaRecorder -> POST /api/speech/assess -> FastAPI -> Google Cloud Speech-to-Text adapter -> WER/alignment + teacher feedback -> JSON -> UI`.

`HTML -> POST /api/translate -> FastAPI -> Google Cloud Translation -> JSON`.

`HTML -> browser SpeechSynthesis (tham khảo) hoặc cloud TTS (cấu hình) -> nghe mẫu`.

## Giai đoạn triển khai
- P0: HTML offline giữ nguyên cho đọc bài, ghi notes; Python local server phục vụ HTML với localhost, test thu âm, nghe lại và xử lý lỗi.
- P1: STT real, so sánh nội dung, giao diện luyện phát âm từng câu; demo/mocked provider để test không cần credential.
- P2: Cloud Translation v3, từ điển giải thích bằng tiếng Việt, cache, TTS mẫu tùy chọn.
- P3: Pronunciation assessor được đánh giá độc lập (điểm từ/âm vị/trọng âm/nhịp điệu nếu nhà cung cấp thực sự hỗ trợ); calibration với đánh giá của giáo viên.
- P4: dashboard tiến bộ nhiều ngày, phân tích lỗi lặp, lộ trình nhắc ôn theo spaced repetition.

## Giới hạn hoạt động
Giao diện HTML đọc bài và notes có thể offline. Gọi Google Cloud cần Internet, dự án Google Cloud, bật API, thiết lập billing và credentials. Nếu API lỗi hoặc offline: vẫn học bình thường, hiện `Dịch/nhận dạng giọng nói tạm thời không khả dụng`, không bịa kết quả.

Đọc tiếp `ARCHITECTURE_AND_ENDPOINTS.md`, `SCORING_CONTRACT.md`, `GOOGLE_CLOUD_SETUP.md`, `AUDIO_PRIVACY_SECURITY.md`, `TEST_PLAN.md`.
