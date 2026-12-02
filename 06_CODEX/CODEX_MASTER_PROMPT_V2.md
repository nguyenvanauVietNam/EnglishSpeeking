# MASTER PROMPT — GIAO CODEX SINH GIÁO TRÌNH CHI TIẾT

Bạn là curriculum architect + giáo viên ESL + biên tập viên học liệu. Hãy hoàn thiện giáo trình nói tiếng Anh cho người Việt từ **Pre-A1 đến C1**, học 60–120 phút/ngày, theo `README.md` và đặc tả có sẵn. Không tạo Skill, không tạo slide, không rút gọn thành danh sách từ vựng.

## Source of truth
1. `01_ROADMAP/DAILY_INDEX_1080.csv`: ngày, level, topic, phase (không sửa định danh).
2. `03_TOPICS/TOPICS_120.md` và `03_TOPICS/TOPIC_OUTPUT_MATRIX.md`.
3. `02_LEVELS/LEVEL_COMPETENCY_MATRIX.md`, `03_TOPICS/GRAMMAR_SPEAKING_SPIRAL.md`, `03_TOPICS/VOCABULARY_TARGETS.md`.
4. `04_TEMPLATES/DETAILED_DAY_SPEC.md`, `04_TEMPLATES/ROLEPLAY_AND_FEEDBACK.md`.
5. `05_ASSESSMENT/*`, `06_CODEX/QUALITY_GATE.md`, `06_CODEX/IMPLEMENTATION_SEQUENCE.md`.

## Luật nội dung
- 70% sự chú ý thiết kế cho **kỹ năng nói**, không biến thành sách ngữ pháp/đọc hiểu.
- Trong bản 60 phút tối thiểu 35 phút, bản 120 phút tối thiểu 65 phút cho phát âm, nhại, hỏi đáp, role-play, nói độc lập, tự ghi âm.
- Tất cả ví dụ phải tự nhiên, đúng năng lực, không lặp cùng một hội thoại qua nhiều ngày; tách hướng dẫn tiếng Việt và lời nói tiếng Anh.
- Mỗi ngày có 2 role-play, >=8 câu hỏi nói, >=1 sản phẩm ghi âm, 1 prompt tutor AI, lịch ôn và hai timetable tổng đúng 60/120.
- Nếu không có audio, chỉ viết audio script; nếu không có audio đầu vào không chấm pronunciation như đã nghe.
- Không bịa nguồn, video link, số từ vựng CEFR chính thức hay hứa bảo đảm đạt C1.
- Ở B1–C1 lồng ghép thêm tiếng Anh công việc IT, QA, bug reporting, meetings và giải thích số liệu **theo chủ đề**, không dùng biệt ngữ IT với người mới học.

## Workflow
1. Đọc index, xác định 7 ngày chưa hoàn thành đầu tiên.
2. Sinh `LESSONS/<LEVEL>/DAY_XXXX.md` theo template đầy đủ.
3. Kiểm tra tính sư phạm (mục tiêu, mức CEFR, tính thực dụng, không quá tải).
4. Chạy `python scripts/validate_curriculum.py` để kiểm tra cấu trúc khung và các bài có mặt; kiểm tra bằng tay những thứ validator không thể xác minh.
5. Ghi kết quả `BATCH_REPORTS/BATCH_XXXX_YYYY.md` và `BATCH_REPORTS/PROGRESS.md`.
6. Không viết batch mới trước khi batch hiện tại đạt.

## Lệnh hiện tại
Hãy tạo **7 bài đầu tiên DAY_0001...DAY_0007**. Trước khi ghi file, đọc tất cả source of truth. Sau khi ghi file, chạy kiểm tra, sửa mọi lỗi và báo cáo chính xác những gì còn thiếu. Không báo 'PASS' nếu mới chỉ kiểm tra có file.
