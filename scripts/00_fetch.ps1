# Copy the input files of one city from the shared OneDrive folder Research/ into the repo.
# One file at a time: copy -> check size -> free the C: copy -> next file. Research/ is never modified.
# Usage (PowerShell, from the repo root):  .\scripts\00_fetch.ps1 -City hanoi  [-Only PR_]
# NEVER use Git Bash on Research/: it downloads every file it touches.
param(
    [Parameter(Mandatory)][ValidateSet("hanoi", "hcmc")][string]$City,
    [string]$Only = ""          # optional: fetch only entries whose src contains this text
)
$ErrorActionPreference = "Stop"
$Root = Split-Path $PSScriptRoot -Parent
$Research = Join-Path $Root "Research"
$OFFLINE = 0x1000; $RECALL = 0x400000; $PINNED = 0x80000

# OneDrive must run, otherwise the copy fails
if (-not (Get-Process OneDrive -ErrorAction SilentlyContinue)) { throw "OneDrive is not running: start it first." }

# Read the fetch list from the city YAML (via Python, PowerShell 5.1 has no YAML parser)
$cfg = Join-Path $Root "config\$City.yaml"
$json = python -c "import yaml,json,sys; print(json.dumps(yaml.safe_load(open(sys.argv[1], encoding='utf-8'))['fetch']))" $cfg
$items = @(($json | ConvertFrom-Json)) | Where-Object { $_.src -like "*$Only*" }   # @(()) unrolls the array in PS 5.1

function Test-Local($f) {   # true if the file content is stored on C: (not cloud-only, not pinned)
    $a = [int](Get-Item -LiteralPath $f -Force).Attributes
    return (($a -band $OFFLINE) -eq 0) -and (($a -band $RECALL) -eq 0) -and (($a -band $PINNED) -eq 0)
}

function Free-File($f) {    # Explorer "Free up space", then wait until OneDrive has dehydrated it
    attrib +U -P "$f" | Out-Null
    for ($i = 0; $i -lt 60 -and (Test-Local $f); $i++) { Start-Sleep -Seconds 1 }
}

foreach ($it in $items) {
    $src = Join-Path $Research $it.src
    $dst = Join-Path $Root $it.dst
    $size = (Get-Item -LiteralPath $src -Force).Length          # metadata only, no download
    if ((Test-Path -LiteralPath $dst) -and (Get-Item -LiteralPath $dst).Length -eq $size) {
        Write-Host "skip (already in repo): $($it.dst)"; continue
    }
    $freeC = (Get-PSDrive C).Free
    if ($freeC -lt $size + 2GB) { throw "Not enough space on C: for $($it.src) ($([math]::Round($size/1GB,2)) GB)" }
    $freeD = (Get-PSDrive (Split-Path $Root -Qualifier).TrimEnd(':')).Free
    if ($freeD -lt $size + 1GB) { throw "Not enough space on the repo drive for $($it.src)" }

    New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
    Write-Host "copy $($it.src)  ($([math]::Round($size/1MB,1)) MB)"
    Copy-Item -LiteralPath $src -Destination $dst
    if ((Get-Item -LiteralPath $dst).Length -ne $size) { Free-File $src; throw "Size mismatch: $($it.dst)" }
    Free-File $src                                              # free C: before the next file
    if (Test-Local $src) { Write-Warning "still on C: after 60 s: $($it.src)" }
}

# Post-check: no listed Research file may stay stored on C:
$left = @($items | ForEach-Object { Join-Path $Research $_.src } | Where-Object { Test-Local $_ })
foreach ($f in $left) { Free-File $f }
$left = @($left | Where-Object { Test-Local $_ })
if ($left.Count) { Write-Warning "Still stored on C:`n$($left -join "`n")" } else { Write-Host "post-check OK: no fetched Research file stored on C:" }
