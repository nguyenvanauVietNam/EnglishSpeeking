# KẾ HOẠCH CODEX THỰC THI THEO BATCH

## Phase 0 — Audit khung
1. Đọc các file nền, `DAILY_INDEX_1080.csv`, và `TOPIC_OUTPUT_MATRIX.md`.
2. Kiểm tra đủ 1.080 ngày không trùng/khuyết, 120 chủ đề, 6 cấp, đúng khoảng ngày.
3. Tạo `LESSONS/<LEVEL>/`, `BATCH_REPORTS/`, `ASSESSMENTS/`, `AUDIO_SCRIPTS/` nếu cần.

## Phase 1 — Nguyên mẫu 7 ngày
1. Tạo `DAY_0001` đến `DAY_0007` theo `DETAILED_DAY_SPEC.md`.
2. Chạy validator, kiểm tra ngôn ngữ và nhiệm vụ nói thủ công.
3. Tạo báo cáo batch: file, ngày, thời lượng, thông tin mới, lỗi, mức sẵn sàng.

## Phase 2 — Mỗi batch 7 ngày
- Tìm 7 ngày TODO đầu tiên, không được nhảy cấp.
- Thực hiện 7 ngày; mỗi ngày lấy dữ liệu cố định từ daily index.
- Ngày review (day % 7 == 0) không ép từ mới.
- Cập nhật tracking status DONE chỉ khi vượt toàn bộ quality gate.
- Batch không đạt thì sửa chính batch đó trước, không viết tiếp.

## Phase 3 — Kết thúc mỗi cấp
- Gói đề thi, role-play mẫu, phần hướng dẫn giám khảo, rubric, 14–30 ngày phụ đạo nếu chưa đạt.
- Chạy kiểm tra trùng lặp hội thoại/chủ đề xuyên cấp; tăng độ khó có kiểm soát.

## Sổ tay để Codex ghi tiến độ
`BATCH_REPORTS/PROGRESS.md` ghi ngày đã hoàn thành, file, tình trạng QC, quyết định còn thiếu.
