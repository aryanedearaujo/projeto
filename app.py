import requests
import pandas as pd
import matplotlib.pyplot as plt
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
import os
import sqlite3
from dotenv import load_dotenv

# 1. CARREGAMENTO DE CONFIGURAÇÕES
# Busca as senhas do arquivo .env para não expô-las no GitHub
load_dotenv()

# Desativa avisos de certificados SSL (comum em redes corporativas/Windows)
requests.packages.urllib3.disable_warnings()

def salvar_no_banco(ticker, preco):
    """ ETAPA 2: PERSISTÊNCIA (SQL) - Salva o preço no banco de dados local """
    try:
        # Conecta ao banco de dados criado pelo script criar_banco.py
        conn = sqlite3.connect('monitoramento_acoes.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO historico_precos (ticker, preco) VALUES (?, ?)", (ticker, preco))
        conn.commit()
        conn.close()
        print(f"📊 Dados de {ticker} (U$ {preco}) salvos no SQLite!")
    except Exception as e:
        print(f"❌ Erro ao salvar no banco: {e}")

def buscar_dados_e_grafico(ticker):
    """ ETAPA 1: EXTRAÇÃO E VISUALIZAÇÃO - Busca dados do Yahoo Finance e gera gráfico """
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=7d&interval=1d"
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    # Busca os dados via API
    resposta = requests.get(url, headers=headers, verify=False).json()
    
    # Extrai preços e datas
    precos = resposta['chart']['result'][0]['indicators']['quote'][0]['close']
    timestamps = resposta['chart']['result'][0]['timestamp']
    datas = pd.to_datetime(timestamps, unit='s').strftime('%d/%m')
    
    # Gera o gráfico de tendência
    plt.figure(figsize=(6, 3))
    plt.plot(datas, precos, marker='o', color='#3498db', linewidth=2)
    plt.title(f"Tendência 7 Dias - {ticker}")
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig("grafico.png") 
    plt.close()
    
    return round(precos[-1], 2)

def enviar_email_refinado(ticker, preco, caminho_grafico):
    """ ETAPA 3: ENTREGA (SMTP/HTML) - Envia o alerta formatado """
    # Busca credenciais do .env
    usuario = os.getenv("MAILTRAP_USER")
    senha = os.getenv("MAILTRAP_PASSWORD")
    
    if not usuario or not senha:
        print("❌ ERRO: Credenciais MAILTRAP_USER ou MAILTRAP_PASSWORD não encontradas no .env")
        return

    msg = MIMEMultipart()
    msg["Subject"] = f"📊 Alerta de Preço: {ticker} em U$ {preco}"
    msg["From"] = "robo@alerta.com"
    msg["To"] = "aryane@teste.com"

    # Lógica de cor baseada no preço
    cor = "#e74c3c" if preco > 130 else "#27ae60"
    
    html = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
            <div style="max-width: 600px; margin: auto; border: 1px solid #ddd; padding: 20px; border-radius: 10px;">
                <h2 style="color: #2c3e50;">Relatório de Monitoramento: {ticker}</h2>
                <hr>
                <p>O robô capturou um novo valor para o ativo hoje:</p>
                <table border="0" cellpadding="10" style="width: 100%; background: #f9f9f9; border-radius: 5px;">
                    <tr>
                        <td><strong>Ativo:</strong></td>
                        <td>{ticker}</td>
                    </tr>
                    <tr>
                        <td><strong>Preço Atual:</strong></td>
                        <td style="color: {cor}; font-size: 20px; font-weight: bold;">U$ {preco}</td>
                    </tr>
                </table>
                <p><strong>Gráfico de Tendência (7 dias):</strong></p>
                <img src="cid:image1" style="width: 100%; height: auto; border-radius: 5px;">
                <p style="font-size: 12px; color: #999; margin-top: 20px;">Este é um alerta automático gerado pelo seu Pipeline de Dados em Python.</p>
            </div>
        </body>
    </html>
    """
    msg.attach(MIMEText(html, "html"))

    # Anexa o gráfico gerado
    try:
        with open(caminho_grafico, 'rb') as f:
            img = MIMEImage(f.read())
            img.add_header('Content-ID', '<image1>')
            msg.attach(img)
    except FileNotFoundError:
        print("⚠️ Aviso: Arquivo grafico.png não encontrado para anexar.")

    # Envio via servidor SMTP do Mailtrap
    try:
        with smtplib.SMTP("sandbox.smtp.mailtrap.io", 587) as server:
            server.starttls()
            server.login(usuario, senha)
            server.send_message(msg)
        print("✅ E-mail enviado com sucesso!")
    except Exception as e:
        print(f"❌ Erro no envio de e-mail: {e}")

# --- EXECUÇÃO DO PIPELINE (ORQUESTRAÇÃO) ---
if __name__ == "__main__":
    TICKER = "NVDA"
    print(f"🚀 Iniciando monitoramento para {TICKER}...")
    
    try:
        # 1. Extração e Gráfico
        valor = buscar_dados_e_grafico(TICKER)
        
        # 2. Persistência em Banco de Dados
        salvar_no_banco(TICKER, valor)
        
        # 3. Notificação
        enviar_email_refinado(TICKER, valor, "grafico.png")
        
        print("🏁 Processo finalizado com sucesso!")
    except Exception as e:
        print(f"⚠️ Falha crítica no pipeline: {e}")