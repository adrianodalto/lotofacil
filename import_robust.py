import os
import sys
import sqlite3
import pandas as pd
from datetime import datetime

def main():
    print("=== Importador Robusto de Dados Lotofácil ===\n")
    
    # Configurações
    excel_file = "Arquivos/lotofacil_resultados.xlsx"
    db_file = "lotofacil_robust.db"
    
    print(f"Arquivo de origem: {os.path.abspath(excel_file)}")
    print(f"Banco de dados: {os.path.abspath(db_file)}\n")
    
    # Passo 1: Verificar se o arquivo Excel existe
    if not os.path.exists(excel_file):
        print(f"Erro: O arquivo '{excel_file}' não foi encontrado.")
        print("Diretório atual:", os.getcwd())
        print("Conteúdo do diretório 'Arquivos/':")
        try:
            print("\n".join(os.listdir("Arquivos")))
        except Exception as e:
            print(f"Erro ao listar diretório: {e}")
        return
    
    # Passo 2: Tentar ler o arquivo Excel
    print("1. Lendo o arquivo Excel...")
    try:
        df = pd.read_excel(excel_file)
        print(f"   - Sucesso! {len(df)} linhas lidas.")
        print(f"   - Colunas: {', '.join(df.columns)}\n")
    except Exception as e:
        print(f"   - Erro ao ler o arquivo Excel: {str(e)}")
        return
    
    # Passo 3: Verificar e padronizar nomes de colunas
    print("2. Verificando colunas...")
    
    # Mapear nomes de colunas para o padrão
    column_mapping = {
        'Concurso': 'concurso',
        'Data': 'data_sorteio'
    }
    
    # Mapear colunas de bola
    for i in range(1, 16):
        # Tenta encontrar a coluna como 'bola X' ou 'dX'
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
        return
    
    print(f"   - Todas as colunas necessárias foram encontradas.")
    
    # Renomear colunas
    df = df[column_mapping.keys()].rename(columns=column_mapping)
    
    # Passo 4: Processar os dados
    print("\n3. Processando dados...")
    
    # Converter data
    df['data_sorteio'] = pd.to_datetime(df['data_sorteio'], dayfirst=True, errors='coerce')
    
    # Verificar datas inválidas
    invalid_dates = df['data_sorteio'].isna()
    if invalid_dates.any():
        print(f"   - Aviso: {invalid_dates.sum()} datas inválidas encontradas.")
        print("     Exemplo de linhas com datas inválidas:")
        print(df[invalid_dates].head())
    
    # Verificar valores numéricos
    for i in range(1, 16):
        col = f'd{i}'
        df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Verificar valores fora do intervalo
        invalid_values = ~df[col].between(1, 25, inclusive='both') & df[col].notna()
        if invalid_values.any():
            print(f"   - Aviso: {invalid_values.sum()} valores inválidos na coluna {col}.")
    
    # Remover linhas com valores faltantes
    initial_count = len(df)
    df = df.dropna()
    print(f"   - {initial_count - len(df)} linhas removidas devido a dados inválidos.")
    
    if df.empty:
        print("   - Erro: Nenhum dado válido para importar.")
        return
    
    # Passo 5: Conectar ao banco de dados
    print("\n4. Conectando ao banco de dados...")
    try:
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        print("   - Conexão estabelecida com sucesso.")
    except Exception as e:
        print(f"   - Erro ao conectar ao banco de dados: {str(e)}")
        return
    
    # Passo 6: Criar tabela se não existir
    print("\n5. Criando tabela no banco de dados...")
    try:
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
        conn.commit()
        print("   - Tabela 'concursos' criada/verificada com sucesso.")
    except Exception as e:
        print(f"   - Erro ao criar tabela: {str(e)}")
        conn.close()
        return
    
    # Passo 7: Verificar concursos existentes
    print("\n6. Verificando concursos existentes...")
    try:
        cursor.execute("SELECT concurso FROM concursos")
        existing_concursos = {row[0] for row in cursor.fetchall()}
        print(f"   - {len(existing_concursos)} concursos já existem no banco de dados.")
    except Exception as e:
        print(f"   - Erro ao verificar concursos existentes: {str(e)}")
        conn.close()
        return
    
    # Passo 8: Filtrar apenas concursos novos
    new_concursos = df[~df['concurso'].isin(existing_concursos)]
    
    if len(new_concursos) == 0:
        print("\n   - Nenhum concurso novo para importar.")
        conn.close()
        return
    
    print(f"\n7. Importando {len(new_concursos)} novos concursos...")
    
    # Passo 9: Inserir novos concursos
    try:
        # Ordenar por concurso
        new_concursos = new_concursos.sort_values('concurso')
        
        # Preparar dados para inserção
        cols = ['concurso', 'data_sorteio'] + [f'd{i}' for i in range(1, 16)]
        data = [tuple(row) for row in new_concursos[cols].values]
        
        # Inserir em lotes
        batch_size = 100
        total_inserted = 0
        
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            placeholders = ', '.join(['?'] * len(cols))
            query = f"INSERT INTO concursos ({', '.join(cols)}) VALUES ({placeholders})"
            
            cursor.executemany(query, batch)
            total_inserted += cursor.rowcount
            print(f"   - Lote de {len(batch)} concursos processado.")
        
        conn.commit()
        print(f"\n   - Importação concluída com sucesso! {total_inserted} concursos importados.")
        
    except Exception as e:
        conn.rollback()
        print(f"   - Erro durante a importação: {str(e)}")
        conn.close()
        return
    
    # Passo 10: Mostrar estatísticas finais
    try:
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
        print(f"   - Erro ao obter estatísticas: {str(e)}")
    
    # Fechar conexão
    conn.close()
    print("\nImportação concluída!")

if __name__ == "__main__":
    main()
