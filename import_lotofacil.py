import os
import sys
import sqlite3
import pandas as pd
from datetime import datetime

def setup_database():
    """Cria o banco de dados e as tabelas necessárias."""
    db_path = 'lotofacil.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Tabela de concursos
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS concursos (
        concurso INTEGER PRIMARY KEY,
        data_sorteio DATE,
        d1 INTEGER, d2 INTEGER, d3 INTEGER, d4 INTEGER, d5 INTEGER,
        d6 INTEGER, d7 INTEGER, d8 INTEGER, d9 INTEGER, d10 INTEGER,
        d11 INTEGER, d12 INTEGER, d13 INTEGER, d14 INTEGER, d15 INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(concurso)
    )
    ''')
    
    # Tabela de logs de importação
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS import_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        import_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        rows_imported INTEGER,
        status TEXT
    )
    ''')
    
    conn.commit()
    conn.close()
    return db_path

def check_excel_structure(file_path):
    """Verifica a estrutura do arquivo Excel."""
    try:
        # Ler o arquivo Excel
        xls = pd.ExcelFile(file_path)
        print(f"\nPlanilhas encontradas: {xls.sheet_names}")
        
        # Verificar a primeira planilha
        df = pd.read_excel(file_path, sheet_name=0)
        print("\nEstrutura do arquivo:")
        print(f"Número de linhas: {len(df)}")
        print(f"Colunas: {list(df.columns)}\n")
        
        # Mostrar as primeiras linhas
        print("Primeiras 2 linhas do arquivo:")
        print(df.head(2).to_string())
        
        return True, df
        
    except Exception as e:
        print(f"Erro ao ler o arquivo: {str(e)}")
        return False, None

def import_data(db_path, file_path, df):
    """Importa os dados para o banco de dados."""
    try:
        # Padronizar os nomes das colunas
        df.columns = [str(col).strip().lower() for col in df.columns]
        
        # Verificar colunas necessárias
        # Primeiro, tentar com o formato 'd1', 'd2', etc.
        required_columns = ['concurso', 'data'] + [f'd{i}' for i in range(1, 16)]
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        # Se não encontrar as colunas no formato 'dX', tentar com 'bola X'
        if missing_columns and all(f'd{i}' in missing_columns for i in range(1, 16)):
            bola_columns = ['concurso', 'data'] + [f'bola {i}' for i in range(1, 16)]
            if all(col in df.columns for col in bola_columns):
                # Renomear as colunas 'bola X' para 'dX'
                rename_map = {f'bola {i}': f'd{i}' for i in range(1, 16)}
                df = df.rename(columns=rename_map)
                required_columns = ['concurso', 'data'] + [f'd{i}' for i in range(1, 16)]
                missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"\nErro: As seguintes colunas não foram encontradas: {', '.join(missing_columns)}")
            return False
        
        # Processar os dados
        df = df[required_columns].copy()
        
        # Converter a data para o formato correto
        df['data'] = pd.to_datetime(df['data'], dayfirst=True, errors='coerce')
        
        # Remover linhas com dados inválidos
        initial_count = len(df)
        df = df.dropna(subset=['data'] + [f'd{i}' for i in range(1, 16)])
        
        # Verificar se os números estão no intervalo correto (1-25)
        for i in range(1, 16):
            df[f'd{i}'] = pd.to_numeric(df[f'd{i}'], errors='coerce').astype('Int64')
            df = df[df[f'd{i}'].between(1, 25)]
        
        # Remover concursos duplicados
        df = df.drop_duplicates(subset=['concurso'], keep='first')
        
        if df.empty:
            print("Nenhum dado válido para importar após a validação.")
            return False
        
        # Conectar ao banco de dados
        conn = sqlite3.connect(db_path)
        
        # Verificar quais concursos já existem
        existing = pd.read_sql("SELECT concurso FROM concursos", conn)
        
        if not existing.empty:
            df = df[~df['concurso'].isin(existing['concurso'])]
            
            if df.empty:
                print("\nTodos os concursos já foram importados anteriormente.")
                conn.close()
                return True
        
        # Ordenar por concurso
        df = df.sort_values('concurso')
        
        # Inserir no banco de dados
        df.to_sql('concursos', conn, if_exists='append', index=False)
        
        # Registrar a importação
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO import_logs (filename, rows_imported, status)
            VALUES (?, ?, ?)
            """,
            (os.path.basename(file_path), len(df), 'success')
        )
        
        conn.commit()
        conn.close()
        
        print(f"\nImportação concluída com sucesso!")
        print(f"- Concursos importados: {len(df)}")
        print(f"- Primeiro concurso: {df['concurso'].min()}")
        print(f"- Último concurso: {df['concurso'].max()}")
        print(f"- Período: {df['data'].min().strftime('%d/%m/%Y')} a {df['data'].max().strftime('%d/%m/%Y')}")
        
        return True
        
    except Exception as e:
        print(f"\nErro durante a importação: {str(e)}")
        return False

def main():
    print("=== Importador de Dados Lotofácil ===\n")
    
    # Configurar o banco de dados
    print("Configurando o banco de dados...")
    db_path = setup_database()
    print(f"Banco de dados configurado: {os.path.abspath(db_path)}")
    
    # Verificar se o arquivo foi fornecido como argumento
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = input("\nDigite o caminho para o arquivo Excel: ")
    
    # Verificar se o arquivo existe
    if not os.path.exists(file_path):
        print(f"\nErro: O arquivo '{file_path}' não foi encontrado.")
        return
    
    # Verificar a estrutura do arquivo
    print(f"\nVerificando o arquivo: {file_path}")
    success, df = check_excel_structure(file_path)
    
    if not success or df is None:
        print("\nNão foi possível continuar com a importação.")
        return
    
    # Perguntar se deseja continuar com a importação
    resposta = input("\nDeseja continuar com a importação? (s/n): ").strip().lower()
    
    if resposta == 's':
        print("\nIniciando a importação...")
        success = import_data(db_path, file_path, df)
        
        if success:
            # Mostrar estatísticas do banco de dados
            try:
                conn = sqlite3.connect(db_path)
                total = pd.read_sql("SELECT COUNT(*) as total FROM concursos", conn).iloc[0]['total']
                primeiro = pd.read_sql("SELECT MIN(concurso) as primeiro FROM concursos", conn).iloc[0]['primeiro']
                ultimo = pd.read_sql("SELECT MAX(concurso) as ultimo FROM concursos", conn).iloc[0]['ultimo']
                data_min = pd.read_sql("SELECT MIN(data_sorteio) as data_min FROM concursos", conn).iloc[0]['data_min']
                data_max = pd.read_sql("SELECT MAX(data_sorteio) as data_max FROM concursos", conn).iloc[0]['data_max']
                
                print("\n=== Estatísticas do Banco de Dados ===")
                print(f"Total de concursos: {total}")
                print(f"Primeiro concurso: {primeiro} ({data_min})")
                print(f"Último concurso: {ultimo} ({data_max})")
                
            except Exception as e:
                print(f"Erro ao obter estatísticas: {str(e)}")
            finally:
                conn.close()
    else:
        print("\nImportação cancelada pelo usuário.")

if __name__ == "__main__":
    main()
