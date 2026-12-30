@echo off
rem TaoThe-CreateCard.bat - X-T20 2.11 fast SD card E22b (SD boot v2). Vietnamese + English.
rem Builds ffboot.bin, ffsys.bin and FMPATCH.BIN in about 15 seconds with Python, from builder\xt20-211-e22b.xt20patch
rem (no Fujifilm bytes) and the three Fujifilm firmware files the user downloads. Optional: copy them to an SD card.
rem builder\ is exported from the maintainer repository (builder\SOURCE.txt).
setlocal EnableExtensions DisableDelayedExpansion
rem Child commands that need no input read from nul, so they never take the user's answers.
rem The console stays on UTF-8 (65001) from here to the end: changing the code page makes Windows Terminal redraw
rem and scroll the window, which hid each question. The original code page is restored after the last key press.
set "OLDCP="
for /f "tokens=*" %%a in ('chcp ^<nul') do for %%b in (%%a) do set "OLDCP=%%~b"
set "OLDCP=%OLDCP:.=%"
chcp 65001 <nul >nul
title X-T20 SD card builder - E22b
pushd "%~dp0"
rem A PSModulePath inherited from PowerShell 7 can break Windows PowerShell 5.1 module loading.
set "PSModulePath="
set "PS=powershell -NoProfile -ExecutionPolicy Bypass"
set "OUTDIR=%~dp0out"
set "CHECK=import sys; sys.exit(0 if sys.version_info[:2] >= (3, 8) else 1)"

echo ====================================================================
echo  Tạo thẻ SD nhanh cho Fujifilm X-T20, firmware 2.11 - thẻ E22b
echo  Fast SD card for the Fujifilm X-T20, firmware 2.11 - card E22b
echo ====================================================================
echo  MIỄN PHÍ, CẤM BÁN. Nếu bạn đã trả tiền để có công cụ hay thẻ này, người bán không được phép.
echo  FREE, NOT FOR SALE. If you paid for this tool or card, the seller had no permission.
echo  https://github.com/haibangdang/xt20-sd-card-builder
echo ====================================================================
echo.
echo  Công cụ sẽ / This tool will:
echo   1. Hỏi bạn đồng ý điều khoản.        Ask you to accept the terms.
echo   2. Chỉ link tải firmware chính thức. Show the official firmware links.
echo   3. Kiểm SHA-256 các file đã tải.     Check the SHA-256 of your downloads.
echo   4. Tạo thẻ bằng Python, ~15 giây.    Build the card with Python, ~15 s.
echo   5. Tuỳ chọn chép vào thẻ SD.         Optionally copy it to an SD card.
echo.
echo  Mỗi câu hỏi hiện ngay trên dòng có dấu ^>, gõ câu trả lời rồi nhấn Enter.
echo  Each question appears right above the line marked ^>; type the answer, then press Enter.
echo.
echo  ^>^> Nhấn phím bất kỳ để bắt đầu / Press any key to start
pause >nul

rem ------------------------------------------------------------ 1. terms
cls
type "TERMS.txt"
echo.
echo  (Cuộn lên để đọc hết điều khoản / Scroll up to read all the terms)
call :ask ANS "Gõ yes rồi Enter để đồng ý điều khoản / Type yes, then Enter, to accept the terms"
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
echo.
echo  [2] X-H1   Ver.2.15  FWUP0015.DAT   54.407.600 byte
echo      Trang / Page: https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-h1/
echo.
echo  [3] X100VI Ver.1.31  FPUPDATE.DAT  109.251.576 byte
echo      Trang / Page: https://www.fujifilm-x.com/global/support/download/firmware/cameras/x100vi/
echo.
echo  X-H1 và X100VI chỉ được đọc trên máy tính để tính dữ liệu giả lập phim; không chép vào thẻ,
echo  không dùng để cập nhật máy nào. Máy X-T20 của bạn phải đang chạy firmware 2.11.
echo  X-H1 and X100VI are only read on the computer for film-simulation data; never copy them to the card
echo  or use them to update a camera. Your X-T20 must run firmware 2.11.
echo.
call :ask ANS "Gõ open rồi Enter để mở các trang tải; chỉ Enter để bỏ qua / Type open, then Enter, to open the download pages; Enter alone to skip"
if /i not "%ANS%"=="open" goto :ask_folder
start "" "https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-t20/"
start "" "https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-h1/"
start "" "https://www.fujifilm-x.com/global/support/download/firmware/cameras/x100vi/"
echo.
echo.
echo  ^>^> Tải xong cả 3 file rồi nhấn phím bất kỳ / Press any key when all 3 files are downloaded
pause >nul

:ask_folder
rem Enter alone searches the usual places; an answer is one folder (typed, pasted or dragged into the window).
set "FWDIR=%USERPROFILE%\Downloads;%USERPROFILE%\Desktop;%~dp0."
call :ask ANS "Thư mục chứa 3 file (gõ, dán hoặc kéo thả thư mục vào đây); chỉ Enter = tìm trong Downloads, Desktop và thư mục công cụ / Folder with the 3 files (type, paste or drag it here); Enter alone = search Downloads, Desktop and the tool's folder"
if not "%ANS%"=="" set "FWDIR=%ANS%"
:check_folder
set "FWDIR=%FWDIR:"=%"
if not exist "%OUTDIR%" mkdir "%OUTDIR%"
if exist "%OUTDIR%\fw-paths.cmd" del "%OUTDIR%\fw-paths.cmd"
echo.
echo  Đang kiểm SHA-256... / Checking SHA-256...
%PS% -File "scripts\check_firmware.ps1" -Dir "%FWDIR%" -Emit "%OUTDIR%\fw-paths.cmd" <nul
if not errorlevel 1 goto :firmware_ok
call :ask ANS "Chưa đủ 3 file. Nhập thư mục khác rồi Enter; chỉ Enter để thoát / Not all 3 files found. Enter another folder; Enter alone to quit"
if "%ANS%"=="" goto :firmware_missing
set "FWDIR=%ANS%"
goto :check_folder
:firmware_ok
call "%OUTDIR%\fw-paths.cmd"

rem ------------------------------------------------------------ 3. Python
echo.
echo  Đang tìm Python 3.8+... / Looking for Python 3.8+...
call :detect
if defined PY goto :have_python
echo  Chưa có Python 3.8+. / Python 3.8+ was not found.
where winget <nul >nul 2>nul
if errorlevel 1 goto :no_python
call :ask ANS "Gõ yes rồi Enter để cài Python 3.12 bằng winget, chỉ cho tài khoản này / Type yes, then Enter, to install Python 3.12 with winget for this account only"
if /i not "%ANS%"=="yes" goto :no_python
rem --source winget: without it, a certificate error in the Microsoft Store source (msstore) stops the installation.
winget install -e --id Python.Python.3.12 --source winget --scope user --accept-package-agreements --accept-source-agreements
set "WINGET_RC=%errorlevel%"
call :detect
if defined PY goto :have_python
if not "%WINGET_RC%"=="0" goto :python_failed
goto :python_restart
:have_python
%PY% -c "import platform; print(' Python ' + platform.python_version() + ': OK')" <nul

rem ------------------------------------------------------------ 4. build
echo.
echo ====================================================================
echo  Sẵn sàng tạo thẻ E22b. / Ready to build card E22b.
echo  Kết quả / Output: %OUTDIR%\card
echo ====================================================================
call :ask ANS "Gõ yes rồi Enter để tạo thẻ / Type yes, then Enter, to build the card"
if /i not "%ANS%"=="yes" goto :declined
%PY% -I "builder\build_card.py" "%FW1%" "%FW2%" "%FW3%" "builder\xt20-211-e22b.xt20patch" "%OUTDIR%\card" --agree <nul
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
call :ask DRV "Gõ ký tự ổ thẻ SD, ví dụ E, rồi Enter; chỉ Enter để bỏ qua / Type the SD card's drive letter, e.g. E, then Enter; Enter alone to skip"
if "%DRV%"=="" goto :done
set "DRV=%DRV:~0,1%"
%PS% -File "scripts\copy_to_sd.ps1" -Card "%OUTDIR%\card" -Drive "%DRV%" -Info <nul
if errorlevel 1 goto :sd_refused
call :ask ANS "Gõ yes rồi Enter để chép vào ổ %DRV%: / Type yes, then Enter, to copy to drive %DRV%:"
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
echo  Thiếu hoặc sai firmware. Tải đúng 3 file theo link ở bước trước rồi chạy lại.
echo  Firmware is missing or wrong. Download the exact 3 files from the links shown before and run again.
goto :end

:no_python
echo.
echo  Cài Python 3 từ https://www.python.org/downloads/ (tick "Add python.exe to PATH"), rồi chạy lại file này.
echo  Install Python 3 from https://www.python.org/downloads/ (tick "Add python.exe to PATH"), then run this file again.
goto :end

:python_failed
echo.
echo  CHƯA cài được Python: winget báo lỗi, xem ở trên. Cài bằng tay rồi chạy lại file này:
echo  Python was NOT installed: winget reported an error, see above. Install it by hand, then run this file again:
echo   1. Tải / Download: https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe
echo   2. Mở file, tick "Add python.exe to PATH", bấm Install Now. / Open it, tick "Add python.exe to PATH", click Install Now.
echo  Không cần tải lại 3 file firmware. / The 3 firmware files need no new download.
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
echo.
echo ====================================================================
echo  CẢNH BÁO: KHÔNG CHIA SẺ, KHÔNG BÁN 3 FILE NÀY / WARNING: DO NOT SHARE OR SELL THESE 3 FILES
echo ====================================================================
echo  ffboot.bin, ffsys.bin, FMPATCH.BIN có dữ liệu từ firmware của Fujifilm và mã của các tác giả upstream.
echo  Chỉ dùng cho máy của bạn. Đừng gửi, đăng lên mạng hay bán, kể cả trong thẻ SD hoặc file nén.
echo  Ai muốn dùng thì gửi link này để họ tự dựng:
echo  They contain data from Fujifilm's firmware and the upstream authors' code, for your own camera only.
echo  Do not send, upload or sell them, including on an SD card or in an archive.
echo  Send people this link so they can build their own:
echo    https://github.com/haibangdang/xt20-sd-card-builder

:end
echo.
popd
echo  ^>^> Nhấn phím bất kỳ để đóng cửa sổ / Press any key to close this window
pause >nul
if defined OLDCP chcp %OLDCP% <nul >nul
endlocal
exit /b

:ask
rem :ask VAR "question" - print the question right above the input line, then read one answer into VAR.
rem XT20_INPUT_CP is for automated tests only: set /p reads nothing under 65001 when input is redirected.
echo.
echo  ^>^> %~2
if defined XT20_INPUT_CP chcp %XT20_INPUT_CP% <nul >nul
set "ASK_V="
set /p "ASK_V=   > "
if defined XT20_INPUT_CP chcp 65001 <nul >nul
rem Quotes go: a folder dragged or pasted into the window comes quoted when it has spaces.
if defined ASK_V set "ASK_V=%ASK_V:"=%"
set "%~1=%ASK_V%"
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
