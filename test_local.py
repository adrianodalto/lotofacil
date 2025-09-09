import sqlite3
import pandas as pd
from tabulate import tabulate

def test_local_db():
    print("=== Teste Local do Banco de Dados Lotofácil ===\n")
    
    # Caminho para o banco de dados
    db_file = "lotofacil.db"
    
    try:
        # Conectar ao banco de dados
        print(f"Conectando ao banco de dados: {db_file}")
        conn = sqlite3.connect(db_file)
        
        # 1. Verificar tabelas existentes
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print("\nTabelas no banco de dados:")
        for table in tables:
            print(f"- {table[0]}")
        
        # 2. Contar o número de concursos
        cursor.execute("SELECT COUNT(*) as total FROM concursos")
        total = cursor.fetchone()[0]
        print(f"\nTotal de concursos na tabela: {total:,}")
        
        # 3. Mostrar os 5 primeiros concursos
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
        print(tabulate(df, headers='keys', tablefmt='grid', showindex=False))
        
        # 4. Mostrar os 5 últimos concursos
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
        print(tabulate(df, headers='keys', tablefmt='grid', showindex=False))
        
        # 5. Calcular estatísticas básicas
        print("\n=== Estatísticas dos Números Sorteados ===")
        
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
        print("\nNúmeros mais sorteados (do mais para o menos frequente):")
        freq_df = pd.DataFrame(freq.most_common(), columns=['Número', 'Frequência'])
        print(tabulate(freq_df, headers='keys', tablefmt='grid', showindex=False))
        
        # 6. Verificar concursos duplicados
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
        
        # 7. Calcular estatísticas adicionais
        print("\n=== Estatísticas Adicionais ===")
        
        # Números que mais aparecem juntos (pares)
        print("\nPares de números que mais aparecem juntos:")
        cursor.execute("""
            WITH numbers AS (
                SELECT concurso, value FROM concursos
                CROSS JOIN (VALUES 
                    (d1), (d2), (d3), (d4), (d5), (d6), (d7), (d8), 
                    (d9), (d10), (d11), (d12), (d13), (d14), (d15)
                ) AS t(value)
            )
            SELECT 
                n1.value as num1, 
                n2.value as num2,
                COUNT(*) as frequency
            FROM numbers n1
            JOIN numbers n2 ON n1.concurso = n2.concurso AND n1.value < n2.value
            GROUP BY n1.value, n2.value
            ORDER BY frequency DESC
            LIMIT 10
        """)
        pairs = cursor.fetchall()
        print(tabulate(pairs, headers=['Número 1', 'Número 2', 'Frequência'], tablefmt='grid'))
        
        # Números que mais atrasam
        print("\nNúmeros que mais atrasam (maior sequência sem sair):")
        cursor.execute("""
            WITH RECURSIVE
                nums(n) AS (
                    SELECT 1 UNION ALL SELECT n+1 FROM nums WHERE n < 25
                ),
                last_occurrence AS (
                    SELECT 
                        n as number,
                        MAX(c.concurso) as last_concurso
                    FROM nums
                    CROSS JOIN concursos c
                    WHERE n IN (c.d1, c.d2, c.d3, c.d4, c.d5, c.d6, c.d7, c.d8, 
                              c.d9, c.d10, c.d11, c.d12, c.d13, c.d14, c.d15)
                    GROUP BY n
                ),
                max_concurso AS (SELECT MAX(concurso) as max_c FROM concursos)
            SELECT 
                lo.number as numero,
                (SELECT max_c FROM max_concurso) - lo.last_concurso as atraso
            FROM last_occurrence lo
            ORDER BY atraso DESC
            LIMIT 10
        """)
        delays = cursor.fetchall()
        print(tabulate(delays, headers=['Número', 'Concursos sem sair'], tablefmt='grid'))
        
    except Exception as e:
        print(f"\nErro durante o teste: {str(e)}")
    finally:
        if 'conn' in locals():
            conn.close()
            print("\nConexão com o banco de dados fechada.")

if __name__ == "__main__":
    test_local_db()
