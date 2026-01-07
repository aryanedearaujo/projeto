import sqlite3

# Cria o arquivo do banco e abre a conexão
conexao = sqlite3.connect('monitoramento_acoes.db')
cursor = conexao.cursor()

# Cria a tabela de histórico
cursor.execute('''
    CREATE TABLE IF NOT EXISTS historico_precos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticker TEXT NOT NULL,
        preco REAL NOT NULL,
        data_extracao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

conexao.commit()
conexao.close()
print("✅ Banco de dados 'monitoramento_acoes.db' criado com sucesso!")