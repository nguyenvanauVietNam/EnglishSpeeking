"""Regenerate portable English MP3 assets with Windows SAPI and FFmpeg."""
import json
import re
import subprocess
from filecmp import cmp
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from build_html import ASSETS, BOOK, audio_name, dialogue_parts, read_source

SPEECH = r"""
param([string]$Manifest)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $format = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(
        22050, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,
        [System.Speech.AudioFormat.AudioChannel]::Mono)
    $english = @($speaker.GetInstalledVoices() | Where-Object {
        $_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'en-US'
    } | ForEach-Object { $_.VoiceInfo })
    if (!$english.Count) { throw 'Install an English (United States) desktop voice.' }
    $jobs = Get-Content -LiteralPath $Manifest -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($job in $jobs) {
        $speaker.Rate = $job.rate
        $speaker.SetOutputToWaveFile($job.wave, $format)
        $prompt = [System.Speech.Synthesis.PromptBuilder]::new(
            [System.Globalization.CultureInfo]::GetCultureInfo('en-US'))
        for ($i = 0; $i -lt $job.lines.Count; $i++) {
            $voice = $english[$i % $english.Count]
            if ($job.voices[$i]) {
                $preferred = $english | Where-Object Gender -eq $job.voices[$i] | Select-Object -First 1
                if ($preferred) { $voice = $preferred }
            }
            $prompt.StartVoice($voice.Name)
            $line = [regex]::Replace($job.lines[$i], '\b[A-Z](?:-[A-Z])+\b', {
                param($match)
                $match.Value.Replace('-', ', ')
            })
            $line = [regex]::Replace($line, '\bVyVy\b', 'Vee Vee')
            $prompt.AppendText($line)
            $prompt.EndVoice()
            if ($i -lt $job.lines.Count - 1) {
                $prompt.AppendBreak([TimeSpan]::FromMilliseconds(550))
            }
        }
        $speaker.Speak($prompt)
        $speaker.SetOutputToNull()
    }
} finally {
    $speaker.Dispose()
}
"""


def dialogue_voices(turns):
    identities = {}
    for role, english, _ in turns:
        introduction = re.search(r"\b(?:my (?:first )?name is|i'm|i am|no, it's) (VyVy|Nicolas)\b", english, re.I)
        if introduction:
            identities[role] = "Female" if introduction[1].casefold() == "vyvy" else "Male"
    if len(identities) == 1:
        known_role, gender = next(iter(identities.items()))
        other_gender = "Male" if gender == "Female" else "Female"
        return [gender if role == known_role else other_gender for role, _, _ in turns]
    return [identities.get(role) for role, _, _ in turns]


def main():
    output = ASSETS / "audio"
    output.mkdir(exist_ok=True)
    rates = {"PRE_A1": -2, "A1": -1, "A2": -1}
    by_day = {}
    with TemporaryDirectory(dir=output) as folder:
        temp = Path(folder)
        jobs = {}
        for source in sorted(BOOK.glob("*/DAY_*.md")):
            meta, _, sections = read_source(source)
            turns, _ = dialogue_parts(dict(sections)["Hội thoại Anh–Việt"])
            file = audio_name(turns)
            by_day[meta["id"]] = file
            if (output / file).is_file():
                continue
            jobs[file] = {
                "wave": str(temp / (file + ".wav")),
                "rate": rates.get(meta["level"], 0),
                "lines": [english for _, english, _ in turns],
                "voices": dialogue_voices(turns),
            }
        if jobs:
            from imageio_ffmpeg import get_ffmpeg_exe

            script, manifest = temp / "speak.ps1", temp / "jobs.json"
            script.write_text(SPEECH, encoding="utf8")
            manifest.write_text(json.dumps(list(jobs.values()), ensure_ascii=False), encoding="utf8")
            subprocess.run(
                ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "RemoteSigned", "-File", script, manifest],
                check=True,
            )
            ffmpeg = get_ffmpeg_exe()
            for file, job in jobs.items():
                converted = temp / file
                subprocess.run(
                    [ffmpeg, "-nostdin", "-loglevel", "error", "-i", job["wave"],
                     "-codec:a", "libmp3lame", "-b:a", "48k", converted],
                    check=True,
                )
                converted.replace(output / file)
        daily = output / "by_day"
        daily.mkdir(exist_ok=True)
        for day, name in by_day.items():
            source, target = output / name, daily / (day + ".mp3")
            if not target.is_file() or not cmp(source, target, shallow=False):
                staged = temp / target.name
                copyfile(source, staged)
                staged.replace(target)
    print(f"Published {len(by_day)} daily MP3 files from {len(set(by_day.values()))} dialogues.")


if __name__ == "__main__":
    main()
