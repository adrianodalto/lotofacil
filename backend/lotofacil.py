
import pandas as pd
import sqlite3
import random
import io
from collections import Counter
from typing import List, Dict, Tuple, Optional

# Constants
LOTOFACIL_NUMBERS = list(range(1, 26))

import os

class LotofacilAnalyzer:
    def __init__(self, db_path: str = 'data/concursos.db'):
        self.db_path = os.path.join(os.path.dirname(__file__), db_path)
        # No _init_database call here, as database.py handles table creation

    def _get_connection(self):
        """Helper to get a database connection."""
        return sqlite3.connect(self.db_path)


    def carregar_concursos(self, concurso_id: Optional[int] = None, limit: Optional[int] = None) -> pd.DataFrame:
        """Load contests from the database, optionally by ID or with a limit."""
        with self._get_connection() as conn:
            query = """
                SELECT
                    c.id,
                    c.data_sorteio,
                    GROUP_CONCAT(cn.numero ORDER BY cn.ordem) AS numeros_sorteados
                FROM
                    concursos c
                JOIN
                    concurso_numero cn ON c.id = cn.concurso_id
            """
            params = []
            
            if concurso_id:
                query += " WHERE c.id = ?"
                params.append(concurso_id)
            
            query += " GROUP BY c.id, c.data_sorteio ORDER BY c.id DESC" # Group and order by ID descending for latest contests first

            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            df = pd.read_sql_query(query, conn, params=params)
            
            # Convert 'numeros_sorteados' string to a list of integers
            if not df.empty:
                df['numeros'] = df['numeros_sorteados'].apply(lambda x: [int(n) for n in x.split(',')])
                df = df.drop(columns=['numeros_sorteados']) # Drop the string column
                df = df.rename(columns={'data_sorteio': 'data'}) # Rename for consistency with old code
            
            return df

    def salvar_concurso(self, concurso_id: int, data: str, numeros: List[int]) -> bool:
        """Save a contest and its numbers to the database."""
        if len(numeros) != 15:
            print("Error: A contest must have exactly 15 numbers.")
            return False
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # Insert into concursos table
                cursor.execute(
                    """
                    INSERT OR REPLACE INTO concursos (id, data_sorteio)
                    VALUES (?, ?)
                    """,
                    (concurso_id, data)
                )
                
                # Insert into concurso_numero junction table
                # First, delete existing numbers for this contest to handle REPLACE logic
                cursor.execute(
                    "DELETE FROM concurso_numero WHERE concurso_id = ?",
                    (concurso_id,)
                )
                
                # Then insert new numbers
                for i, numero in enumerate(sorted(numeros)): # Ensure numbers are sorted for consistent 'ordem'
                    cursor.execute(
                        """
                        INSERT INTO concurso_numero (concurso_id, numero, ordem)
                        VALUES (?, ?, ?)
                        """,
                        (concurso_id, numero, i + 1) # ordem starts from 1
                    )
                conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao salvar concurso: {e}")
            return False

    def get_all_numbers_from_concursos(self, df: pd.DataFrame) -> List[int]:
        """Extract all numbers from a DataFrame of contests."""
        if df.empty:
            return []
        return [num for sublist in df['numeros'] for num in sublist]

    def get_frequencia_numeros(self, df: pd.DataFrame) -> Dict[int, int]:
        """Returns the frequency of each number (1 to 25) in all contests."""
        todos_numeros = self.get_all_numbers_from_concursos(df)
        return {num: todos_numeros.count(num) for num in LOTOFACIL_NUMBERS}

    def get_numeros_mais_sorteados(self, df: pd.DataFrame, top: int = 10) -> List[Dict]:
        """Returns the most drawn numbers in descending order of frequency."""
        frequencia = self.get_frequencia_numeros(df)
        sorted_frequencia = sorted(frequencia.items(), key=lambda item: item[1], reverse=True)
        return [{"numero": num, "frequencia": freq} for num, freq in sorted_frequencia[:top]]

    def get_numeros_menos_sorteados(self, df: pd.DataFrame, top: int = 10) -> List[Dict]:
        """Returns the least drawn numbers in ascending order of frequency."""
        frequencia = self.get_frequencia_numeros(df)
        sorted_frequencia = sorted(frequencia.items(), key=lambda item: item[1])
        return [{"numero": num, "frequencia": freq} for num, freq in sorted_frequencia[:top]]

    def get_pares_impares(self, df: pd.DataFrame) -> List[Dict]:
        """Returns the count of even and odd numbers in each contest."""
        if df.empty:
            return []
        
        results = []
        for _, row in df.iterrows():
            numeros = row['numeros']
            pares = sum(1 for num in numeros if num % 2 == 0)
            impares = len(numeros) - pares
            results.append({
                "concurso_id": row['id'],
                "data": row['data'],
                "pares": pares,
                "impares": impares
            })
        return results

    def get_soma_numeros(self, df: pd.DataFrame) -> List[Dict]:
        """Returns the sum of the drawn numbers in each contest."""
        if df.empty:
            return []
        
        results = []
        for _, row in df.iterrows():
            numeros = row['numeros']
            soma = sum(numeros)
            results.append({
                "concurso_id": row['id'],
                "data": row['data'],
                "soma": soma
            })
        return results

    def get_padroes_repeticao(self, df: pd.DataFrame, concursos_anteriores: int = 1) -> List[Dict]:
        """
        Identifies and returns repetition patterns of numbers between contests.
        Compares numbers drawn in a contest with numbers drawn in previous contests.
        """
        if df.empty or len(df) <= concursos_anteriores:
            return []

        df_sorted = df.sort_values(by='id', ascending=True).reset_index(drop=True)
        
        patterns = []
        for i in range(concursos_anteriores, len(df_sorted)):
            current_concurso = df_sorted.loc[i]
            previous_concursos_numbers = set()
            for j in range(1, concursos_anteriores + 1):
                if i - j >= 0:
                    previous_concursos_numbers.update(df_sorted.loc[i - j]['numeros'])
            
            current_numbers = set(current_concurso['numeros'])
            repeated_numbers = list(sorted(current_numbers.intersection(previous_concursos_numbers)))
            
            patterns.append({
                "concurso_id": current_concurso['id'],
                "data": current_concurso['data'],
                "numeros_repetidos": repeated_numbers,
                "quantidade_repetidos": len(repeated_numbers),
                "comparado_com_anteriores": concursos_anteriores
            })
        return patterns

    def _apply_constraints(self, game: List[int], include_numbers: List[int], exclude_numbers: List[int], even_count: Optional[int], odd_count: Optional[int]) -> List[int]:
        """Applies custom constraints to a generated game."""
        
        # 1. Exclude numbers
        game = [num for num in game if num not in exclude_numbers]
        
        # 2. Include numbers
        for num in include_numbers:
            if num not in game:
                if len(game) < 15:
                    game.append(num)
                else:
                    # Replace a random number if game is full and include_number is not present
                    game.pop(random.randrange(len(game)))
                    game.append(num)
        
        # 3. Adjust even/odd count
        if even_count is not None and odd_count is not None:
            current_evens = [num for num in game if num % 2 == 0]
            current_odds = [num for num in game if num % 2 != 0]

            # Adjust evens
            while len(current_evens) < even_count and len(game) < 15:
                available_evens = [n for n in LOTOFACIL_NUMBERS if n % 2 == 0 and n not in game and n not in exclude_numbers]
                if not available_evens: break
                new_even = random.choice(available_evens)
                game.append(new_even)
                current_evens.append(new_even)
            while len(current_evens) > even_count:
                removable_evens = [num for num in current_evens if num not in include_numbers]
                if not removable_evens: break
                game.remove(random.choice(removable_evens))
                current_evens = [num for num in game if num % 2 == 0] # Recalculate after removal

            # Adjust odds
            while len(current_odds) < odd_count and len(game) < 15:
                available_odds = [n for n in LOTOFACIL_NUMBERS if n % 2 != 0 and n not in game and n not in exclude_numbers]
                if not available_odds: break
                new_odd = random.choice(available_odds)
                game.append(new_odd)
                current_odds.append(new_odd)
            while len(current_odds) > odd_count:
                removable_odds = [num for num in current_odds if num not in include_numbers]
                if not removable_odds: break
                game.remove(random.choice(removable_odds))
                current_odds = [num for num in game if num % 2 != 0] # Recalculate after removal

        # Fill remaining spots if any, respecting exclusions and inclusions
        while len(game) < 15:
            available_numbers = [n for n in LOTOFACIL_NUMBERS if n not in game and n not in exclude_numbers]
            if not available_numbers:
                break # No more numbers to add
            game.append(random.choice(available_numbers))

        # Ensure correct size and no duplicates after all operations
        game = sorted(list(set(game)))
        
        # Final trim or fill if constraints led to over/under-filling
        if len(game) > 15:
            # Prioritize keeping included numbers
            included_in_game = [num for num in game if num in include_numbers]
            non_included_in_game = [num for num in game if num not in include_numbers]
            
            # Remove non-included numbers first
            while len(game) > 15 and non_included_in_game:
                game.remove(random.choice(non_included_in_game))
                non_included_in_game = [num for num in game if num not in include_numbers] # Recalculate
            
            # If still too many, remove included numbers (less ideal, but necessary)
            while len(game) > 15 and included_in_game:
                game.remove(random.choice(included_in_game))
                included_in_game = [num for num in game if num in include_numbers] # Recalculate

        elif len(game) < 15:
            available_numbers = [n for n in LOTOFACIL_NUMBERS if n not in game and n not in exclude_numbers]
            game.extend(random.sample(available_numbers, 15 - len(game)))

        return sorted(game)

    def gerar_jogo(self, estrategia: str = 'aleatorio', quantidade: int = 1,
                   include_numbers: Optional[List[int]] = None,
                   exclude_numbers: Optional[List[int]] = None,
                   even_count: Optional[int] = None,
                   odd_count: Optional[int] = None) -> List[List[int]]:
        """Generate games based on different strategies with optional custom constraints."""
        df = self.carregar_concursos()
        if df.empty:
            return []
            
        frequencia_numeros = self.get_frequencia_numeros(df)
        mais_sorteados = self.get_numeros_mais_sorteados(df, top=25) # Get all to use as weights
        menos_sorteados = self.get_numeros_menos_sorteados(df, top=25) # Get all to use as weights

        jogos = []

        include_numbers = include_numbers if include_numbers is not None else []
        exclude_numbers = exclude_numbers if exclude_numbers is not None else []
        
        for _ in range(quantidade):
            base_game: List[int] = []
            
            if estrategia == 'aleatorio':
                base_game = random.sample(LOTOFACIL_NUMBERS, 15)
            elif estrategia == 'mais_sortidos':
                # Use frequencies as weights
                pesos = [frequencia_numeros.get(num, 0) for num in LOTOFACIL_NUMBERS]
                base_game = random.choices(
                    LOTOFACIL_NUMBERS,
                    weights=pesos,
                    k=15
                )
            elif estrategia == 'menos_sortidos':
                # Use inverse frequencies as weights
                pesos = [1/(frequencia_numeros.get(num, 1)) for num in LOTOFACIL_NUMBERS]
                base_game = random.choices(
                    LOTOFACIL_NUMBERS,
                    weights=pesos,
                    k=15
                )
            else:  # balanced strategy
                base_game = self._gerar_jogo_balanceado(frequencia_numeros)
            
            # Apply custom constraints
            final_game = self._apply_constraints(
                base_game,
                include_numbers,
                exclude_numbers,
                even_count,
                odd_count
            )
            
            jogos.append(final_game)
        
        return jogos

    def _gerar_jogo_balanceado(self, frequencia_numeros: Dict) -> List[int]:
        """Generate a balanced game based on statistics."""
        
        # Get most and least frequent numbers based on the provided frequency
        sorted_by_freq = sorted(frequencia_numeros.items(), key=lambda item: item[1], reverse=True)
        mais_sorteados_nums = [num for num, _ in sorted_by_freq[:8]] # Top 8 most frequent
        menos_sorteados_nums = [num for num, _ in sorted_by_freq[-8:]] # Bottom 8 least frequent

        jogo = []
        # Start with a mix of most and least frequent numbers
        jogo.extend(random.sample(mais_sorteados_nums, min(5, len(mais_sorteados_nums))))
        remaining_menos = [n for n in menos_sorteados_nums if n not in jogo]
        jogo.extend(random.sample(remaining_menos, min(4, len(remaining_menos))))
        
        # Fill the rest with random numbers from the remaining available numbers
        remaining_all = [n for n in LOTOFACIL_NUMBERS if n not in jogo]
        if len(jogo) < 15:
            jogo.extend(random.sample(remaining_all, 15 - len(jogo)))
        
        return sorted(jogo)


    def importar_sql_file(self, sql_script_content: str) -> bool:
        """
        Executes SQL commands from a given string content to populate the database.
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.executescript(sql_script_content)
                conn.commit()
            print("SQL script imported successfully.")
            return True
        except sqlite3.Error as e:
            print(f"Error importing SQL script into database: {e}")
            return False
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return False

    def exportar_para_excel(self, output_path: str) -> bool:
        """Export contest data to an Excel file."""
        try:
            df = self.carregar_concursos()
            if not df.empty:
                df.to_excel(output_path, index=False)
                return True
            return False
        except Exception as e:
            print(f"Erro ao exportar para Excel: {e}")
            return False


    def calcular_combinacoes_frequentes(self, df: pd.DataFrame, n_combinations: int = 2) -> Dict[Tuple[int, ...], int]:
        """
        Calculates the frequency of number combinations (pairs, triplets, etc.).
        n_combinations: 2 for pairs, 3 for triplets.
        """
        if df.empty or n_combinations < 2:
            return {}

        all_combinations = []
        from itertools import combinations # Import here to avoid circular dependency if at top
        for _, row in df.iterrows():
            numbers = sorted(row['numeros'])
            # Generate combinations for the current contest
            for combo in combinations(numbers, n_combinations):
                all_combinations.append(tuple(sorted(combo)))
        
        return Counter(all_combinations)
