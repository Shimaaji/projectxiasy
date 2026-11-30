set WORKSPACE=..
set LUBAN_DLL=Luban\Luban.dll
set CONF_ROOT=.

dotnet %LUBAN_DLL% ^
    -t all ^
    -d json ^
    -c cs-simple-json ^
    --conf %CONF_ROOT%\luban.conf ^
    -x outputDataDir=output ^
    -x outputCodeDir=%WORKSPACE%\client\Assets\Scripts\Config
pause
