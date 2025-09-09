import pandas as pd
import sqlite3
from datetime import datetime
import os

def main():
    # Caminhos dos arquivos
    excel_file = "Arquivos/lotofacil_resultados.xlsx"
    db_file = "lotofacil_simple.db"
    
    print(f"Iniciando importação do arquivo: {excel_file}")
    
    # 1. Ler o arquivo Excel
    try:
        print("Lendo o arquivo Excel...")
        df = pd.read_excel(excel_file)
        print(f"Total de linhas lidas: {len(df)}")
        
        # Mostrar as primeiras linhas para verificação
        print("\nPrimeiras 2 linhas do arquivo:")
        print(df.head(2).to_string())
        
        # 2. Renomear colunas para o formato esperado (se necessário)
        rename_columns = {}
        for i in range(1, 16):
            bola_col = f'bola {i}'
            if bola_col in df.columns:
                rename_columns[bola_col] = f'd{i}'
        
        if rename_columns:
            print("\nRenomeando colunas...")
            df = df.rename(columns=rename_columns)
        
        # 3. Verificar se todas as colunas necessárias estão presentes
        required_columns = ['Concurso', 'Data'] + [f'd{i}' for i in range(1, 16)]
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"\nErro: As seguintes colunas não foram encontradas: {', '.join(missing_columns)}")
            print("Colunas disponíveis:", list(df.columns))
            return
        
        # 4. Selecionar apenas as colunas necessárias e renomear para o padrão do banco
        df = df[required_columns].copy()
        df = df.rename(columns={
            'Concurso': 'concurso',
            'Data': 'data_sorteio'
        })
        
        # Converter tipos de dados
        print("\nConvertendo tipos de dados...")
        # Converter para datetime
        df['data_sorteio'] = pd.to_datetime(df['data_sorteio'], dayfirst=True, errors='coerce')
        
        # Verificar se há datas inválidas
        invalid_dates = df['data_sorteio'].isna()
        if invalid_dates.any():
            print(f"  Aviso: {invalid_dates.sum()} datas inválidas encontradas.")
            # Remover linhas com datas inválidas
            df = df[~invalid_dates]
        
        # Converter datas para strings no formato ISO 8601 (YYYY-MM-DD)
        df['data_sorteio'] = df['data_sorteio'].dt.strftime('%Y-%m-%d')
        
        # 6. Conectar ao banco de dados SQLite
        print(f"\nConectando ao banco de dados: {db_file}")
        conn = sqlite3.connect(db_file)
        
        # 7. Criar a tabela se não existir
        print("Criando tabela 'concursos'...")
        cursor = conn.cursor()
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS concursos (
            concurso INTEGER PRIMARY KEY,
            data_sorteio DATE,
            d1 INTEGER, d2 INTEGER, d3 INTEGER, d4 INTEGER, d5 INTEGER,
            d6 INTEGER, d7 INTEGER, d8 INTEGER, d9 INTEGER, d10 INTEGER,
            d11 INTEGER, d12 INTEGER, d13 INTEGER, d14 INTEGER, d15 INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # 8. Verificar concursos existentes
        cursor.execute("SELECT concurso FROM concursos")
        existing_concursos = {row[0] for row in cursor.fetchall()}
        
        # 9. Filtrar apenas concursos novos
        new_concursos = df[~df['concurso'].isin(existing_concursos)]
        
        if len(new_concursos) == 0:
            print("\nTodos os concursos já foram importados anteriormente.")
        else:
            print(f"\nImportando {len(new_concursos)} novos concursos...")
            
            # 10. Inserir os novos concursos
            cols = ['concurso', 'data_sorteio'] + [f'd{i}' for i in range(1, 16)]
            placeholders = ', '.join(['?'] * len(cols))
            
            cursor.executemany(
                f"INSERT INTO concursos ({', '.join(cols)}) VALUES ({placeholders})",
                new_concursos[cols].values.tolist()
            )
            
            conn.commit()
            print(f"Importação concluída com sucesso! {cursor.rowcount} registros inseridos.")
        
        # 11. Mostrar estatísticas
        cursor.execute("SELECT COUNT(*) as total, MIN(concurso) as primeiro, MAX(concurso) as ultimo FROM concursos")
        stats = cursor.fetchone()
        print("\n=== Estatísticas do Banco de Dados ===")
        print(f"Total de concursos: {stats[0]}")
        print(f"Primeiro concurso: {stats[1]}")
        print(f"Último concurso: {stats[2]}")
        
    except Exception as e:
        print(f"\nErro durante a importação: {str(e)}")
        raise
    
    finally:
        if 'conn' in locals():
            conn.close()
            print("\nConexão com o banco de dados fechada.")

if __name__ == "__main__":
    main()
