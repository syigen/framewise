@echo off
rem Windows entry point for ./anim. Runs it with the bash that comes with Git for Windows.
setlocal EnableExtensions DisableDelayedExpansion
set "BASH=%BLOOD_BASH%"
if not defined BASH if exist "%ProgramFiles%\Git\bin\bash.exe" set "BASH=%ProgramFiles%\Git\bin\bash.exe"
if not defined BASH if exist "%LocalAppData%\Programs\Git\bin\bash.exe" set "BASH=%LocalAppData%\Programs\Git\bin\bash.exe"
if not defined BASH for /f "delims=" %%G in ('where.exe git.exe 2^>nul') do if not defined BASH if exist "%%~dpG..\bin\bash.exe" set "BASH=%%~dpG..\bin\bash.exe"
if not defined BASH (
  echo anim: Git Bash not found; install Git for Windows or set BLOOD_BASH to bash.exe>&2
  exit /b 1
)
"%BASH%" --noprofile --norc "%~dp0anim" %*
exit /b %ERRORLEVEL%
