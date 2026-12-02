"""Local Hiwamari server and optional cloud speech integrations."""

import argparse
import base64
import io
import json
import os
import re
import threading
import wave
import webbrowser
from email import policy
from email.parser import BytesParser
from functools import lru_cache
from html import unescape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from importlib.util import find_spec
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SCOPE = "https://www.googleapis.com/auth/cloud-platform"
LOCALES = {"en-US", "en-GB"}
NOTICE = "Điểm đọc dựa trên từ máy nhận dạng. Gợi ý cặp âm dựa trên từ điển Anh–Mỹ."
LOCAL_MODEL = ROOT / "11_PYTHON_SPEECH/models/vosk-model-small-en-us-0.15"
PHONE_DICTIONARY = ROOT / "11_PYTHON_SPEECH/dictionaries/cmudict.txt"
MODEL_LOCK = threading.Lock()
IPA = dict(zip(
    "AA AE AH AO AW AY B CH D DH EH ER EY F G HH IH IY JH K L M N NG OW OY P R S SH T TH UH UW V W Y Z ZH".split(),
    "ɑ æ ʌ ɔ aʊ aɪ b tʃ d ð ɛ ɝ eɪ f ɡ h ɪ i dʒ k l m n ŋ oʊ ɔɪ p ɹ s ʃ t θ ʊ u v w j z ʒ".split(),
    strict=True,
))


def adc_path():
    config = os.environ.get("CLOUDSDK_CONFIG")
    directory = Path(config) if config else Path(os.environ.get("APPDATA", "~/.config")).expanduser() / "gcloud"
    return directory / "application_default_credentials.json"


class RequestError(Exception):
    def __init__(self, message, code=400, status="invalid_input"):
        super().__init__(message)
        self.code = code
        self.status = status


def cloud_configured():
    explicit = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    return (Path(explicit) if explicit else adc_path()).is_file()


def local_configured():
    return (LOCAL_MODEL / "am/final.mdl").is_file() and find_spec("vosk") is not None


def azure_config():
    resource = os.environ.get("HIWAMARI_AZURE_SPEECH_RESOURCE", "").strip().lower()
    key = os.environ.get("HIWAMARI_AZURE_SPEECH_KEY", "").strip()
    if key and re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?", resource):
        return resource, key
    return None


@lru_cache(maxsize=1)
def vosk_model():
    from vosk import Model, SetLogLevel

    SetLogLevel(-1)
    return Model(str(LOCAL_MODEL))


@lru_cache(maxsize=1)
def credentials():
    from google.auth import default

    return default(scopes=[SCOPE], quota_project_id=os.environ.get("GOOGLE_CLOUD_QUOTA_PROJECT"))


def google_request(url, payload):
    if not cloud_configured():
        raise RequestError("Cần kết nối tài khoản Google Cloud để dùng chức năng này.", 503, "provider_unavailable")
    try:
        from google.auth.exceptions import GoogleAuthError
        from google.auth.transport.requests import AuthorizedSession
        from requests.exceptions import RequestException
    except ImportError as error:
        raise RequestError("Thiếu thư viện Google Cloud. Hãy cài theo hướng dẫn kết nối.", 503, "provider_unavailable") from error
    try:
        auth, _ = credentials()
        with AuthorizedSession(auth, refresh_timeout=10) as session:
            response = session.post(url, json=payload, timeout=25)
            response.raise_for_status()
            return response.json()
    except (GoogleAuthError, RequestException, OSError, ValueError) as error:
        raise RequestError("Google Cloud chưa phản hồi. Kiểm tra kết nối, xác thực và API đã bật.", 503, "provider_unavailable") from error


def words(text):
    return re.findall(r"[^\W_]+(?:['’][^\W_]+)*", text, flags=re.UNICODE)


def normalized(word):
    return word.casefold().replace("’", "'")


@lru_cache(maxsize=1)
def phone_dictionary():
    entries = {}
    if not PHONE_DICTIONARY.is_file():
        return entries
    with PHONE_DICTIONARY.open(encoding="utf8") as source:
        for line in source:
            fields = line.partition(" #")[0].split()
            if len(fields) < 2 or fields[0].startswith(("#", ";")):
                continue
            spelling = re.sub(r"\(\d+\)$", "", fields[0])
            pronunciation = tuple(ipa for phone in fields[1:] if (ipa := phone_symbol(phone)))
            if len(pronunciation) == len(fields) - 1:
                entries.setdefault(spelling, set()).add(pronunciation)
    return entries


def phone_symbol(phone):
    if phone in {"AH0", "ER0"}:
        return "ə" if phone == "AH0" else "ɚ"
    return IPA.get(phone.rstrip("012"))


def one_phone_hint(expected, recognized):
    dictionary = phone_dictionary()
    left = dictionary.get(normalized(expected), ())
    right = dictionary.get(normalized(recognized), ())
    candidates = set()
    for target in left:
        for heard in right:
            if target == heard:
                return {"homophone": True}
            if len(target) == len(heard):
                shifts = [(a, b) for a, b in zip(target, heard) if a != b]
                if len(shifts) == 1:
                    candidates.add(shifts[0])
            elif len(target) == len(heard) + 1:
                candidates.update((phone, "") for i, phone in enumerate(target) if target[:i] + target[i + 1:] == heard)
            elif len(heard) == len(target) + 1:
                candidates.update(("", phone) for i, phone in enumerate(heard) if heard[:i] + heard[i + 1:] == target)
    if len(candidates) == 1:
        target, heard = candidates.pop()
        return {"target": target, "recognized": heard}
    return None


def add_sound_hints(result, locale):
    if locale == "en-US":
        for row in result["word_alignment"]:
            if row["issue"] == "different":
                hint = one_phone_hint(row["target"], row["recognized"])
                if hint:
                    row["sound_hint"] = hint
    return result


def normalize_spoken_names(expected, heard, timings):
    names = set(expected) & {"vyvy", "nicolas"}
    if not names:
        return heard, list(map(normalized, heard)), timings

    display, compared, spans = [], [], []
    i = 0
    while i < len(heard):
        token = normalized(heard[i])
        end = i + 1
        if "vyvy" in names:
            next_token = normalized(heard[end]) if end < len(heard) else ""
            if token in {"v", "vee", "vi"} and next_token == token:
                token, end = "vyvy", end + 1
            elif token in {"vv", "veevee", "vivi"}:
                token = "vyvy"
        if "nicolas" in names and token in {"nicholas", "nikolas", "nickolas"}:
            token = "nicolas"
        display.append(" ".join(heard[i:end]))
        compared.append(token)
        if timings:
            timing = dict(timings[i])
            if end - i == 2 and "end_seconds" in timings[end - 1]:
                timing["end_seconds"] = timings[end - 1]["end_seconds"]
            spans.append(timing)
        i = end
    return display, compared, spans


def alignment(target, recognized, timings=None, *, spoken=False):
    """Align tokens through the minimum-cost word edit path."""
    expected, heard = words(target), words(recognized)
    left, right = list(map(normalized, expected)), list(map(normalized, heard))
    if spoken:
        heard, right, timings = normalize_spoken_names(left, heard, timings)
    costs = [list(range(len(right) + 1))]
    for i, word in enumerate(left, 1):
        row = [i]
        for j, spoken in enumerate(right, 1):
            row.append(min(costs[-1][j] + 1, row[-1] + 1, costs[-1][j - 1] + (word != spoken)))
        costs.append(row)

    i, j = len(left), len(right)
    edits = costs[i][j]
    rows = []
    while i or j:
        if i and j and costs[i][j] == costs[i - 1][j - 1] + (left[i - 1] != right[j - 1]):
            issue = "match" if left[i - 1] == right[j - 1] else "different"
            row = {"target": expected[i - 1], "recognized": heard[j - 1], "issue": issue}
            i -= 1
            j -= 1
        elif i and costs[i][j] == costs[i - 1][j] + 1:
            row = {"target": expected[i - 1], "recognized": None, "issue": "missing"}
            i -= 1
        else:
            row = {"target": None, "recognized": heard[j - 1], "issue": "extra"}
            j -= 1
        if timings and row["recognized"] is not None:
            row.update(timings[j])
        rows.append(row)

    rate = edits / len(expected)
    return {
        "status": "assessed",
        "mode": "transcript_match_only",
        "target_text": target,
        "recognized_text": recognized,
        "metrics": {"word_error_rate": round(rate, 3), "content_match_percent": round(max(0, 1 - rate) * 100, 1)},
        "word_alignment": rows[::-1],
        "feedback_vi": [
            "Nghe lại chỗ được đánh dấu, luyện cả cụm rồi thu một lượt mới."
            if edits else "Bản chép khớp câu mẫu. Hãy nghe lại nhịp và trọng âm của cả câu."
        ],
        "pronunciation": {"available": False, "score": None, "phoneme_details": []},
        "notice": NOTICE,
    }


def checked_text(data, name, limit):
    value = data.get(name)
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
        raise RequestError(f"Nội dung cần có từ 1 đến {limit} ký tự.")
    return value.strip()


def checked_target(data):
    target = checked_text(data, "target_text", 300)
    if not words(target):
        raise RequestError("Câu mẫu phải có ít nhất một từ.")
    return target


def checked_wav(audio, max_seconds=45):
    try:
        with wave.open(io.BytesIO(audio)) as recording:
            rate = recording.getframerate()
            count = recording.getnframes()
            if (recording.getnchannels(), recording.getsampwidth(), rate) != (1, 2, 16000) or count > max_seconds * rate:
                raise RequestError(f"Cần bản ghi WAV mono 16 kHz dài tối đa {max_seconds} giây.")
            frames = recording.readframes(count)
            if len(frames) != count * 2:
                raise RequestError("Bản ghi bị thiếu dữ liệu. Hãy ghi lại.")
            if count < rate / 4 or not any(frames):
                raise RequestError("Bản ghi quá ngắn hoặc im lặng. Hãy thử lại.", 422, "insufficient_audio")
            return frames
    except (wave.Error, EOFError) as error:
        raise RequestError("Tệp WAV chưa hợp lệ. Hãy ghi lại.") from error


def assess_local(data, audio):
    target = checked_target(data)
    frames = checked_wav(audio)
    if not local_configured():
        raise RequestError("Bộ nhận dạng trên máy chưa được cài.", 503, "provider_unavailable")
    try:
        from vosk import KaldiRecognizer

        with MODEL_LOCK:
            model = vosk_model()
        recognizer = KaldiRecognizer(model, 16000)
        recognizer.SetWords(True)
        segments = []
        for offset in range(0, len(frames), 8000):
            if recognizer.AcceptWaveform(frames[offset:offset + 8000]):
                segments.append(json.loads(recognizer.Result()))
        segments.append(json.loads(recognizer.FinalResult()))
    except (ImportError, OSError, ValueError, RuntimeError) as error:
        raise RequestError("Bộ nhận dạng trên máy chưa khởi động được.", 503, "provider_unavailable") from error
    transcript = " ".join(segment["text"] for segment in segments if segment.get("text"))[:1000]
    if not words(transcript):
        raise RequestError("Chưa nghe rõ lời nói. Hãy đến gần mic và đọc lại câu mẫu.", 422, "insufficient_audio")
    spoken = [word for segment in segments for word in segment.get("result", [])]
    tokens = [normalized(token) for word in spoken for token in words(word["word"])]
    timings = [
        {"start_seconds": word["start"], "end_seconds": word["end"]}
        for word in spoken for _ in words(word["word"])
    ]
    result = alignment(target, transcript, timings if tokens == list(map(normalized, words(transcript))) else None, spoken=True)
    result["provider"] = "vosk"
    return add_sound_hints(result, data.get("locale"))


def assess(data, audio):
    target = checked_target(data)
    locale = data.get("locale")
    if locale not in LOCALES or data.get("consent_to_cloud") != "true":
        raise RequestError("Chọn giọng tiếng Anh và xác nhận gửi bản ghi tới Google Cloud.")
    checked_wav(audio)
    response = google_request("https://speech.googleapis.com/v1/speech:recognize", {
        "config": {
            "encoding": "LINEAR16", "sampleRateHertz": 16000, "languageCode": locale,
            "enableWordTimeOffsets": True,
        },
        "audio": {"content": base64.b64encode(audio).decode("ascii")},
    })
    alternatives = [result["alternatives"][0] for result in response.get("results", []) if result.get("alternatives")]
    transcript = " ".join(item.get("transcript", "").strip() for item in alternatives).strip()
    if not words(transcript):
        raise RequestError("Google chưa nhận ra lời nói. Hãy kiểm tra mic và thu lại trong phòng yên tĩnh.", 422, "insufficient_audio")
    transcript = transcript[:1000]
    tokens, timings = [], []
    for alternative in alternatives:
        for item in alternative.get("words", []):
            start, end = (item.get(key, "").removesuffix("s") for key in ("startTime", "endTime"))
            timing = {"start_seconds": float(start), "end_seconds": float(end)} if start and end else {}
            for token in words(item.get("word", "")):
                tokens.append(normalized(token))
                timings.append(timing)
    use_times = tokens == list(map(normalized, words(transcript)))
    result = alignment(target, transcript, timings if use_times else None, spoken=True)
    result["provider"] = "google"
    return add_sound_hints(result, locale)


def azure_request(resource, key, target, audio):
    from requests import post
    from requests.exceptions import RequestException

    url = f"https://{resource}.cognitiveservices.azure.com/stt/speech/recognition/conversation/cognitiveservices/v1"
    config = {
        "ReferenceText": target, "GradingSystem": "HundredMark", "Granularity": "Phoneme",
        "Dimension": "Comprehensive", "EnableMiscue": True, "PhonemeAlphabet": "IPA",
    }
    headers = {
        "Ocp-Apim-Subscription-Key": key, "Accept": "application/json",
        "Content-Type": "audio/wav; codecs=audio/pcm; samplerate=16000",
        "Pronunciation-Assessment": base64.b64encode(json.dumps(config).encode()).decode("ascii"),
    }
    try:
        response = post(url, params={"language": "en-US", "format": "detailed"}, data=audio,
                        headers=headers, timeout=28, allow_redirects=False)
        if response.status_code == 200:
            return response.json()
    except (RequestException, ValueError):
        pass
    raise RequestError("Azure Speech chưa phản hồi. Kiểm tra cấu hình dịch vụ rồi thử lại.", 503, "provider_unavailable")


def provider_score(entry, key):
    metrics = entry.get("PronunciationAssessment", entry)
    value = metrics.get(key) if isinstance(metrics, dict) else None
    return round(value, 1) if type(value) in (int, float) and 0 <= value <= 100 else None


def provider_timing(entry):
    start, duration = entry.get("Offset"), entry.get("Duration")
    try:
        start, duration = int(start), int(duration)
    except (TypeError, ValueError, OverflowError):
        return {}
    if 0 <= start and 0 < duration and start + duration <= 300_000_000:
        return {"start_seconds": start / 10_000_000, "end_seconds": (start + duration) / 10_000_000}
    return {}


def assess_pronunciation(data, audio):
    target = checked_target(data)
    if data.get("locale") != "en-US" or data.get("consent_to_cloud") != "true":
        raise RequestError("Chọn giọng Anh–Mỹ và xác nhận gửi bản ghi tới Azure Speech.")
    checked_wav(audio, max_seconds=30)
    config = azure_config()
    if not config:
        raise RequestError("Chưa cấu hình Azure Speech để chấm phát âm.", 503, "provider_unavailable")
    response = azure_request(*config, target, audio)
    if not isinstance(response, dict) or response.get("RecognitionStatus") != "Success":
        raise RequestError("Azure chưa nghe rõ câu đọc. Hãy thử thu lại.", 422, "insufficient_audio")
    alternatives = response.get("NBest")
    best = alternatives[0] if isinstance(alternatives, list) and alternatives and isinstance(alternatives[0], dict) else {}
    score = provider_score(best, "PronScore")
    if score is None:
        raise RequestError("Azure chưa trả về điểm phát âm cho bản ghi này.", 503, "provider_unavailable")
    scored_words = []
    for word in best.get("Words") or []:
        if not isinstance(word, dict):
            continue
        word_text = word.get("Word")
        if not isinstance(word_text, str) or not word_text:
            continue
        metrics = word.get("PronunciationAssessment", word)
        issue = metrics.get("ErrorType", "None") if isinstance(metrics, dict) else "None"
        phones = []
        for phone in word.get("Phonemes") or []:
            if not isinstance(phone, dict):
                continue
            symbol, accuracy = phone.get("Phoneme"), provider_score(phone, "AccuracyScore")
            if isinstance(symbol, str) and symbol and accuracy is not None:
                phones.append({"phone": symbol, "score": accuracy, **provider_timing(phone)})
        scored_words.append({
            "word": word_text, "score": provider_score(word, "AccuracyScore"), "issue": issue,
            "phones": phones, **({} if issue == "Omission" else provider_timing(word)),
        })
    return {"status": "assessed", "target_text": target, "provider": "azure",
            "score": score, "accuracy": provider_score(best, "AccuracyScore"), "words": scored_words}


class Handler(SimpleHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(15)
        super().setup()

    def log_message(self, *_):
        pass

    def json_response(self, result, code=200):
        content = json.dumps(result, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def valid_host(self):
        port = self.server.server_port
        return self.headers.get("Host") in {f"127.0.0.1:{port}", f"localhost:{port}"}

    def send_head(self):
        if not self.valid_host():
            self.send_error(403)
            return None
        path = Path(self.translate_path(self.path)).resolve()
        if not path.is_relative_to(ROOT):
            self.send_error(404)
            return None
        relative = path.relative_to(ROOT).parts
        if (
            relative in {(), ("index.html",), ("11_PYTHON_SPEECH", "GOOGLE_CLOUD_SETUP.md"),
                         ("11_PYTHON_SPEECH", "PRONUNCIATION_SETUP.md")}
            or (relative and relative[0] == "10_HTML_SITE" and path.suffix.lower() in {".js", ".css", ".png", ".webp", ".mp3", ".csv", ".md", ".woff2"})
            or (relative and relative[0] == "LESSONS" and path.suffix.lower() in {".html", ".md"})
        ) and (path == ROOT or path.is_file()):
            return super().send_head()
        self.send_error(404)
        return None

    def do_GET(self):
        if self.valid_host() and urlsplit(self.path).path == "/api/health":
            provider = "google" if cloud_configured() else "disabled"
            self.json_response({
                "status": "ok", "app": "hiwamari", "stt_provider": provider,
                "translation_provider": provider, "local_stt": local_configured(),
                "pronunciation_provider": "azure" if azure_config() else "disabled",
            })
        else:
            super().do_GET()

    def body(self, limit):
        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError as error:
            raise RequestError("Độ dài dữ liệu chưa hợp lệ.") from error
        if not 0 < size <= limit:
            raise RequestError("Dữ liệu gửi lên bị trống hoặc quá lớn.", 413)
        return self.rfile.read(size)

    def read_json(self):
        if self.headers.get_content_type() != "application/json":
            raise RequestError("Cần dữ liệu JSON.", 415)
        result = json.loads(self.body(16_384))
        if not isinstance(result, dict):
            raise RequestError("Cần gửi một đối tượng JSON.")
        return result

    def read_recording(self):
        if self.headers.get_content_type() != "multipart/form-data":
            raise RequestError("Cần gửi bản ghi dạng multipart.", 415)
        header = self.headers["Content-Type"]
        message = BytesParser(policy=policy.default).parsebytes(
            f"Content-Type: {header}\r\n\r\n".encode("ascii") + self.body(1_500_000)
        )
        if not message.is_multipart() or message.defects:
            raise RequestError("Bản ghi gửi lên chưa hợp lệ.")
        data, audio = {}, None
        for part in message.iter_parts():
            name = part.get_param("name", header="Content-Disposition")
            payload = part.get_payload(decode=True)
            if name == "audio" and not part.is_multipart() and part.get_content_type() in {"audio/wav", "audio/wave"}:
                if audio is not None:
                    raise RequestError("Chỉ gửi một bản ghi mỗi lần.")
                audio = payload
            elif name in {"target_text", "locale", "consent_to_cloud"} and payload is not None and len(payload) <= 1200:
                data[name] = payload.decode()
        if not audio:
            raise RequestError("Thiếu bản ghi WAV.")
        return data, audio

    def do_POST(self):
        path = urlsplit(self.path).path
        try:
            if not self.valid_host() or self.headers.get("Origin") != "http://" + self.headers["Host"]:
                raise RequestError("Hãy mở ứng dụng từ địa chỉ của máy chủ Hiwamari.", 403)
            if path == "/api/speech/map":
                data = self.read_json()
                transcript = checked_text(data, "recognized_text", 1000)
                if not words(transcript):
                    raise RequestError("Bản chép phải có ít nhất một từ.")
                result = alignment(checked_target(data), transcript)
            elif path == "/api/speech/check":
                with self.server.local_slots:
                    result = assess_local(*self.read_recording())
            elif path in {"/api/speech/assess", "/api/speech/pronunciation", "/api/translate"}:
                with self.server.cloud_slots:
                    if path == "/api/speech/assess":
                        result = assess(*self.read_recording())
                    elif path == "/api/speech/pronunciation":
                        result = assess_pronunciation(*self.read_recording())
                    else:
                        data = self.read_json()
                        text = checked_text(data, "text", 2000)
                        source, target = data.get("source_language"), data.get("target_language")
                        if (source, target) not in (("en", "vi"), ("vi", "en")) or data.get("consent_to_cloud") is not True:
                            raise RequestError("Xác nhận gửi văn bản tới Google Cloud để dịch Anh–Việt.")
                        translated = google_request("https://translation.googleapis.com/language/translate/v2", {
                            "q": text, "source": source, "target": target, "format": "text",
                        })
                        result = {
                            "translated_text": unescape(translated["data"]["translations"][0]["translatedText"]),
                            "provider": "google-cloud-translation",
                        }
            else:
                raise RequestError("Không tìm thấy chức năng.", 404)
            self.json_response(result)
        except RequestError as error:
            self.json_response({"status": error.status, "message": str(error)}, error.code)
        except (UnicodeError, json.JSONDecodeError):
            self.json_response({"status": "invalid_input", "message": "Dữ liệu gửi lên chưa hợp lệ."}, 400)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--open", action="store_true", help="Open Hiwamari in a browser")
    args = parser.parse_args()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), lambda *a, **kw: Handler(*a, directory=ROOT, **kw))
    except OSError as error:
        if args.open and error.errno in {48, 98, 10048}:
            url = f"http://127.0.0.1:{args.port}/"
            try:
                with urlopen(url + "api/health", timeout=2) as response:
                    existing = json.loads(response.read(4096))
                if isinstance(existing, dict) and existing.get("app") == "hiwamari":
                    webbrowser.open(url)
                    return
            except (OSError, ValueError):
                pass
        parser.exit(1, f"Hiwamari could not use port {args.port}. Use --port to select another port.\n")
    with server:
        server.cloud_slots = threading.BoundedSemaphore(2)
        server.local_slots = threading.BoundedSemaphore(2)
        url = f"http://127.0.0.1:{server.server_port}/"
        print(f"Hiwamari: {url}", flush=True)
        if args.open:
            threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
