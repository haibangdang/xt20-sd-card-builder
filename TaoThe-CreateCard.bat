@echo off
rem TaoThe-CreateCard.bat - X-T20 2.11 fast SD card E9 (SD boot v2). Vietnamese + English.
rem Builds ffboot.bin, ffsys.bin and FMPATCH.BIN in about 15 seconds with Python, from builder\xt20-211-e9.xt20patch
rem (no Fujifilm bytes) and the three Fujifilm firmware files the user downloads. Optional: copy them to an SD card.
rem builder\ is exported from the maintainer repository (builder\SOURCE.txt).
setlocal EnableExtensions DisableDelayedExpansion
rem Child commands that need no input read from nul, so they never take the user's answers.
rem Remember the console code page: set /p reads nothing under code page 65001 when input is redirected, and
rem can drop characters when typed, so every answer is read under the original code page (see :ask).
set "OLDCP="
for /f "tokens=*" %%a in ('chcp ^<nul') do for %%b in (%%a) do set "OLDCP=%%~b"
set "OLDCP=%OLDCP:.=%"
if "%OLDCP%"=="65001" set "OLDCP=437"
chcp 65001 <nul >nul
title X-T20 SD card builder - E9
pushd "%~dp0"
rem A PSModulePath inherited from PowerShell 7 can break Windows PowerShell 5.1 module loading.
set "PSModulePath="
set "PS=powershell -NoProfile -ExecutionPolicy Bypass"
set "OUTDIR=%~dp0out"
set "CHECK=import sys; sys.exit(0 if sys.version_info[:2] >= (3, 8) else 1)"

echo ====================================================================
echo  Tạo thẻ SD nhanh cho Fujifilm X-T20, firmware 2.11 - thẻ E9
echo  Fast SD card for the Fujifilm X-T20, firmware 2.11 - card E9
echo ====================================================================
echo.
echo  Công cụ sẽ / This tool will:
echo   1. Hỏi bạn đồng ý điều khoản.        Ask you to accept the terms.
echo   2. Chỉ link tải firmware chính thức. Show the official firmware links.
echo   3. Kiểm SHA-256 các file đã tải.     Check the SHA-256 of your downloads.
echo   4. Tạo thẻ bằng Python, ~15 giây.    Build the card with Python, ~15 s.
echo   5. Tuỳ chọn chép vào thẻ SD.         Optionally copy it to an SD card.
echo.
pause

rem ------------------------------------------------------------ 1. terms
cls
type "TERMS.txt"
echo.
echo  Gõ yes để đồng ý / Type yes to accept:
call :ask ANS
if /i not "%ANS%"=="yes" goto :declined

rem ------------------------------------------------------------ 2. firmware links and check
cls
echo ====================================================================
echo  Firmware cần tải / Firmware to download
echo ====================================================================
echo  Tải đúng 3 file sau từ trang chính thức của Fujifilm.
echo  Download exactly these 3 files from Fujifilm's official site.
echo  Đọc điều khoản của Fujifilm trên trang tải. / Read Fujifilm's terms on its download page.
echo.
echo  [1] X-T20  Ver.2.11  FWUP0013.DAT   53.543.984 byte
echo      Trang / Page: https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-t20/
echo      File:         https://dl.fujifilm-x.com/support/firmware/x-t20-211-c11o28bm/FWUP0013.DAT
echo.
echo  [2] X-H1   Ver.2.15  FWUP0015.DAT   54.407.600 byte
echo      Trang / Page: https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-h1/
echo      File:         https://dl.fujifilm-x.com/support/firmware/x-h1-215-og6u23as/FWUP0015.DAT
echo.
echo  [3] X100VI Ver.1.31  FPUPDATE.DAT  109.251.576 byte
echo      Trang / Page: https://www.fujifilm-x.com/global/support/download/firmware/cameras/x100vi/
echo      File:         https://dl.fujifilm-x.com/support/firmware/x100vi-131-a7wr26ib/FPUPDATE.DAT
echo.
echo  X-H1 và X100VI chỉ được đọc trên máy tính để tính dữ liệu giả lập phim; không chép vào thẻ,
echo  không dùng để cập nhật máy nào. Máy X-T20 của bạn phải đang chạy firmware 2.11.
echo  X-H1 and X100VI are only read on the computer for film-simulation data; never copy them to the card
echo  or use them to update a camera. Your X-T20 must run firmware 2.11.
echo.
echo  Gõ open để mở các trang tải, Enter để bỏ qua / Type open to open the download pages, Enter to skip:
call :ask ANS
if /i not "%ANS%"=="open" goto :ask_folder
start "" "https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-t20/"
start "" "https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-h1/"
start "" "https://www.fujifilm-x.com/global/support/download/firmware/cameras/x100vi/"
echo.
echo  Tải xong cả 3 file rồi nhấn phím bất kỳ. / Press any key when all 3 files are downloaded.
pause >nul

:ask_folder
echo.
set "FWDIR=%USERPROFILE%\Downloads"
echo  Thư mục chứa 3 file / Folder with the 3 files [%FWDIR%]:
call :ask ANS
if not "%ANS%"=="" set "FWDIR=%ANS%"
set "FWDIR=%FWDIR:"=%"
if not exist "%OUTDIR%" mkdir "%OUTDIR%"
if exist "%OUTDIR%\fw-paths.cmd" del "%OUTDIR%\fw-paths.cmd"
echo.
echo  Đang kiểm SHA-256... / Checking SHA-256...
%PS% -File "scripts\check_firmware.ps1" -Dir "%FWDIR%" -Emit "%OUTDIR%\fw-paths.cmd" <nul
if errorlevel 1 goto :firmware_missing
call "%OUTDIR%\fw-paths.cmd"

rem ------------------------------------------------------------ 3. Python
echo.
echo  Đang tìm Python 3.8+... / Looking for Python 3.8+...
call :detect
if defined PY goto :have_python
echo  Chưa có Python 3.8+. / Python 3.8+ was not found.
where winget <nul >nul 2>nul
if errorlevel 1 goto :no_python
echo  Gõ yes để cài Python 3.12 bằng winget (chỉ cho tài khoản này) / Type yes to install Python 3.12 with winget (this account only):
call :ask ANS
if /i not "%ANS%"=="yes" goto :no_python
winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
call :detect
if not defined PY goto :python_restart
:have_python
for /f "delims=" %%v in ('%PY% -c "import platform; print(platform.python_version())" ^<nul') do echo  Python %%v: OK [%PY%]

rem ------------------------------------------------------------ 4. build
echo.
echo ====================================================================
echo  Sẵn sàng tạo thẻ E9. / Ready to build card E9.
echo  Kết quả / Output: %OUTDIR%\card
echo ====================================================================
echo  Gõ yes để tạo thẻ / Type yes to build the card:
call :ask ANS
if /i not "%ANS%"=="yes" goto :declined
%PY% -I "builder\build_card.py" "%FW1%" "%FW2%" "%FW3%" "builder\xt20-211-e9.xt20patch" "%OUTDIR%\card" --agree <nul
if errorlevel 1 goto :build_failed

rem ------------------------------------------------------------ 5. optional copy to the SD card
echo.
echo ====================================================================
echo  Chép vào thẻ SD (tuỳ chọn) / Copy to an SD card (optional)
echo ====================================================================
echo  Thẻ phải là FAT32. Công cụ chỉ ghi ffboot.bin, ffsys.bin, FMPATCH.BIN và thư mục FUJIMOD\LUTS;
echo  3 file cũ (nếu có) được sao lưu trước vào out\sd-backup-...; không định dạng, không xoá gì khác.
echo  The card must be FAT32. Only ffboot.bin, ffsys.bin, FMPATCH.BIN and the FUJIMOD\LUTS folder are
echo  written; the 3 old files, if any, are backed up first to out\sd-backup-...; nothing is formatted or deleted.
echo.
echo  Ký tự ổ thẻ SD, ví dụ E; Enter để bỏ qua / SD card drive letter, e.g. E; Enter to skip:
call :ask DRV
if "%DRV%"=="" goto :done
set "DRV=%DRV:~0,1%"
%PS% -File "scripts\copy_to_sd.ps1" -Card "%OUTDIR%\card" -Drive "%DRV%" -Info <nul
if errorlevel 1 goto :sd_refused
echo  Gõ yes để chép vào ổ %DRV%: / Type yes to copy to drive %DRV%:
call :ask ANS
if /i not "%ANS%"=="yes" goto :done
%PS% -File "scripts\copy_to_sd.ps1" -Card "%OUTDIR%\card" -Drive "%DRV%" -Copy -Backup "%OUTDIR%" <nul
if errorlevel 1 goto :sd_failed
goto :done

rem ------------------------------------------------------------ messages
:declined
echo.
echo  Đã dừng, không làm gì thêm. / Stopped; nothing was done.
goto :end

:firmware_missing
echo.
echo  Thiếu hoặc sai firmware. Tải lại đúng file theo link ở trên rồi chạy lại.
echo  Firmware is missing or wrong. Download the exact files from the links above and run again.
goto :end

:no_python
echo.
echo  Cài Python 3 từ https://www.python.org/downloads/ (tick "Add python.exe to PATH"), rồi chạy lại file này.
echo  Install Python 3 from https://www.python.org/downloads/ (tick "Add python.exe to PATH"), then run this file again.
goto :end

:python_restart
echo.
echo  Đã cài Python; đóng cửa sổ này rồi chạy lại file này. / Python is installed; close this window and run this file again.
goto :end

:build_failed
echo.
echo  Tạo thẻ lỗi - xem dòng LỖI ở trên. Không có file thẻ nào được ghi.
echo  Building the card failed - see the ERROR lines above. No card file was written.
goto :end

:sd_refused
echo.
echo  Không chép: ổ này không phù hợp - xem lý do ở trên. / Not copied: this drive is not suitable - see above.
goto :done

:sd_failed
echo.
echo  Chép vào thẻ lỗi - xem ở trên. File cũ đã sao lưu ở out\sd-backup-...
echo  Copying to the card failed - see above. The old files are backed up in out\sd-backup-...
goto :done

:done
echo.
echo  File thẻ / Card files: %OUTDIR%\card
echo  Bật máy bằng thẻ: giữ nút vòng xoay sau + Delete khi bật. Chỉ firmware 2.11.
echo  Boot from the card: hold the rear command dial button + Delete while switching on. Firmware 2.11 only.

:end
echo.
popd
pause
endlocal
exit /b

:ask
rem :ask VAR - read one answer into VAR under the original code page, then switch back to UTF-8.
if defined OLDCP chcp %OLDCP% <nul >nul
set "%~1="
set /p "%~1=> "
chcp 65001 <nul >nul
exit /b 0

:detect
rem :detect - PY = a Python 3.8+ command, or empty.
set "PY="
py -3 -c "%CHECK%" <nul >nul 2>nul && set "PY=py -3"
if defined PY exit /b 0
python -c "%CHECK%" <nul >nul 2>nul && set "PY=python"
if defined PY exit /b 0
python3 -c "%CHECK%" <nul >nul 2>nul && set "PY=python3"
if defined PY exit /b 0
for %%d in (313 312 311 310 39 38) do (
  if not defined PY if exist "%LocalAppData%\Programs\Python\Python%%d\python.exe" (
    "%LocalAppData%\Programs\Python\Python%%d\python.exe" -c "%CHECK%" <nul >nul 2>nul && set "PY="%LocalAppData%\Programs\Python\Python%%d\python.exe""
  )
)
exit /b 0
