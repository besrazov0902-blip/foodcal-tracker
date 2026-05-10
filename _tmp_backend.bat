@echo off
cd /d "C:\project\foodcal-tracker\backend"
if not exist "venv\Scripts\activate" (
   echo [ОШИБКА] Виртуальное окружение не найдено в C:\project\foodcal-tracker\backend
   pause
   exit /b 1
)
call venv310\Scripts\activate
echo Бэкенд запускается...
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
pause
