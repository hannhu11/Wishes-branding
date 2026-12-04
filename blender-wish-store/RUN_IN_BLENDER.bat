@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul

echo ========================================================================
echo   WISH PASTRY 3D STOREFRONT - BLENDER BUILDER (GFA26GD60)
echo ========================================================================
echo.

set "ROOT_DIR=%~dp0"
set "SCRIPT=%ROOT_DIR%scripts\build_wish_store_blender.py"
set "BLENDER_EXE="

where blender >nul 2>nul
if %errorlevel%==0 (
    for /f "delims=" %%I in ('where blender') do (
        set "BLENDER_EXE=%%I"
        goto :found
    )
)

for %%V in (5.1 5.0 4.5 4.4 4.3 4.2 4.1 4.0 3.6) do (
    if exist "C:\Program Files\Blender Foundation\Blender %%V\blender.exe" (
        set "BLENDER_EXE=C:\Program Files\Blender Foundation\Blender %%V\blender.exe"
        goto :found
    )
)

for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do (
    if exist "%%~fD\blender.exe" (
        set "BLENDER_EXE=%%~fD\blender.exe"
        goto :found
    )
)

echo [CHUA TIM THAY BLENDER TREN MAY TINH]
echo.
echo Ban co the xem NGAY mo hinh 3D ma KHONG can cai Blender bang cach mo:
echo   - exports\WISH_Pastry_Store_3D.glb         (Windows 3D Viewer / Web / Figma)
echo   - exports\WISH_Pastry_Store_Cutaway.glb    (Mo hinh Dollhouse Cutaway)
echo.
echo Neu muon tao file .blend goc va render anh Cycles:
echo   1. Tai Blender (mien phi ~350MB): https://www.blender.org/download/
echo   2. Cai dat vao C:\Program Files\Blender Foundation\
echo   3. Chay lai file RUN_IN_BLENDER.bat nay!
echo.
pause
exit /b 1

:found
echo [OK] Tim thay Blender: "%BLENDER_EXE%"
echo [..] Dang dung mo hinh WISH Pastry Store va dong goi texture...
"%BLENDER_EXE%" --background --python "%SCRIPT%" -- %*

if %errorlevel% neq 0 (
    echo.
    echo [LOI] Qua trinh chay Blender gap su co. Vui long kiem tra log phia tren.
    pause
    exit /b 1
)

echo.
echo [HOAN TAT] Da tao file: "%ROOT_DIR%exports\WISH_Pastry_Store_3D.blend"
echo (Meo: Chay "RUN_IN_BLENDER.bat --render" de render tu dong 6 goc anh PNG!)
echo.
pause
exit /b 0
