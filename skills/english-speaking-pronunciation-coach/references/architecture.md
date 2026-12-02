# Python backend — API contracts và luồng dữ liệu

## Stack gợi ý
Python 3.11+, FastAPI, Uvicorn, Pydantic, `google-cloud-speech`, `google-cloud-translate`, `python-multipart`, optional `ffmpeg` for MediaRecorder WebM/Opus -> PCM WAV/FLAC. Dependencies phải pin theo phiên bản được kiểm chứng khi Codex triển khai.

## `GET /api/health`
Response: `{"status":"ok","stt_provider":"google|mock|disabled","translation_provider":"google|mock|disabled"}` (không lộ credential/project ID).

## `POST /api/speech/assess` (multipart/form-data)
- `audio`: file audio, MIME whitelist `audio/webm`, `audio/ogg`, `audio/wav`, `audio/mp4` tùy browser/backend decoder; validate content thực tế, không tin filename.
- `target_text`: 1–300 ký tự; `locale`: `en-US` hoặc `en-GB`; `lesson_id`, `exercise_id`: ID an toàn; `consent_to_cloud`: boolean.
- Browser chỉ upload khi user bấm **Đánh giá**, hiển thị minh bạch khi dữ liệu đi ra cloud.
- Backend: validate file size <= 10 MiB, duration <= 45 seconds, audio streams count; transcode hợp lệ; recognition; normalize; align; quality gate; feedback; respond; delete temporary audio.

Success response (schema tham khảo):
```json
{
  "status":"assessed",
  "mode":"transcript_match_only",
  "target_text":"I would like a cup of tea.",
  "recognized_text":"I would like a cup tea",
  "metrics":{"word_error_rate":0.167,"content_match_percent":83.3,"stt_confidence":0.91},
  "word_alignment":[{"target":"of","recognized":null,"issue":"missing"}],
  "feedback_vi":["Máy chưa nhận ra từ 'of'. Hãy nghe mẫu và thử lại; kết quả này chưa đủ để kết luận bạn phát âm sai âm /əv/."],
  "pronunciation":{"available":false,"score":null,"phoneme_details":[]},
  "notice":"Chỉ đánh giá khớp nội dung transcript; chưa chấm chính xác phát âm âm vị."
}
```

`status`: `assessed|insufficient_audio|unable_to_assess|provider_unavailable|invalid_input`. `mode`: `transcript_match_only|phoneme_assessed`. Chỉ mode phoneme_assessed với assessor đủ năng lực mới trả pronunciation.score.

## `POST /api/translate` (JSON)
Request: `{"text":"Could you repeat that?","source_language":"en","target_language":"vi","context":"lesson"}`. Response: `{"translated_text":"Bạn có thể nhắc lại không?","provider":"google-cloud-translation","cached":false}`. Limit 2000 chars/request; validate language whitelist; output sanitize; server-side caching with TTL.

## `GET /api/lesson/{lesson_id}`
Đọc HTML/JSON sinh từ file `.md` (backend không cần bắt buộc nếu static build); không cho path traversal. Markdown luôn là dữ liệu gốc, HTML là derived artifact.

## Xử lý microphone
Dùng `navigator.mediaDevices.getUserMedia` trong secure context (`https` hoặc `localhost`); `MediaRecorder.isTypeSupported()` để chọn codec; có Stop, Replay, Retry; giới hạn độ dài; phản hồi khi permission denied/no microphone/silent audio/network timeout. Backend không tin header MIME, phải kiểm tra nội dung audio.

## Sai sót ngữ nghĩa
Với free speaking, không ép một câu đúng duy nhất; chấm mức độ đáp ứng câu hỏi riêng và KHÔNG dùng WER với free-response như điểm phát âm. Nếu nhiều câu trả lời hợp lệ, cho phép target alternatives hoặc chế độ chỉ thu âm và gợi ý sửa.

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
