@echo off
cd /d "C:\project\foodcal-tracker\frontend"
if not exist "node_modules" (
   echo Устанавливаются зависимости фронтенда...
   call npm install
)
echo Фронтенд запускается...
set DANGEROUSLY_DISABLE_HOST_CHECK=true
npm start
pause
