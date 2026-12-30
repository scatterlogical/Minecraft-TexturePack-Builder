@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHON=python"
where py.exe >nul 2>&1
if not errorlevel 1 set "PYTHON=py -3"
%PYTHON% -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>&1
if errorlevel 1 (
    echo Python 3.10 or newer is required. Install it from python.org.
    pause
    popd
    exit /b 1
)
if not "%~1"=="" goto CommandLine
set "instance=%APPDATA%\PrismLauncher\instances\Scatternauts - Development\minecraft"
if exist "%instance%\mods" goto SelectProfile
set "instance="
set /p "instance=Path to the dev instance minecraft folder: "
set "instance=%instance:"=%"
if not defined instance goto Failed
:SelectProfile
echo.
echo Dev instance: "%instance%"
set "profile=full"
set /p "profile=Profile: full (128x), lite (64x), or both [full]: "
if /i "%profile%"=="full" (
    set "profile=full"
    goto SelectRemaps
)
if /i "%profile%"=="lite" (
    set "profile=lite"
    goto SelectRemaps
)
if /i "%profile%"=="both" (
    set "profile=both"
    goto SelectRemaps
)
echo Invalid profile.
goto SelectProfile
:SelectRemaps
echo.
echo standard = General matches, curated additions and Silent Gear core
echo wide     = Standard plus broader substitutions and ordinary Rechiseled models
echo all      = Wide plus experimental Silent Gear sets
echo max      = All plus legacy donors, models, runtime remaps and shared atlas sprites
echo exact    = Matching fingerprints only
set "remaps=max"
set /p "remaps=Remap mode [max]: "
set "flat="
set "geometry="
set "extra="
if /i "%remaps%"=="standard" (
    set "remaps=standard"
    goto SelectFlat
)
if /i "%remaps%"=="wide" (
    set "remaps=wide"
    goto SelectFlat
)
if /i "%remaps%"=="all" (
    set "remaps=all"
    goto SelectFlat
)
if /i "%remaps%"=="max" (
    set "remaps=max"
    goto SelectFlat
)
if /i "%remaps%"=="exact" (
    set "remaps=exact"
    goto SelectInstall
)
echo Invalid mode.
goto SelectRemaps
:SelectFlat
echo.
echo Flat faces disable connected edges on matched cubes. Max keeps supported native sets.
set "answer=N"
set "choices=y/N"
if /i "%remaps%"=="max" (
    set "answer=Y"
    set "choices=Y/n"
)
set /p "answer=Use flat faces for these cubes? [%choices%]: "
set "flat=--no-flat-connected"
if /i "%answer%"=="Y" set "flat=--flat-connected"
if /i not "%remaps%"=="max" goto SelectInstall
echo.
echo Optional flat Rechiseled models lose connected edges. Other Fusion mods are unchanged.
set "answer=N"
set /p "answer=Use flat faces for matching Rechiseled connections too? [y/N]: "
if /i "%answer%"=="Y" set "flat=%flat% --flat-fusion"
echo.
echo Geometry adds fitted armour, spell binders and Gate Zero models.
echo All also changes Oritech surfaces and Cataclysm shields.
set "answer=all"
set /p "answer=Geometry - off, matched or all [all]: "
if /i "%answer%"=="off" set "geometry=--geometry off"
if /i "%answer%"=="matched" set "geometry=--geometry matched"
if /i "%answer%"=="all" set "geometry=--geometry all"
echo.
echo Sprite atlases use existing donor sheets and whole controls.
set "answer=all"
set /p "answer=Sprite atlases - off, regions or all [all]: "
if /i "%answer%"=="regions" set "extra=--gui-atlas regions"
if /i "%answer%"=="off" set "extra=--gui-atlas off"
echo.
echo Optional Productive Bees world datapack. Build only, never installed automatically.
set "answer=extended"
set /p "answer=Bee tint - off, safe or extended [extended]: "
if /i "%answer%"=="off" set "extra=%extra% --bee-tint off"
if /i "%answer%"=="safe" set "extra=%extra% --bee-tint safe"
if /i "%answer%"=="extended" set "extra=%extra% --bee-tint extended"
:SelectInstall
set "install="
if /i "%profile%"=="both" goto Build
echo.
echo Build writes only to local output and cache.
echo Install activates the stack in the dev instance. Close Minecraft first.
echo Refresh updates the active donor and remap ZIPs only. Then reload with F3+T.
set "answer=build"
set /p "answer=Action - build, install or refresh [build]: "
if /i "%answer%"=="build" goto Build
if /i "%answer%"=="install" (
    set "install=--install"
    goto Build
)
if /i "%answer%"=="refresh" (
    set "install=--refresh"
    goto Build
)
echo Invalid action.
goto SelectInstall
:Build
%PYTHON% "Build.py" --instance "%instance%" --profile "%profile%" --remaps "%remaps%" %flat% %geometry% ^
    %extra% %install%
if errorlevel 1 goto Failed
echo.
echo Completed. See Generated for the selected profile and its load order.
pause
popd
exit /b 0
:CommandLine
%PYTHON% "Build.py" %*
set "result=%ERRORLEVEL%"
popd
exit /b %result%
:Failed
echo.
echo Build failed. Review the message above.
pause
popd
exit /b 1
