import pandas as pd
import sqlite3
import os
from datetime import datetime

def main():
    print("=== Importador de Dados Lotofácil ===\n")
    
    # Configurações
    excel_file = "Arquivos/lotofacil_resultados.xlsx"
    db_file = "lotofacil.db"
    
    print(f"Arquivo de origem: {os.path.abspath(excel_file)}")
    print(f"Banco de dados: {os.path.abspath(db_file)}\n")
    
    try:
        # 1. Ler o arquivo Excel
        print("1. Lendo o arquivo Excel...")
        df = pd.read_excel(excel_file)
        print(f"   - Sucesso! {len(df)} linhas lidas.")
        
        # Mostrar as primeiras linhas para verificação
        print("\nPrimeiras 2 linhas do arquivo:")
        print(df.head(2).to_string())
        
        # 2. Verificar e padronizar nomes de colunas
        print("\n2. Verificando colunas...")
        
        # Mapear nomes de colunas para o padrão
        column_mapping = {
            'Concurso': 'concurso',
            'Data': 'data_sorteio'
        }
        
        # Mapear colunas de bola (formato 'bola X' ou 'dX')
        for i in range(1, 16):
            bola_col = f'bola {i}'
            d_col = f'd{i}'
            
            if bola_col in df.columns:
                column_mapping[bola_col] = d_col
            elif d_col in df.columns:
                column_mapping[d_col] = d_col
        
        # Verificar se todas as colunas necessárias estão presentes
        required_columns = ['concurso', 'data_sorteio'] + [f'd{i}' for i in range(1, 16)]
        missing_columns = [col for col in required_columns if col not in column_mapping.values()]
        
        if missing_columns:
            print(f"   - Erro: As seguintes colunas não foram encontradas: {', '.join(missing_columns)}")
            print("   - Colunas disponíveis:", list(df.columns))
            return
        
        print(f"   - Todas as colunas necessárias foram encontradas.")
        
        # 3. Renomear colunas e selecionar apenas as necessárias
        print("\n3. Processando dados...")
        df = df[column_mapping.keys()].rename(columns=column_mapping)
        
        # 4. Converter tipos de dados
        print("   - Convertendo tipos de dados...")
        
        # Converter concurso para inteiro
        df['concurso'] = pd.to_numeric(df['concurso'], errors='coerce')
        
        # Converter data para datetime e depois para string no formato YYYY-MM-DD
        df['data_sorteio'] = pd.to_datetime(df['data_sorteio'], dayfirst=True, errors='coerce')
        
        # Verificar datas inválidas
        invalid_dates = df['data_sorteio'].isna()
        if invalid_dates.any():
            print(f"   - Aviso: {invalid_dates.sum()} datas inválidas encontradas.")
            df = df[~invalid_dates]
        
        # Converter datas para string no formato YYYY-MM-DD
        df['data_sorteio'] = df['data_sorteio'].dt.strftime('%Y-%m-%d')
        
        # Converter números para inteiros
        for i in range(1, 16):
            col = f'd{i}'
            df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')
        
        # Remover linhas com valores faltantes
        initial_count = len(df)
        df = df.dropna()
        if initial_count > len(df):
            print(f"   - {initial_count - len(df)} linhas removidas devido a dados inválidos.")
        
        if df.empty:
            print("   - Erro: Nenhum dado válido para importar.")
            return
        
        # 5. Conectar ao banco de dados
        print("\n4. Conectando ao banco de dados...")
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        # 6. Criar tabela se não existir
        print("   - Criando tabela 'concursos'...")
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS concursos (
            concurso INTEGER PRIMARY KEY,
            data_sorteio TEXT,
            d1 INTEGER, d2 INTEGER, d3 INTEGER, d4 INTEGER, d5 INTEGER,
            d6 INTEGER, d7 INTEGER, d8 INTEGER, d9 INTEGER, d10 INTEGER,
            d11 INTEGER, d12 INTEGER, d13 INTEGER, d14 INTEGER, d15 INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # 7. Verificar concursos existentes
        cursor.execute("SELECT concurso FROM concursos")
        existing_concursos = {row[0] for row in cursor.fetchall()}
        print(f"   - {len(existing_concursos)} concursos já existem no banco de dados.")
        
        # 8. Filtrar apenas concursos novos
        new_concursos = df[~df['concurso'].isin(existing_concursos)]
        
        if len(new_concursos) == 0:
            print("\n   - Nenhum concurso novo para importar.")
            return
        
        print(f"\n5. Importando {len(new_concursos)} novos concursos...")
        
        # 9. Inserir novos concursos em lotes
        cols = ['concurso', 'data_sorteio'] + [f'd{i}' for i in range(1, 16)]
        data = [tuple(row) for row in new_concursos[cols].values]
        
        # Inserir em lotes para melhor desempenho
        batch_size = 100
        total_inserted = 0
        
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            placeholders = ', '.join(['?'] * len(cols))
            query = f"INSERT INTO concursos ({', '.join(cols)}) VALUES ({placeholders})"
            
            cursor.executemany(query, batch)
            total_inserted += len(batch)
            print(f"   - Lote de {len(batch)} concursos importado.")
        
        conn.commit()
        print(f"\n   - Importação concluída! {total_inserted} concursos importados com sucesso.")
        
        # 10. Mostrar estatísticas
        cursor.execute("""
        SELECT 
            COUNT(*) as total,
            MIN(concurso) as primeiro_concurso,
            MAX(concurso) as ultimo_concurso,
            MIN(data_sorteio) as primeira_data,
            MAX(data_sorteio) as ultima_data
        FROM concursos
        """)
        
        stats = cursor.fetchone()
        
        print("\n=== Estatísticas do Banco de Dados ===")
        print(f"Total de concursos: {stats[0]}")
        print(f"Primeiro concurso: {stats[1]} ({stats[3]})")
        print(f"Último concurso: {stats[2]} ({stats[4]})")
        
    except Exception as e:
        print(f"\nErro durante a importação: {str(e)}")
        if 'conn' in locals():
            conn.rollback()
    
    finally:
        if 'conn' in locals():
            conn.close()
            print("\nConexão com o banco de dados fechada.")

if __name__ == "__main__":
    main()
