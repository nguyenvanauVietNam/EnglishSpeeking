# Contract đánh giá phát âm minh bạch

## Hai chỉ số KHÁC NHAU
- **Content match 0–100%**: thuật toán so sánh transcript và câu đích. Công thức mẫu `max(0, 100 * (1 - (S + D + I) / N))`, N là tổng token của câu đích; S/D/I theo word-level Levenshtein, không dùng cho câu trả lời tự do. Đưa nhãn `Text recognition match`, không phải `Pronunciation`.
- **Pronunciation accuracy (có thể null)**: chỉ tính từ engine đánh giá phát âm chuyên dụng có dữ liệu phù hợp, công khai tên model/provider, version, accent và giới hạn. Nếu không có: hiển thị `Chưa có chấm điểm phát âm chi tiết`.

## STT confidence
Google STT confidence mô tả mức tự tin về kết quả nhận dạng, không phải đánh giá người học phát âm chuẩn. Không nhân 100 để đổi ra điểm phát âm. Word timestamps và confidence có thể vắng mặt; không yêu cầu mặc định chúng luôn có.

## Chấm để hướng dẫn học
- Speech not detected -> `insufficient_audio`, khuyên thử mic lại; không trừ điểm.
- Transcript khác -> đánh dấu từ có khả năng thiếu/sai, gợi ý nghe lại bằng TTS, tự ghi âm và so sánh; không xác nhận một âm vị cụ thể nếu chưa có assessor.
- STT transcript khớp -> nội dung dễ được nhận ra; chưa đủ kết luận ngữ điệu/trọng âm chuẩn.
- Nếu có assessor: trả về `overall`, `phonemes`, `stress`, `rhythm`, `fluency` chỉ nếu có kết quả thực và chứng cứ hỗ trợ; không bịa trường.
- Khuyến khích 2–3 lượt thử; lưu lịch sử cải thiện, không gán nhãn tiêu cực 'phát âm sai hoàn toàn'.

## Cẩn trọng IPA
IPA do tài liệu biên soạn theo accent US/UK; không tự sinh IPA không kiểm chứng. Các âm khó cho người Việt: /θ/, /ð/, /ɪ/, /iː/, /ʃ/, âm cuối /s/ /z/ /t/ /d/, nối âm, word stress, intonation; khuyến nghị cặp minimal pairs.

## Chấm tổng quan Speaking
Tách `comprehensibility`, `fluency`, `lexical_range`, `grammar`, `task_completion`, `pronunciation`; phần có máy tự động phải gắn dấu `estimated` và nêu nguồn. Cấp độ C1 phải được kiểm tra qua đối thoại tự nhiên; không kết luận C1 từ vài lần đọc câu mẫu.
