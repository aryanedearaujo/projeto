@echo off
:: Garante que o prompt entenda acentos (UTF-8)
chcp 65001 > nul

:: Usa o caminho direto para o Python e para a pasta
:: O comando /d garante a troca de disco se necessário
cd /d "C:\Users\Aryane Araújo\OneDrive\Documentos\meu_alerta_python"

:: Tenta rodar o python. Se der erro, ele vai te avisar abaixo
python app.py

:: Se o código falhar, a janela não fecha para você ler o motivo
if %errorlevel% neq 0 (
    echo.
    echo Houve um erro na execucao do Python.
    pause
)