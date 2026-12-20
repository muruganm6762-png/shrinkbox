@echo off
setlocal
set "ROOT=D:\shrinkbox"
set "LLAMA=C:\Users\acer\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe\llama-completion.exe"
if "%~1"=="" (
  python "%ROOT%\launcher.py" "%ROOT%\manifest-smol.json" "%LLAMA%" "<|im_start|>system\nYou are a helpful AI assistant named SmolLM, trained by Hugging Face.<|im_end|>\n<|im_start|>user\nReply with OK in one sentence.<|im_end|>\n<|im_start|>assistant\n"
) else (
  python "%ROOT%\launcher.py" "%ROOT%\manifest-smol.json" "%LLAMA%" "<|im_start|>system\nYou are a helpful AI assistant named SmolLM, trained by Hugging Face.<|im_end|>\n<|im_start|>user\n%~1<|im_end|>\n<|im_start|>assistant\n"
)
