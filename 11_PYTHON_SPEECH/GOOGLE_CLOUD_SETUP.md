# Kết nối Google Cloud với Hiwamari

**Luyện nói** nhận dạng bản ghi trên máy bằng Vosk theo mặc định. Bạn có thể kết nối Google Cloud Speech-to-Text để kiểm tra lại bản ghi và Cloud Translation để dịch bản chép sang tiếng Việt. Máy chủ Python gọi API qua Application Default Credentials (ADC) khi bạn yêu cầu.

## Thiết lập một lần trên Windows

1. Đăng nhập Google Cloud, chọn dự án của bạn và liên kết tài khoản thanh toán của dự án. Bạn cần quyền bật dịch vụ và dùng hạn mức API của dự án. [Google Cloud Console](https://console.cloud.google.com/)
2. Cài Google Cloud CLI nếu lệnh `gcloud` chưa có. Sau khi cài, mở cửa sổ PowerShell mới. [Cài đặt Google Cloud CLI](https://docs.cloud.google.com/sdk/docs/install)
3. Chạy các lệnh dưới đây từ thư mục `English`. Thay `YOUR_PROJECT_ID` bằng mã dự án. Hai lệnh đăng nhập sẽ mở trình duyệt để bạn xác nhận bằng tài khoản Google của mình.

```powershell
py -m pip install -r 11_PYTHON_SPEECH/requirements.txt
$HiwamariProjectId = "YOUR_PROJECT_ID"
gcloud auth login
gcloud services enable speech.googleapis.com translate.googleapis.com --project=$HiwamariProjectId
gcloud auth application-default login --disable-quota-project
gcloud auth application-default set-quota-project $HiwamariProjectId
```

4. Đóng cửa sổ Hiwamari đang chạy và nhấp đúp `Start-Hiwamari.cmd`. Mở một bài, vào **Luyện nói** và thu âm. Mở **Kiểm tra bằng Google Cloud**, chọn ô cho phép gửi và bấm **Gửi bản ghi để đối chiếu**. Khi Google cung cấp mốc thời gian, bạn có thể nghe lại từng từ từ bảng kết quả.

Nếu đã được quản trị viên cấp tệp xác thực cho dự án, có thể đặt `GOOGLE_APPLICATION_CREDENTIALS` thành đường dẫn tệp trên máy. Đặt tệp ngoài thư mục `English` và giữ thông tin xác thực trên máy của bạn. [Google Application Default Credentials](https://docs.cloud.google.com/docs/authentication/provide-credentials-adc)

## API sử dụng

- [Cloud Speech-to-Text REST v1](https://docs.cloud.google.com/speech-to-text/docs/reference/rest/v1/speech/recognize) nhận WAV tiếng Anh với mốc thời gian theo từ khi có.
- [Cloud Translation Basic REST v2](https://docs.cloud.google.com/translate/docs/reference/rest/v2/translate) nhận văn bản thuần và dịch Anh–Việt.
