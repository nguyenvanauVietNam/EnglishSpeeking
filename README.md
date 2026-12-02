# Hiwamari · Học tiếng Anh và luyện nói hướng tới C2

## Bản web trên GitHub Pages

[Mở Hiwamari](https://nguyenvanauvietnam.github.io/EnglishSpeeking/) · [Tải bản web trong GitHub Releases](https://github.com/nguyenvanauVietNam/EnglishSpeeking/releases)

Bản web có 1.080 bài, MP3 hội thoại, từ vựng và Sổ tay. Trình duyệt hỗ trợ micro có thể thu âm và nghe lại. Để chấm điểm đọc hoặc phát âm tự động, dùng bản chạy trên Windows theo hướng dẫn bên dưới. Nếu đã học trên máy, hãy xuất bản sao JSON từ Sổ tay rồi nhập vào Sổ tay trên GitHub Pages.

Khi đẩy lên nhánh `main`, GitHub Actions kiểm tra bài học và cập nhật GitHub Pages. Trong **Settings → Pages → Source**, chọn **GitHub Actions** cho lần thiết lập đầu tiên. Sau khi đã đẩy nhánh, đẩy tag phiên bản bằng một lệnh Git riêng để tạo GitHub Release kèm `Hiwamari-GitHub-Pages.zip`.

Để tạo ZIP trên Windows, chạy từ thư mục dự án.

```powershell
py scripts/build_html.py
py scripts/verify_published.py
py scripts/package_pages.py
```

ZIP nằm trong thư mục `dist`. Giải nén và mở `index.html` để học, hoặc phục vụ thư mục giải nén qua HTTPS để dùng thu âm.

## Cài đặt và chạy thử trên Windows

### Bước 1 · Tải và cài Python

Để dùng micro, máy cần **CPython 3.11–3.15 bản tiêu chuẩn cho Windows x64**. Nếu máy đã có một phiên bản phù hợp, chuyển sang bước 2. Nếu cài mới, tải **Python Install Manager** từ Python.org, mở tệp cài đặt và chọn **Install**. [Tải Python cho Windows](https://www.python.org/downloads/windows/)

Mở cửa sổ PowerShell mới rồi chạy hai lệnh dưới đây. Lệnh thứ hai in phiên bản và kiến trúc. Với bản này, kết quả sẽ có dạng `3.14.x win-amd64`. [Hướng dẫn cài Python trên Windows](https://docs.python.org/3.14/using/windows.html)

```powershell
py install 3.14
py -3.14 -c "import sys, sysconfig; print(sys.version.split()[0], sysconfig.get_platform())"
```

### Bước 2 · Giải nén Hiwamari

Trong File Explorer, nhấp chuột phải vào `Hiwamari-Windows-x64.zip`, chọn **Extract All / Giải nén tất cả**, rồi mở thư mục `Hiwamari` vừa giải nén. Thư mục đúng có `index.html`, `Start-Hiwamari.ps1`, `LESSONS` và `wheelhouse`.

### Bước 3 · Chạy ứng dụng

Trong thư mục đó, gõ `powershell` vào thanh địa chỉ của File Explorer và nhấn Enter. Chạy lệnh sau trong cửa sổ vừa mở.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\Start-Hiwamari.ps1
```

Lần đầu, script tự tìm Python phù hợp, tạo môi trường riêng và cài các gói có sẵn trong ZIP. Những lần sau script dùng lại môi trường này. Khi PowerShell hiện `Hiwamari: http://127.0.0.1:8000/`, trình duyệt sẽ mở ứng dụng. Bạn có thể nhập địa chỉ đó trong Edge hoặc Chrome. Nhập **tên người học** ở màn hình chào mừng. Giữ PowerShell mở khi học. Để dừng máy chủ, nhấn **Ctrl+C**.

### Bước 4 · Thử bài A1 và micro

1. Trong Hiwamari, chọn **Học cấp tốc A1** và mở **Ngày 0091**. Bấm **Nghe hội thoại** để thử MP3.
2. Trong phần từ vựng, tìm `I live nearby.` và bấm **Luyện câu này**. Bấm nút micro **Đọc và kiểm tra** rồi chọn **Cho phép** khi trình duyệt hỏi quyền micro.
3. Khi thấy **Đang nghe**, đọc `I live nearby.` rồi dừng. Hiwamari hiện **điểm đọc trên 100** và bảng đối chiếu từng từ. Bạn có thể nghe lại bản thu và lưu điểm vào Sổ tay.

Điểm đọc dựa trên từ máy nhận dạng. Chấm điểm phát âm theo từng âm dùng tùy chọn Azure Speech. [Hướng dẫn chấm phát âm](11_PYTHON_SPEECH/PRONUNCIATION_SETUP.md)

### Học trực tiếp bằng HTML

Trên máy chưa cài Python, giải nén ZIP rồi nhấp đúp `index.html`. Bạn có thể mở bài, nghe MP3 và dùng Sổ tay ngay trong Edge hoặc Chrome. Khi muốn bật micro, làm theo bước 1–4. [Xử lý lỗi cài đặt và chuyển Sổ tay](10_HTML_SITE/BUILD_RUN_GUIDE.md)

## Học trong Hiwamari

**Sổ tay** lưu tên, ghi chú, bài viết, từ vựng và tiến độ trong trình duyệt. Ghi chú và bài viết tự lưu khi bạn nhập. Khi mở lại trang chính, Hiwamari tiếp tục bài đang học hoặc bài chưa hoàn thành kế tiếp. **Góc học tập** mở lại mục ghi chú của bài và hiển thị ghi chú gần nhất từ bài khác.

Để bắt đầu lại, vào **Sổ tay → Xóa tên và dữ liệu học**. Hiwamari liệt kê dữ liệu sẽ bị xóa và chờ bạn xác nhận. Có thể xuất bản sao JSON trong Sổ tay trước khi đặt lại hoặc khi chuyển máy.

Trong **Luyện nói**, chọn một câu, bấm biểu tượng micro và đợi báo đang nghe rồi đọc. Khi bạn dừng nói, bộ nhận dạng trên máy hiện điểm đọc trên 100 và đánh dấu từng từ cần nghe lại. Với giọng Anh–Mỹ, các cặp từ chỉ khác một âm có thêm gợi ý luyện âm từ từ điển. Điểm phát âm theo từng âm dùng Azure Speech nếu được cấu hình. [Điểm đọc và điểm phát âm](11_PYTHON_SPEECH/PRONUNCIATION_SETUP.md) · [Thiết lập Google Cloud](11_PYTHON_SPEECH/GOOGLE_CLOUD_SETUP.md)

Chọn **Học cấp tốc A1** ở trang chủ để vào thẳng bài A1. Mỗi chủ đề có 12 mục từ và cụm từ bổ sung. Mỗi bài chọn bốn mục để học trước. Nút **Luyện câu này** đưa câu ví dụ vào phần đọc bằng micro. [Bộ từ vựng A1](LESSONS/A1/VOCABULARY_SPRINT.md)

Mục **Chủ đề** đưa ra một nhiệm vụ nói riêng và liên kết đến nhóm từ của mỗi chủ đề. Trong **Từ vựng**, chọn mục tiêu từ 1.500 đến 3.000 mục, ghi chú bằng câu của mình rồi đánh dấu **Dùng được khi nói**. Mỗi mục được tính một lần dù xuất hiện ở nhiều bài. Bộ từ có sẵn có thể mở rộng bằng những cụm bạn gặp khi nghe, đọc và trò chuyện. Bản sao JSON và tệp ghi chú Markdown trong **Sổ tay** đều bao gồm từ bạn đã lưu.

Mục **Luyện C2** có tám tình huống bổ sung sau C1, tập trung vào sắc thái, diễn đạt lại, thảo luận tự nhiên và sửa lời khi bị chất vấn. Mục tiêu từ vựng giúp theo dõi tiến độ cá nhân. Năng lực nói C2 được đánh giá theo cách dùng ngôn ngữ trong thực tế. [Tiêu chí nói CEFR](https://www.coe.int/en/web/common-european-framework-reference-languages/table-3-cefr-3.3-common-reference-levels-qualitative-aspects-of-spoken-language-use)

Lộ trình có 1.080 bài qua sáu cấp độ. Các ngày cùng chủ đề có thể dùng chung hội thoại để luyện mục tiêu và tình huống khác nhau. Sổ tay lưu trong trình duyệt và hỗ trợ sao lưu JSON. [Môi trường chạy và cập nhật học liệu](10_HTML_SITE/BUILD_RUN_GUIDE.md)

## Đặc tả gốc

Lịch học có hai lựa chọn **60 hoặc 120 phút/ngày**, chia thời gian cho nghe, nói, đọc, viết và tự đánh giá.

## Quy mô
- 1.080 buổi: Pre-A1 90, A1 150, A2 180, B1 210, B2 240, C1 210.
- 120 chủ đề, 155 tuần (tuần cuối chỉ 2 ngày).
- `01_ROADMAP/DAILY_INDEX_1080.md` và `.csv`: map **đủ từng ngày** để Codex tạo nội dung.
- 60/120 phút là **hai lựa chọn**, không cộng dồn; ngày học có thể giãn/ôn lại tùy năng lực.

## Các file quan trọng
- `00_START/LEARNING_CONTRACT.md`: mục tiêu và thời lượng học.
- `01_ROADMAP/WEEKLY_PLAN_155_WEEKS.md`: 155 tuần.
- `01_ROADMAP/DAILY_INDEX_1080.csv`: index từng ngày cho máy đọc.
- `03_TOPICS/TOPIC_OUTPUT_MATRIX.md`: 120 chủ đề + đầu ra.
- `03_TOPICS/GRAMMAR_SPEAKING_SPIRAL.md`: ngữ pháp để nói.
- `04_TEMPLATES/DETAILED_DAY_SPEC.md`: mẫu bắt buộc mỗi ngày.
- `05_ASSESSMENT/EXAM_PACK_TEMPLATE.md`: bài đánh giá cuối cấp.
- `06_CODEX/CODEX_MASTER_PROMPT_V2.md`: hướng dẫn chạy Codex.
- `scripts/validate_curriculum.py`: kiểm tra khung + cấu trúc file ngày, không thay thế kiểm duyệt sư phạm.

**Lưu ý:** CEFR mô tả năng lực, không quy định một bộ 120 chủ đề, 1.080 ngày hay 10.000 từ để đạt C1. Hãy dùng bài kiểm tra thực tế để quyết định tiến độ.


