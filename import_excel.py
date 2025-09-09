import pandas as pd
import sqlite3
from sqlalchemy import create_engine
from datetime import datetime
import os

def create_tables(engine):
    """Cria as tabelas necessárias no banco de dados."""
    with engine.connect() as conn:
        # Tabela de concursos
        conn.execute("""
        CREATE TABLE IF NOT EXISTS concursos (
            concurso INTEGER PRIMARY KEY,
            data_sorteio DATE,
            d1 INTEGER, d2 INTEGER, d3 INTEGER, d4 INTEGER, d5 INTEGER,
            d6 INTEGER, d7 INTEGER, d8 INTEGER, d9 INTEGER, d10 INTEGER,
            d11 INTEGER, d12 INTEGER, d13 INTEGER, d14 INTEGER, d15 INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Tabela para controle de importação
        conn.execute("""
        CREATE TABLE IF NOT EXISTS import_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            import_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            rows_imported INTEGER,
            status TEXT
        )
        """)
        conn.commit()

def import_excel_to_db(file_path):
    """Importa dados do arquivo Excel para o banco de dados."""
    # Conectar ao banco de dados
    db_path = os.path.join(os.path.dirname(__file__), 'lotofacil.db')
    engine = create_engine(f'sqlite:///{db_path}')
    
    # Criar tabelas se não existirem
    create_tables(engine)
    
    try:
        # Ler o arquivo Excel
        print(f"Lendo o arquivo: {file_path}")
        df = pd.read_excel(file_path)
        
        # Padronizar os nomes das colunas para minúsculas
        df.columns = [str(col).strip().lower() for col in df.columns]
        
        # Verificar se as colunas necessárias existem
        required_columns = ['concurso', 'data'] + [f'd{i}' for i in range(1, 16)]
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"Erro: As seguintes colunas não foram encontradas no arquivo: {', '.join(missing_columns)}")
            return False
        
        # Converter a data para o formato correto
        df['data'] = pd.to_datetime(df['data'], dayfirst=True, errors='coerce')
        
        # Remover linhas com dados inválidos
        initial_count = len(df)
        df = df.dropna(subset=['data'] + [f'd{i}' for i in range(1, 16)]
        
        # Verificar se os números estão no intervalo correto (1-25)
        for i in range(1, 16):
            df[f'd{i}'] = pd.to_numeric(df[f'd{i}'], errors='coerce').astype('Int64')
            df = df[df[f'd{i}'].between(1, 25)]
        
        # Remover concursos duplicados
        df = df.drop_duplicates(subset=['concurso'], keep='first')
        
        # Verificar se existem concursos para importar
        if df.empty:
            print("Nenhum dado válido para importar.")
            return False
        
        # Verificar quais concursos já existem no banco
        with engine.connect() as conn:
            existing = pd.read_sql("SELECT concurso FROM concursos", conn)
            
            if not existing.empty:
                df = df[~df['concurso'].isin(existing['concurso'])]
                
                if df.empty:
                    print("Todos os concursos já foram importados anteriormente.")
                    return True
        
        # Ordenar por concurso
        df = df.sort_values('concurso')
        
        # Salvar no banco de dados
        df.to_sql('concursos', engine, if_exists='append', index=False)
        
        # Registrar a importação
        with engine.connect() as conn:
            conn.execute(
                """
                INSERT INTO import_logs (filename, rows_imported, status)
                VALUES (:filename, :rows_imported, 'success')
                """,
                {
                    'filename': os.path.basename(file_path),
                    'rows_imported': len(df)
                }
            )
            conn.commit()
        
        print(f"Importação concluída com sucesso! {len(df)} concursos importados.")
        return True
        
    except Exception as e:
        print(f"Erro durante a importação: {str(e)}")
        
        # Registrar o erro no log
        try:
            with engine.connect() as conn:
                conn.execute(
                    """
                    INSERT INTO import_logs (filename, status)
                    VALUES (:filename, :status)
                    """,
                    {
                        'filename': os.path.basename(file_path),
                        'status': f'error: {str(e)}'
                    }
                )
                conn.commit()
        except:
            pass
            
        return False

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 2:
        print("Uso: python import_excel.py <caminho_para_arquivo_excel>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    if not os.path.exists(file_path):
        print(f"Erro: O arquivo '{file_path}' não foi encontrado.")
        sys.exit(1)
    
    success = import_excel_to_db(file_path)
    sys.exit(0 if success else 1)
