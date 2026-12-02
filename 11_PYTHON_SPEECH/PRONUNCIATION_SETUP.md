# Điểm đọc và điểm phát âm của Hiwamari

Khi mở `index.html`, bạn có thể đọc học liệu, nghe MP3 và dùng Sổ tay. Để bật micro, chạy `Start-Hiwamari.ps1`.

## Điểm đọc trên máy

Vosk nhận dạng bản thu. Hiwamari đối chiếu từng từ với câu mẫu và tính điểm đọc trên thang 100 từ số từ khác, thêm hoặc thiếu. Bảng cho phép nghe lại đoạn đã thu và nghe từ mẫu bằng giọng đọc cài trên máy, nếu có. Với giọng Anh–Mỹ, nếu hai từ khác nhau chỉ ở một âm theo từ điển Carnegie Mellon, bảng hiện cặp âm để bạn thử luyện. Từ điển chỉ so sánh cách đọc của hai từ. [Carnegie Mellon Pronouncing Dictionary](https://github.com/cmusphinx/cmudict)

## Chấm âm vị bằng Azure Speech

1. Dùng một tài nguyên Azure Speech có quyền thực hiện Pronunciation Assessment. Sao chép tên tài nguyên và khóa ở phần **Keys and Endpoint** trong Azure Portal. [Tài liệu Azure Speech](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-pronunciation-assessment)
2. Dừng phiên Hiwamari đang chạy bằng Ctrl+C. Trong cửa sổ PowerShell dùng để mở lại Hiwamari, nhập tên tài nguyên và khóa bằng các lệnh sau. Khi được hỏi, nhập khóa ở máy của bạn.

```powershell
$env:HIWAMARI_AZURE_SPEECH_RESOURCE = Read-Host 'Ten tai nguyen Azure Speech'
$secret = Read-Host 'Khoa Azure Speech' -AsSecureString
$env:HIWAMARI_AZURE_SPEECH_KEY = [System.Net.NetworkCredential]::new('', $secret).Password
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\Start-Hiwamari.ps1
```

3. Chọn **Anh–Mỹ** và thu một câu tối đa 30 giây. Mở **Chấm phát âm từng âm**, xác nhận gửi bản ghi tới Azure Speech rồi bấm **Chấm phát âm bản ghi**.
4. Đọc điểm phát âm và xem từ, âm có điểm thấp. Khi dịch vụ trả mốc thời gian, nút phát lại sẽ mở đúng đoạn thu tương ứng.

Khóa được đọc từ môi trường tiến trình. Các đợt chấm phát âm sử dụng hạn mức của tài nguyên Azure Speech. [Định dạng yêu cầu và kết quả Azure](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/rest-speech-to-text-short)
