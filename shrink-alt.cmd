@echo off
setlocal
set "ROOT=D:\shrinkbox"
set "LLAMA=C:\Users\acer\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe\llama-completion.exe"
if "%~1"=="" (
  python "%ROOT%\launcher.py" "%ROOT%\manifest-alt.json" "%LLAMA%" "Reply with OK in one sentence."
) else (
  python "%ROOT%\launcher.py" "%ROOT%\manifest-alt.json" "%LLAMA%" %*
)
