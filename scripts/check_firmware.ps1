# check_firmware.ps1 -Dir FOLDER[;FOLDER...] [-List firmware.tsv]
# Find each firmware file listed in firmware.tsv inside the FOLDER(s) (';' between folders; missing ones are skipped)
# by size and SHA-256 (a browser may have renamed it,
# e.g. "FWUP0013 (1).DAT"), and print what was found. -Emit FILE also writes set "FW1..3=path" lines for the .bat. Exit code 0 when every file is found with the exact SHA-256, 1 otherwise.
# Tìm từng file firmware trong firmware.tsv ở thư mục FOLDER theo kích thước và SHA-256; mã thoát 0 khi đủ cả.
param(
    [Parameter(Mandatory = $true)][string]$Dir,
    [string]$List = '',
    [string]$Emit = ''
)
$ErrorActionPreference = 'Stop'
function Get-Sha256([string]$Path) {
    # .NET directly: no module needed (works in Windows PowerShell 5.1 and PowerShell 7).
    $sha = [System.Security.Cryptography.SHA256]::Create()
    $fs = [System.IO.File]::OpenRead($Path)
    try { return ([System.BitConverter]::ToString($sha.ComputeHash($fs)) -replace '-', '').ToLowerInvariant() }
    finally { $fs.Dispose(); $sha.Dispose() }
}
# Windows PowerShell 5.1 leaves $PSScriptRoot empty inside param() defaults, so the default list is set here.
if (-not $List) { $List = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) '..\firmware.tsv' }
$dirs = @($Dir -split ';' | ForEach-Object { $_.Trim().Trim('"') } | Where-Object { $_ } |
         Where-Object { Test-Path -LiteralPath $_ -PathType Container })
if (-not $dirs) {
    Write-Host "  [X] Không thấy thư mục / Folder not found: $Dir"
    exit 1
}
foreach ($d in $dirs) { Write-Host "  Tìm trong / Searching: $((Resolve-Path -LiteralPath $d).Path)" }
$rows = Import-Csv -LiteralPath $List -Delimiter "`t"
$files = @($dirs | ForEach-Object { Get-ChildItem -LiteralPath $_ -File -ErrorAction SilentlyContinue })
$missing = 0
$found_paths = @()
foreach ($row in $rows) {
    $size = [int64]$row.size
    $label = "$($row.model) $($row.version) ($($row.filename))"
    $found = $null
    foreach ($f in ($files | Where-Object { $_.Length -eq $size })) {
        $hash = Get-Sha256 $f.FullName
        if ($hash -eq $row.sha256) { $found = $f; break }
    }
    if ($found) {
        Write-Host "  [OK] $label  <-  $($found.Name)"
        $found_paths += $found.FullName
    } else {
        $same = $files | Where-Object { $_.Name -ieq $row.filename }
        if ($same) {
            Write-Host "  [X]  $label : có file cùng tên nhưng sai kích thước/SHA-256 (tải lại) / same name but wrong size or SHA-256 (download again)"
        } else {
            Write-Host "  [X]  $label : chưa có trong thư mục / not in the folder(s)"
        }
        $missing++
    }
}
if ($missing -gt 0) { exit 1 }
if ($Emit) {
    # set "FW1=..." lines (X-T20, X-H1, X100VI) for the .bat to call; ASCII-safe paths are written as UTF-8.
    $lines = @(); $n = 0
    foreach ($f in $found_paths) { $n++; $lines += ('set "FW' + $n + '=' + $f + '"') }
    [System.IO.File]::WriteAllLines($Emit, $lines)
}
exit 0
