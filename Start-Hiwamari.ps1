[CmdletBinding()]
param(
    [ValidateRange(0, 65535)]
    [int]$Port = 8000,
    [switch]$NoBrowser,
    [switch]$SetupOnly,
    [string]$PythonPath
)

$ErrorActionPreference = 'Stop'

function Get-PythonInfo {
    param([string]$Executable)
    try {
        $probe = "import json, sys, sysconfig; print(json.dumps(dict(exe=sys.executable, major=sys.version_info.major, minor=sys.version_info.minor, implementation=sys.implementation.name, platform=sysconfig.get_platform(), threaded=bool(sysconfig.get_config_var('Py_GIL_DISABLED')))))"
        $answer = & $Executable -I -c $probe 2>$null
        if ($LASTEXITCODE -eq 0 -and $answer) {
            return ($answer | ConvertFrom-Json)
        }
    } catch {
        return $null
    }
}

function Find-HiwamariPython {
    param([string]$ExplicitPath)
    if ($ExplicitPath) {
        $candidates = @((Get-Item -LiteralPath $ExplicitPath -ErrorAction Stop).FullName)
    } else {
        $candidates = @()
        $launcher = Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue
        if ($launcher) {
            try { $registered = & $launcher.Source -0p 2>$null } catch { $registered = @() }
            foreach ($entry in $registered) {
                if ($entry -match '(?i)([A-Z]:\\.*?\.exe)\s*$') {
                    $candidates += $Matches[1]
                }
            }
        }
        foreach ($registryRoot in @('HKCU:\Software\Python\PythonCore', 'HKLM:\Software\Python\PythonCore')) {
            foreach ($entry in (Get-ChildItem -LiteralPath $registryRoot -ErrorAction SilentlyContinue)) {
                $install = Get-Item -LiteralPath (Join-Path $entry.PSPath 'InstallPath') -ErrorAction SilentlyContinue
                if ($install) {
                    $registeredExe = $install.GetValue('ExecutablePath')
                    $registeredDir = $install.GetValue('')
                    if ($registeredExe) { $candidates += $registeredExe }
                    elseif ($registeredDir) { $candidates += (Join-Path $registeredDir 'python.exe') }
                }
            }
        }
        foreach ($command in (Get-Command python.exe -CommandType Application -All -ErrorAction SilentlyContinue)) {
            $candidates += $command.Source
        }
    }
    foreach ($candidate in ($candidates | Select-Object -Unique)) {
        $info = Get-PythonInfo $candidate
        if ($info -and $info.implementation -eq 'cpython' -and $info.major -eq 3 -and
            $info.minor -ge 11 -and $info.minor -le 15 -and $info.platform -eq 'win-amd64' -and -not $info.threaded) {
            return $info
        }
    }
    throw 'Can cai Python CPython 3.11-3.15 ban Windows x64 tieu chuan. Mo lai PowerShell sau khi cai.'
}

function Test-HiwamariModules {
    param([string]$Executable)
    try {
        & $Executable -I -B -c 'import google.auth; import requests; import vosk' 2>$null
        return ($LASTEXITCODE -eq 0)
    } catch {
        return $false
    }
}

try {
    $appRoot = (Get-Item -LiteralPath $PSScriptRoot).FullName
    $serverScript = Join-Path $appRoot 'scripts\serve_english.py'
    $speechDir = Join-Path $appRoot '11_PYTHON_SPEECH'
    $modelFile = Join-Path $speechDir 'models\vosk-model-small-en-us-0.15\am\final.mdl'
    $wheelhouse = Join-Path $appRoot 'wheelhouse'
    $lock = Join-Path $wheelhouse 'requirements.lock.txt'
    $requirements = Join-Path $speechDir 'requirements.txt'
    $offline = Test-Path -LiteralPath $wheelhouse -PathType Container
    if ($offline) { $requirements = $lock }
    foreach ($item in @($serverScript, (Join-Path $appRoot 'index.html'), $modelFile, $requirements)) {
        if (-not (Test-Path -LiteralPath $item -PathType Leaf)) {
            throw "Thieu tep $item. Hay giai nen toan bo goi Hiwamari truoc khi chay."
        }
    }

    $info = Find-HiwamariPython $PythonPath
    $localData = [Environment]::GetFolderPath('LocalApplicationData')
    if (-not $localData) { throw 'Khong tim thay thu muc LocalAppData cua tai khoan Windows.' }
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        $identity = ($appRoot.ToLowerInvariant() + '|' + $info.exe.ToLowerInvariant() + '|3.' + $info.minor)
        $fingerprint = [BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($identity))).Replace('-', '').Substring(0, 20)
    } finally {
        $sha.Dispose()
    }
    $runtime = Join-Path (Join-Path $localData 'Hiwamari\Python') $fingerprint
    $venvPython = Join-Path $runtime 'Scripts\python.exe'
    $marker = Join-Path $runtime 'hiwamari-requirements.sha256'
    $requirementHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $requirements).Hash
    $mutex = [Threading.Mutex]::new($false, ('Local\HiwamariSetup-' + $fingerprint))
    $hasLock = $false
    try {
        try {
            $hasLock = $mutex.WaitOne([TimeSpan]::FromMinutes(5))
        } catch [Threading.AbandonedMutexException] {
            $hasLock = $true
        }
        if (-not $hasLock) { throw 'Mot phien Hiwamari khac dang cai dat. Hay thu lai.' }
        if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
            Write-Host "Hiwamari: tao moi truong rieng voi Python 3.$($info.minor) x64..."
            & $info.exe -I -m venv $runtime
            if ($LASTEXITCODE -ne 0) { throw 'Khong tao duoc moi truong Python. Hay kiem tra Python co ho tro venv.' }
        }
        $installedHash = if (Test-Path -LiteralPath $marker -PathType Leaf) { (Get-Content -LiteralPath $marker -Raw).Trim() } else { '' }
        $modulesReady = Test-HiwamariModules $venvPython
        if ($installedHash -ne $requirementHash -or -not $modulesReady) {
            $pipArgs = @('-I', '-m', 'pip', '--isolated', '--disable-pip-version-check', 'install')
            if ($installedHash -and -not $modulesReady) { $pipArgs += '--force-reinstall' }
            if ($offline) {
                Write-Host 'Hiwamari: cai cac goi tu bo cai kem theo...'
                $pipArgs += @('--no-index', '--find-links', $wheelhouse, '--only-binary', ':all:', '--require-hashes')
            } else {
                Write-Host 'Hiwamari: tai cac goi tu PyPI...'
            }
            $pipArgs += @('-r', $requirements)
            & $venvPython @pipArgs
            if ($LASTEXITCODE -ne 0) { throw 'Cai dat goi Python that bai. Hay kiem tra thong bao o tren.' }
            & $venvPython -I -m pip --isolated --disable-pip-version-check check
            if ($LASTEXITCODE -ne 0 -or -not (Test-HiwamariModules $venvPython)) {
                throw 'Moi truong Python chua san sang. Hay kiem tra thong bao o tren.'
            }
            Set-Content -LiteralPath $marker -Value $requirementHash -Encoding Ascii
        }
    } finally {
        if ($hasLock) { $mutex.ReleaseMutex() }
        $mutex.Dispose()
    }

    if ($SetupOnly) {
        Write-Host "Hiwamari: moi truong Python da san sang tai $runtime"
        return
    }

    $serverArgs = @('--port', $Port)
    if (-not $NoBrowser) { $serverArgs += '--open' }
    & $venvPython -I -B $serverScript @serverArgs
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} catch {
    Write-Host ("Hiwamari: " + $_.Exception.Message) -ForegroundColor Red
    exit 1
}
