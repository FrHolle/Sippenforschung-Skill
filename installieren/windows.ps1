# Einrichtung des Skills „ahnenforschung“ unter Windows 10/11.
#
# Am einfachsten: Doppelklick auf installieren\windows.cmd
# In PowerShell:  powershell -ExecutionPolicy Bypass -File installieren\windows.ps1
# Ohne Download:  irm https://raw.githubusercontent.com/FrHolle/Sippenforschung-Skill/main/installieren/windows.ps1 | iex
#
# Optionen: -Ja (alle Fragen mit Ja), -NurPruefen, -OhneProgramme (nur Skill kopieren), -SkillsOrdner <Pfad>
#
# Was passiert (jeweils nach Rückfrage):
#   1. Python 3.12 (nur für Ihr Benutzerkonto), Node.js LTS und Git über winget
#   2. Pillow (Bildbibliothek) mit pip – ImageMagick wird nicht mehr gebraucht
#   3. Skill nach %USERPROFILE%\.claude\skills\ahnenforschung kopieren (vorhandene Fassung wird umbenannt)
#   4. Prüfung mit tools\umgebung.py
param(
    [switch]$Ja,
    [switch]$NurPruefen,
    [switch]$OhneProgramme,
    [string]$SkillsOrdner = (Join-Path $env:USERPROFILE ".claude\skills")
)
# Nicht "Stop": Windows PowerShell 5.1 würde sonst jede stderr-Zeile eines Programms (2>$null) als Abbruch werten
$ErrorActionPreference = "Continue"
$Repo = "FrHolle/Sippenforschung-Skill"
$Zweig = "main"
$Ziel = Join-Path $SkillsOrdner "ahnenforschung"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

function Titel($t) { Write-Host ""; Write-Host $t -ForegroundColor Cyan }
function Warnung($t) { Write-Host "ACHTUNG: $t" -ForegroundColor Yellow }
function Frage($t) {
    if ($Ja) { return $true }
    $a = Read-Host "$t [J/n]"
    return ($a -eq "" -or $a -match "^[JjYy]")
}
function Hat($cmd) { return [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function PfadNeuLaden {
    # Nach winget kennt diese Sitzung die neuen Programme erst, wenn PATH neu gelesen wird
    $m = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $u = [Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = "$m;$u"
}
function FindePython {
    # python3/python sind oft nur Platzhalter aus dem Microsoft Store (WindowsApps) – die nicht nehmen
    $c = Get-Command python -ErrorAction SilentlyContinue
    if ($c -and $c.Source -notmatch "WindowsApps") { return $c.Source }
    if (Hat "py") {
        try {
            $p = (& py -3 -c "import sys; print(sys.executable)" 2>$null)
            if ($LASTEXITCODE -eq 0 -and $p) { return $p.Trim() }
        } catch {}
    }
    $kandidaten = Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe" -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending
    if ($kandidaten) { return $kandidaten[0].FullName }
    return $null
}
function Winget($paket, $extra) {
    $argumente = @("install", "--id", $paket, "--source", "winget", "--accept-source-agreements",
                   "--accept-package-agreements", "--silent") + $extra
    & winget @argumente
    # 0 = installiert; andere Codes (z. B. „schon vorhanden“) nicht als Abbruch werten
}

Titel "Ahnenforschung – Einrichtung"
Write-Host "Skill-Ziel: $Ziel"

# ------------------------------------------------------------ Quelle
$Quelle = $null
if ($PSScriptRoot) {
    $q = Join-Path $PSScriptRoot "..\skills\ahnenforschung"
    if (Test-Path (Join-Path $q "SKILL.md")) { $Quelle = (Resolve-Path $q).Path }
}

# ------------------------------------------------------------ 1. Programme
if (-not $NurPruefen -and -not $OhneProgramme) {
    Titel "1. Python, Node.js und Git"
    if (-not (Hat "winget")) {
        Warnung "winget fehlt (App-Installer aus dem Microsoft Store). Bitte installieren oder Python, Node.js LTS und Git von den Herstellerseiten laden."
    } else {
        $fehlend = @()
        if (-not (FindePython)) { $fehlend += "Python.Python.3.12" }
        if (-not (Hat "node")) { $fehlend += "OpenJS.NodeJS.LTS" }
        else {
            & node -e "const [a,b]=process.versions.node.split('.').map(Number);process.exit(a>22||(a===22&&b>=12)?0:1)"
            if ($LASTEXITCODE -ne 0) {
                Write-Host "Node.js $(node --version) ist zu alt (mindestens 22.12)."
                if (Frage "Node.js LTS aktualisieren?") { & winget upgrade --id OpenJS.NodeJS.LTS --source winget --accept-source-agreements --accept-package-agreements --silent; PfadNeuLaden }
            }
        }
        if (-not (Hat "git")) { $fehlend += "Git.Git" }
        if ($fehlend.Count -eq 0) {
            Write-Host "Python, Node.js und Git sind schon da."
        } elseif (Frage "Installieren: $($fehlend -join ', ')?") {
            foreach ($p in $fehlend) {
                Write-Host "→ $p"
                if ($p -like "Python*") { Winget $p @("--scope", "user") } else { Winget $p @() }
            }
            PfadNeuLaden
        }
    }

    Titel "2. Pillow (Bilder ausschneiden und markieren)"
    $py = FindePython
    if (-not $py) {
        Warnung "Python nicht gefunden. Nach der Installation Fenster schließen und dieses Programm erneut starten."
    } else {
        & $py -I -c "import PIL" 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "Pillow ist da."
        } elseif (Frage "Pillow mit pip installieren?") {
            & $py -m pip install --upgrade --disable-pip-version-check Pillow
            & $py -I -c "import PIL" 2>$null
            if ($LASTEXITCODE -ne 0) {
                # z. B. Python für alle Benutzer in C:\Program Files: pip legt Pillow dann im Benutzerordner ab,
                # den die Werkzeuge (python -I) nicht sehen. Ausweg: ImageMagick.
                Warnung "Pillow ist für die Werkzeuge nicht sichtbar. Ersatz: ImageMagick."
                if ((Hat "winget") -and (Frage "ImageMagick installieren?")) { Winget "ImageMagick.ImageMagick" @(); PfadNeuLaden }
            }
        }
    }
}

# ------------------------------------------------------------ 3. Skill kopieren
if (-not $NurPruefen) {
    Titel "3. Skill nach $Ziel kopieren"
    $tmp = $null
    if (-not $Quelle) {
        Write-Host "Lade den Skill von github.com/$Repo …"
        $tmp = Join-Path ([IO.Path]::GetTempPath()) ("ahnenforschung_" + [guid]::NewGuid().ToString("N"))
        New-Item -ItemType Directory -Force $tmp | Out-Null
        $zip = Join-Path $tmp "skill.zip"
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -UseBasicParsing "https://github.com/$Repo/archive/refs/heads/$Zweig.zip" -OutFile $zip -ErrorAction Stop
        Expand-Archive $zip -DestinationPath $tmp -ErrorAction Stop
        $Quelle = (Get-ChildItem $tmp -Directory | ForEach-Object { Join-Path $_.FullName "skills\ahnenforschung" } |
            Where-Object { Test-Path (Join-Path $_ "SKILL.md") } | Select-Object -First 1)
        if (-not $Quelle) { Warnung "Download enthielt keinen Skill."; exit 1 }
    }
    New-Item -ItemType Directory -Force $SkillsOrdner | Out-Null
    if (Test-Path $Ziel) {
        $alt = "$Ziel.alt-" + (Get-Date -Format "yyyyMMdd-HHmmss")
        Move-Item $Ziel $alt -ErrorAction Stop
        Write-Host "Vorhandene Fassung umbenannt in: $alt (kann gelöscht werden, wenn alles läuft)"
    }
    Copy-Item -Recurse $Quelle $Ziel -ErrorAction Stop
    if ($tmp) { Remove-Item -Recurse -Force $tmp }
    $v = Get-Content (Join-Path $Ziel "VERSION") -ErrorAction SilentlyContinue
    Write-Host "Skill kopiert (Version $v)."
    $plugins = Join-Path $env:USERPROFILE ".claude\plugins"
    if ((Test-Path $plugins) -and (Get-ChildItem $plugins -Recurse -Filter "*.json" -ErrorAction SilentlyContinue |
            Select-String -Pattern '"ahnenforschung' -List -ErrorAction SilentlyContinue)) {
        Warnung "Der Skill ist zusätzlich als Plugin installiert. Eine Fassung genügt – das Plugin in Claude Code mit /plugin entfernen oder diesen Ordner löschen."
    }
}

# ------------------------------------------------------------ 4. Prüfen
Titel "4. Prüfung"
$py = FindePython
$pruef = Join-Path $Ziel "tools\umgebung.py"
if (-not (Test-Path $pruef) -and $Quelle) { $pruef = Join-Path $Quelle "tools\umgebung.py" }
if (-not $py -or -not (Test-Path $pruef)) {
    Warnung "Python fehlt – bitte installieren (oder dieses Programm ohne -OhneProgramme starten)."
    exit 1
}
& $py -I -X utf8 $pruef
if ($LASTEXITCODE -eq 0) {
    Titel "Fertig."
    Write-Host "Claude Code (neu) starten und schreiben: „Ich möchte den Stammbaum meiner Familie erforschen.“"
    Write-Host "Wichtig: Claude Code muss nach der Installation neu gestartet werden, damit es die Programme findet."
} else {
    Warnung "Noch fehlt etwas (siehe oben). Claude hilft in Phase 0 weiter."
    exit 1
}
