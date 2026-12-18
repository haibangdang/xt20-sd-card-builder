# copy_to_sd.ps1 -Card OUT\card -Drive E (-Info | -Copy -Backup OUT)
# -Info: show the drive and refuse (exit 1) unless it is a removable FAT32 volume with room for the files.
# -Copy: back up the card's ffboot.bin, ffsys.bin and FMPATCH.BIN (if present) to BACKUP\sd-backup-TIME, copy the new
#        ones, create FUJIMOD\LUTS, then compare SHA-256. Nothing is formatted or deleted.
# Hiện thông tin ổ / chép file thẻ, sao lưu 3 file cũ trước; không định dạng, không xoá.
param(
    [Parameter(Mandatory = $true)][string]$Card,
    [Parameter(Mandatory = $true)][string]$Drive,
    [switch]$Info,
    [switch]$Copy,
    [string]$Backup
)
$ErrorActionPreference = 'Stop'
function Get-Sha256([string]$Path) {
    # .NET directly: no module needed (works in Windows PowerShell 5.1 and PowerShell 7).
    $sha = [System.Security.Cryptography.SHA256]::Create()
    $fs = [System.IO.File]::OpenRead($Path)
    try { return ([System.BitConverter]::ToString($sha.ComputeHash($fs)) -replace '-', '').ToLowerInvariant() }
    finally { $fs.Dispose(); $sha.Dispose() }
}
$names = 'ffboot.bin', 'ffsys.bin', 'FMPATCH.BIN'
$letter = $Drive.Substring(0, 1).ToUpperInvariant()
$root = "${letter}:\"

foreach ($n in $names) {
    if (-not (Test-Path -LiteralPath (Join-Path $Card $n))) {
        Write-Host "  [X] Chưa có file thẻ đã dựng / Built card file missing: $n"
        exit 1
    }
}
# System.IO.DriveInfo needs no module (the Storage module may not load in every session).
$vol = [System.IO.DriveInfo]::new($root)
if (-not $vol.IsReady) {
    Write-Host "  [X] Không thấy ổ hoặc ổ chưa sẵn sàng / Drive not found or not ready: $root"
    exit 1
}
$sizeGB = [math]::Round($vol.TotalSize / 1GB, 1)
$freeMB = [math]::Round($vol.AvailableFreeSpace / 1MB)
Write-Host "  Ổ / Drive $root  nhãn / label '$($vol.VolumeLabel)'  $($vol.DriveFormat)  $sizeGB GB  trống / free $freeMB MB  loại / type $($vol.DriveType)"
if ($vol.DriveType -ne [System.IO.DriveType]::Removable) {
    Write-Host "  [X] Không phải ổ rời (thẻ SD) / Not a removable drive (SD card)"
    exit 1
}
if ($vol.DriveFormat -ne 'FAT32') {
    Write-Host "  [X] Thẻ phải là FAT32 (đang là $($vol.DriveFormat)). Sao lưu ảnh trước. Thẻ tới 32 GB: định dạng trong máy ảnh;"
    Write-Host "      thẻ lớn hơn: dùng công cụ định dạng FAT32 (máy ảnh sẽ định dạng exFAT, không khởi động bằng tổ hợp phím được)."
    Write-Host "      The card must be FAT32 (it is $($vol.DriveFormat)). Back up your photos first. Cards up to 32 GB: format in the camera;"
    Write-Host "      larger cards: use a FAT32 formatting tool (the camera formats them exFAT, which the button boot cannot read)."
    exit 1
}
$need = ($names | ForEach-Object { (Get-Item -LiteralPath (Join-Path $Card $_)).Length } | Measure-Object -Sum).Sum
if ($vol.AvailableFreeSpace -lt ($need + 1MB)) {
    Write-Host "  [X] Không đủ chỗ trống / Not enough free space"
    exit 1
}
foreach ($n in $names) {
    $p = Join-Path $root $n
    if (Test-Path -LiteralPath $p) {
        $h = (Get-Sha256 $p).Substring(0, 16)
        Write-Host "  Trên thẻ đã có / Already on the card: $n ($h...) - sẽ được sao lưu rồi thay / will be backed up, then replaced"
    }
}
if ($Info) { exit 0 }
if (-not $Copy) { exit 1 }

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$saved = Join-Path $Backup "sd-backup-$stamp"
foreach ($n in $names) {
    $p = Join-Path $root $n
    if (Test-Path -LiteralPath $p) {
        New-Item -ItemType Directory -Force -Path $saved | Out-Null
        Copy-Item -LiteralPath $p -Destination (Join-Path $saved $n)
    }
}
if (Test-Path -LiteralPath $saved) { Write-Host "  Đã sao lưu file cũ / Old files backed up: $saved" }
foreach ($n in $names) {
    Copy-Item -LiteralPath (Join-Path $Card $n) -Destination (Join-Path $root $n) -Force
}
New-Item -ItemType Directory -Force -Path (Join-Path $root 'FUJIMOD\LUTS') | Out-Null
$bad = 0
foreach ($n in $names) {
    $a = Get-Sha256 (Join-Path $Card $n)
    $b = Get-Sha256 (Join-Path $root $n)
    if ($a -eq $b) { Write-Host "  [OK] $n" } else { Write-Host "  [X]  $n SHA-256 khác sau khi chép / differs after copying"; $bad++ }
}
if ($bad -gt 0) { exit 1 }
Write-Host "  Xong. Tháo thẻ an toàn (Eject) trước khi rút. / Done. Eject the card safely before removing it."
exit 0
