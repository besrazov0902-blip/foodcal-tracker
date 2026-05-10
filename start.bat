@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ================================
echo   FoodCal Tracker - запуск проекта
echo ================================
echo.


:: 2. Создаём временные bat-файлы для бэкенда и фронтенда
set "CURDIR=%~dp0"
set "BACKEND_SCRIPT=%CURDIR%_tmp_backend.bat"
set "FRONTEND_SCRIPT=%CURDIR%_tmp_frontend.bat"

:: Файл для бэкенда
(
echo @echo off
echo cd /d "%CURDIR%backend"
echo if not exist "venv\Scripts\activate" ^(
echo    echo [ОШИБКА] Виртуальное окружение не найдено в %CURDIR%backend
echo    pause
echo    exit /b 1
echo ^)
echo call venv310\Scripts\activate
echo echo Бэкенд запускается...
echo uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
echo pause
) > "%BACKEND_SCRIPT%"

:: Файл для фронтенда
(
echo @echo off
echo cd /d "%CURDIR%frontend"
echo if not exist "node_modules" ^(
echo    echo Устанавливаются зависимости фронтенда...
echo    call npm install
echo ^)
echo echo Фронтенд запускается...
echo set DANGEROUSLY_DISABLE_HOST_CHECK=true
echo npm start
echo pause
) > "%FRONTEND_SCRIPT%"

:: 3. Запускаем их в отдельных окнах
echo Запуск бэкенда...
start "FoodCal Backend" cmd /k "%BACKEND_SCRIPT%"
echo Запуск фронтенда...
start "FoodCal Frontend" cmd /k "%FRONTEND_SCRIPT%"

:: 4. Ждём пару секунд, чтобы убедиться, что окна открылись
timeout /t 5 /nobreak >nul

:: 5. Удаляем временные скрипты (можно закомментировать, если хотите сохранить)
:: del "%BACKEND_SCRIPT%" 2>nul
:: del "%FRONTEND_SCRIPT%" 2>nul

echo.
echo ================================
echo Проект запускается!
echo Бэкенд: http://localhost:8000
echo Фронтенд: http://localhost:3000
echo Если окна закрылись — смотрите текст ошибок в них.
echo ================================
echo Нажмите любую клавишу для выхода из этого окна...
pause >nul