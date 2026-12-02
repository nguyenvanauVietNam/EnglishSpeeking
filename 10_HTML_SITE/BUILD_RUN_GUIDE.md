# Môi trường chạy Hiwamari

## Cài và thử ứng dụng

README đi qua từng bước tải Python, giải nén ZIP, mở Hiwamari và thử micro trong bài A1. [Hướng dẫn cài đặt và chạy thử](../README.md#cài-đặt-và-chạy-thử-trên-windows)

## Xử lý lỗi cài đặt

- **Không tìm thấy Python.** Mở PowerShell mới và chạy `py --version` hoặc `python --version`. Hiwamari hỗ trợ CPython 3.11–3.15 bản Windows x64 tiêu chuẩn.
- **Không tìm thấy script hoặc học liệu.** Giải nén toàn bộ ZIP rồi kiểm tra thư mục hiện tại có `Start-Hiwamari.ps1` và `index.html`.
- **Windows chặn script vừa tải.** Sau khi xác nhận tệp thuộc gói Hiwamari của bạn, bỏ chặn script rồi chạy lại trong PowerShell.

```powershell
Unblock-File -LiteralPath .\Start-Hiwamari.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\Start-Hiwamari.ps1
```

- **Cổng 8000 đang bận.** Thêm `-Port 8080` vào cuối lệnh và mở địa chỉ `http://127.0.0.1:8080/`.
- **Micro chưa được cấp quyền.** Mở trang từ địa chỉ máy chủ Python. Trong Edge hoặc Chrome, mở quyền của trang ở thanh địa chỉ, chọn **Cho phép** cho microphone và tải lại trang.

Có thể thêm `-NoBrowser` để chỉ chạy máy chủ, hoặc `-SetupOnly` để chỉ chuẩn bị môi trường Python.

## Học từ tệp

Giải nén toàn bộ gói Hiwamari và mở `index.html` bằng Edge hoặc Chrome. Giữ nguyên vị trí của `10_HTML_SITE/` và `LESSONS/` để giao diện, ảnh, audio MP3 và các trang bài riêng hoạt động. Có thể học và nghe MP3 ở chế độ này khi ngoại tuyến.

Audio hội thoại là giọng tổng hợp tiếng Anh, phát từ tệp MP3 đi kèm. Dùng **Hide transcript** để nghe trước khi đọc hoặc **Hide Vietnamese** để chỉ xem câu tiếng Anh. Sổ tay lưu theo trình duyệt và địa chỉ mở trang. Dùng **Xuất bản sao JSON** rồi **Nhập bản sao JSON** ở máy mới. Nút **Save to notebook** có trong phòng học chính.

Mỗi ngày có một tệp riêng trong `10_HTML_SITE/audio/by_day/`, ví dụ `DAY_0001.mp3`. Các ngày dùng cùng hội thoại có cùng nội dung âm thanh. Tra tên bài theo ngày trong `10_HTML_SITE/audio/audio_index.csv`.

## Mở trực tiếp bằng Python

Nếu đã cài các gói Python cho Hiwamari, bạn có thể chạy máy chủ trực tiếp bằng lệnh dưới đây. Ứng dụng mở ở `http://127.0.0.1:8000/`. Dừng bằng Ctrl+C.

```powershell
py scripts/serve_english.py --open
```

Trong mỗi bài, **Luyện nói** có nút nghe câu mẫu bằng giọng đọc cài trên máy và mục chọn Anh–Mỹ hoặc Anh–Anh. Bấm micro, đợi báo đang nghe rồi đọc. Ứng dụng tự đối chiếu khi bạn ngừng nói. Trong môi trường ồn, bấm lại nút micro để kết thúc lượt đọc. Điểm đọc trên 100 và các từ cần luyện có thể lưu vào Sổ tay. Chấm điểm phát âm theo âm vị dùng tùy chọn Azure Speech. [Điểm đọc và điểm phát âm](../11_PYTHON_SPEECH/PRONUNCIATION_SETUP.md)

Trong bản ZIP, bộ nhận dạng tiếng Anh Vosk dùng mô hình trong `11_PYTHON_SPEECH/models/vosk-model-small-en-us-0.15`. Khi chạy script từ mã nguồn thiếu thư mục `wheelhouse`, script lấy gói Python từ PyPI. [Mô hình tiếng Anh của Vosk](https://alphacephei.com/vosk/models)

Để dùng thêm nhận dạng và dịch bản chép qua Google, kết nối dự án Google Cloud. Ứng dụng chỉ gửi bản ghi khi bạn xác nhận và bấm gửi trong mục **Kiểm tra bằng Google Cloud**. [Thiết lập Google Cloud](../11_PYTHON_SPEECH/GOOGLE_CLOUD_SETUP.md)

Tên người học, ghi chú và tiến độ gắn với trình duyệt và địa chỉ đã dùng để mở trang. Nếu chuyển từ `index.html` sang `http://127.0.0.1:8000/` hoặc sang máy khác, dùng **Xuất bản sao JSON** ở nơi cũ rồi **Nhập bản sao JSON** ở nơi mới. Hiwamari tự mở lại bài đang học hoặc bài chưa hoàn thành kế tiếp khi vào lại trang chính. Mục **Sổ tay → Xóa tên và dữ liệu học** yêu cầu xác nhận trước khi đặt lại dữ liệu tại địa chỉ đang mở.

## Cập nhật học liệu

Sửa bản Markdown trong `LESSONS/<LEVEL>/DAY_XXXX.md`, rồi xuất lại HTML và kiểm tra.

```sh
python scripts/build_html.py
python scripts/verify_published.py
python scripts/validate_curriculum.py
```

Khi đổi câu **tiếng Anh** trong hội thoại, tạo audio mới trước khi xuất HTML. Bước biên soạn audio dùng Windows PowerShell, giọng tiếng Anh (Hoa Kỳ) cài trong Windows và gói `imageio-ffmpeg`. Máy dùng bộ MP3 đã tạo sẵn có thể bỏ qua bước này.

```powershell
python -m pip install imageio-ffmpeg
python scripts/build_audio.py
```

Kiểm tra chi tiết từng bài được ghi trong `BATCH_REPORTS/lesson_inventory.csv`.

Để đóng gói lại, chạy `py -B scripts/package_hiwamari.py --wheelhouse .\wheelhouse` từ thư mục đã giải nén. Công cụ tạo `dist/Hiwamari-Windows-x64.zip` và kiểm tra toàn vẹn trước khi lưu.

Danh mục chủ đề, khoảng ngày và tên cấp độ được đối chiếu khi dựng web. Sửa mục tiêu nói trong `03_TOPICS/speaking_goals.tsv`, bộ từ theo chủ đề trong `03_TOPICS/active_vocabulary.tsv` hoặc `LESSONS/A1/VOCABULARY_SPRINT.md`, và các tình huống C2 trong `05_ASSESSMENT/c2_speaking.tsv`.

## Ảnh minh họa

Ảnh `scenes/hiwamari-home.png` được tạo bằng ImageGen theo phong cách hoạt hình gouache. Hai bạn gấu mèo và thỏ học cạnh cửa sổ nhìn ra vườn hướng dương, với sắc vàng, xanh ô liu và kem. `cartoon-speaking.png` minh họa bạn gấu mèo đeo tai nghe nói vào micro. `cartoon-scenes.png` là lưới 4×4 minh họa các bối cảnh từ lớp học, gia đình đến cửa hàng, nhà ga và công viên.
