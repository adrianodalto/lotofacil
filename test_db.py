import sqlite3
import pandas as pd

def test_database():
    print("=== Teste do Banco de Dados Lotofácil ===\n")
    
    db_file = "lotofacil.db"
    
    try:
        # Conectar ao banco de dados
        print(f"Conectando ao banco de dados: {db_file}")
        conn = sqlite3.connect(db_file)
        
        # Verificar tabelas existentes
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print("\nTabelas no banco de dados:")
        for table in tables:
            print(f"- {table[0]}")
        
        # Verificar estatísticas da tabela de concursos
        cursor.execute("SELECT COUNT(*) as total FROM concursos")
        total = cursor.fetchone()[0]
        print(f"\nTotal de concursos na tabela: {total}")
        
        # Mostrar os 5 primeiros concursos
        print("\nPrimeiros 5 concursos:")
        df = pd.read_sql("""
            SELECT 
                concurso, 
                data_sorteio,
                d1, d2, d3, d4, d5,
                d6, d7, d8, d9, d10,
                d11, d12, d13, d14, d15
            FROM concursos 
            ORDER BY concurso ASC 
            LIMIT 5
        """, conn)
        print(df.to_string(index=False))
        
        # Mostrar os 5 últimos concursos
        print("\nÚltimos 5 concursos:")
        df = pd.read_sql("""
            SELECT 
                concurso, 
                data_sorteio,
                d1, d2, d3, d4, d5,
                d6, d7, d8, d9, d10,
                d11, d12, d13, d14, d15
            FROM concursos 
            ORDER BY concurso DESC 
            LIMIT 5
        """, conn)
        print(df.to_string(index=False))
        
        # Estatísticas básicas
        print("\nEstatísticas dos números sorteados:")
        # Criar uma lista com todos os números sorteados
        all_numbers = []
        for i in range(1, 16):
            col = f'd{i}'
            cursor.execute(f"SELECT {col} FROM concursos")
            numbers = [row[0] for row in cursor.fetchall()]
            all_numbers.extend(numbers)
        
        # Calcular frequência de cada número
        from collections import Counter
        freq = Counter(all_numbers)
        
        # Ordenar por frequência (mais comum primeiro)
        print("\nNúmeros mais sorteados:")
        for num, count in freq.most_common():
            print(f"Número {num:2d}: {count:4d} vezes")
        
        # Verificar se há concursos duplicados
        cursor.execute("""
            SELECT concurso, COUNT(*) as count 
            FROM concursos 
            GROUP BY concurso 
            HAVING count > 1
        """)
        duplicates = cursor.fetchall()
        
        if duplicates:
            print("\nAviso: Foram encontrados concursos duplicados:")
            for dup in duplicates:
                print(f"Concurso {dup[0]}: {dup[1]} ocorrências")
        else:
            print("\nVerificação de duplicados: Nenhum concurso duplicado encontrado.")
        
    except Exception as e:
        print(f"\nErro durante o teste: {str(e)}")
    finally:
        if 'conn' in locals():
            conn.close()
            print("\nConexão com o banco de dados fechada.")

if __name__ == "__main__":
    test_database()
