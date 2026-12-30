@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set PY=.venv\Scripts\python.exe

if not exist %PY% (
  echo İlk kurulum yapılıyor. İnternet gerekir, birkaç dakika sürebilir.
  py -3.12 -m venv .venv
)
if not exist %PY% (
  echo Python 3.12 bulunamadı. https://www.python.org/downloads/ adresinden kurup bu dosyayı yeniden açın.
  pause
  exit /b 1
)
fc requirements.txt .venv\kurulu.txt >nul 2>&1 || call :paketler || (
  echo Paketler kurulamadı. İnternet bağlantısını denetleyip bu dosyayı yeniden açın.
  pause
  exit /b 1
)
if not exist data\ocak\kaynak\PlaypitSurf.obj %PY% ocak\indir.py || echo Örnek çizimler indirilemedi; kendi çiziminizi yine de yükleyebilirsiniz.
%PY% web\sunucu.py --ac
pause
exit /b

:paketler
%PY% -m ensurepip >nul 2>&1
%PY% -m pip install --disable-pip-version-check -r requirements.txt || exit /b 1
copy /y requirements.txt .venv\kurulu.txt >nul
exit /b 0
