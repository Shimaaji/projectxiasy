set WORKSPACE=..
set LUBAN_DLL=Luban\Luban.dll
set CONF_ROOT=.

dotnet %LUBAN_DLL% ^
    -t client ^
    -d json ^
    -c cs-simple-json ^
    --conf %CONF_ROOT%\luban.conf ^
    -x outputDataDir=output/json ^
    -x outputCodeDir=%WORKSPACE%\client\Assets\Scripts\Luban\Gen
pause
