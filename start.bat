@echo off
echo ========================================
echo Twitter Wrapped 2025 - Hizli Baslangic
echo ========================================
echo.

echo [1/3] Python kurulumu kontrol ediliyor...
python --version >nul 2>&1
if errorlevel 1 (
    echo HATA: Python bulunamadi! Lutfen Python 3.8+ yukleyin.
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [2/3] Bagimliliklar yukleniyor...
pip install -r requirements.txt
if errorlevel 1 (
    echo HATA: Bagimliliklar yuklenemedi!
    pause
    exit /b 1
)

echo [3/3] Backend sunucusu baslatiliyor...
echo.
echo ========================================
echo Backend HAZIR: http://localhost:5000
echo Frontend icin: frontend\index.html dosyasini tarayicinizda acin
echo ========================================
echo.

cd backend
python app.py

pause
