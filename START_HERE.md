# START HERE - Codex implementation entrypoint

## Muc tieu
Trien khai mot website hoc noi tieng Anh Pre-A1 den C1, 1080 buoi hoc voi 1-2 gio/ngay, su dung Markdown lam noi dung goc, giao dien HTML, Python FastAPI cho nhan dang giong noi, va dich Anh-Viet qua Google Cloud Translation API.

> Day la bo dac ta va skill cho AI implement, KHONG phai ung dung hoan chinh hay 1080 giao an hoan thien.

## Thu tu doc bat buoc
1. `README.md` va `00_START/README_CHO_CODEX.md`.
2. `06_CODEX/MASTER_PROMPT_V4_SPEECH_PYTHON.md`.
3. `skills/english-speaking-pronunciation-coach/SKILL.md`.
4. `11_PYTHON_SPEECH/ARCHITECTURE_AND_ENDPOINTS.md`, `SCORING_CONTRACT.md`, `AUDIO_PRIVACY_SECURITY.md`, `GOOGLE_CLOUD_SETUP.md`, `TEST_PLAN.md`.
5. `10_HTML_SITE/HTML_PRODUCT_SPEC.md`, `V4_SPEAKING_LAB_UI.md`, `MD_AUTHORING_SCHEMA.md`.
6. `01_ROADMAP/DAILY_INDEX_1080.csv`, `03_TOPICS/TOPICS_120.md`, `04_TEMPLATES/DAILY_LESSON_TEMPLATE.md`, `09_NOTES/README_NOTES.md`.

## Trien khai theo giai doan
- Giai doan 1: Phan tich tai lieu, liet ke yeu cau, thiet ke cau truc du an va backend mock.
- Giai doan 2: Xay dung HTML responsive, Markdown parser, 7 bai Pre-A1, flashcards, role-play, notes, tien do.
- Giai doan 3: FastAPI nhan audio tu microphone, STT tra transcript, so sanh noi dung va xu ly loi; khong xem STT confidence la diem phat am IPA.
- Giai doan 4: Tich hop Google Cloud Speech-to-Text va Cloud Translation qua backend, dung credentials luu tren server, khong dat trong HTML/JS.
- Giai doan 5: Viet kiem thu, bao cao ket qua, huong dan Windows setup, tiep tuc tao theo batch 7 ngay.

## Tieu chi chuyen giao
- Web co the hoc demo 7 ngay; UI co che do 60/120 phut.
- Microphone duoc xin quyen ro rang, co che do mock khi khong co Google credentials.
- Nhan dang giong noi va danh gia do khop transcript; KHONG khang dinh danh gia chinh xac tung am neu chua co engine pronunciation assessment duoc kiem chung.
- Nguoi dung co the xem, sua, export notes; tien do khong bi ghi de khi build lai.
- Co test PASS/FAIL va README huong dan chay.

## Prompt de dua cho Codex
Doc START_HERE.md va cac tai lieu tham chieu theo thu tu. Implement website Markdown -> HTML + Python FastAPI de hoc noi Pre-A1 -> C1, Google Cloud STT va Translation co mock fallback, uu tien giao dien va 7 bai hoc dau tien. Bao cao tinh trang tung tinh nang va phan biet chuc nang da chay that voi mock/placeholder. Khong tao hang loat 1080 bai khi chua qua quality gate.
