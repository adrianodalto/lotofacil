import sqlite3
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import logging
import pandas as pd
import numpy as np
from pathlib import Path
import csv
import io

logger = logging.getLogger(__name__)

class LotofacilAnalyzer:
    """Main class for Lotofácil analysis operations."""
    
    def __init__(self, db_path: str):
        """Initialize the analyzer with a database connection.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        
    def __enter__(self):
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        
    def close(self):
        """Close the database connection."""
        if hasattr(self, 'conn') and self.conn:
            self.conn.close()
    
    def import_concursos_from_csv(self, csv_path: str) -> int:
        """Import concursos from a CSV file.
        
        Args:
            csv_path: Path to the CSV file containing concursos data
            
        Returns:
            Number of concursos imported
        """
        try:
            # Read the CSV file into a pandas DataFrame
            df = pd.read_csv(csv_path, sep=';', encoding='latin1')
            
            # Rename columns to match our schema
            df = df.rename(columns={
                'Concurso': 'id',
                'Data Sorteio': 'data_sorteio',
                'Bola1': 'bola1',
                'Bola2': 'bola2',
                # ... and so on for all 15 balls
            })
            
            # Convert date string to datetime
            df['data_sorteio'] = pd.to_datetime(df['data_sorteio'], format='%d/%m/%Y')
            
            # Insert into database
            with self.conn:
                cursor = self.conn.cursor()
                count = 0
                
                for _, row in df.iterrows():
                    # Insert or update concurso
                    cursor.execute('''
                        INSERT OR REPLACE INTO concursos 
                        (id, data_sorteio, acumulado, valor_acumulado)
                        VALUES (?, ?, ?, ?)
                    ''', (
                        int(row['id']),
                        row['data_sorteio'].strftime('%Y-%m-%d'),
                        bool(row.get('acumulado', False)),
                        float(row.get('valor_acumulado', 0.0))
                    ))
                    
                    # Get the numbers from the row
                    numbers = [int(row[f'bola{i}']) for i in range(1, 16)]
                    
                    # Delete existing numbers for this concurso
                    cursor.execute('DELETE FROM concurso_numero WHERE concurso_id = ?', 
                                 (int(row['id']),))
                    
                    # Insert the numbers
                    for order, num in enumerate(numbers, 1):
                        cursor.execute('''
                            INSERT INTO concurso_numero (concurso_id, numero, ordem)
                            VALUES (?, ?, ?)
                        ''', (int(row['id']), num, order))
                    
                    # Calculate and save statistics
                    self._calculate_and_save_statistics(int(row['id']))
                    count += 1
                
                return count
                
        except Exception as e:
            logger.error(f"Error importing concursos: {e}")
            raise
    
    def _calculate_and_save_statistics(self, concurso_id: int):
        """Calculate and save statistics for a concurso.
        
        Args:
            concurso_id: ID of the concurso
        """
        try:
            # Get the numbers for this concurso
            cursor = self.conn.cursor()
            cursor.execute('''
                SELECT numero FROM concurso_numero 
                WHERE concurso_id = ? 
                ORDER BY ordem
            ''', (concurso_id,))
            numbers = [row[0] for row in cursor.fetchall()]
            
            if not numbers:
                logger.warning(f"No numbers found for concurso {concurso_id}")
                return
            
            # Calculate statistics
            qtd_pares = sum(1 for num in numbers if num % 2 == 0)
            qtd_impares = len(numbers) - qtd_pares
            soma_numeros = sum(numbers)
            
            # Calculate repeated numbers from previous concurso
            cursor.execute('''
                SELECT cn.numero 
                FROM concurso_numero cn
                JOIN concursos c ON cn.concurso_id = c.id
                WHERE c.id < ?
                ORDER BY c.id DESC
                LIMIT 15
            ''', (concurso_id,))
            
            prev_numbers = set(row[0] for row in cursor.fetchall())
            numeros_repetidos = list(set(numbers) & prev_numbers)
            
            # Calculate average delay for each number
            atraso_medio = self._calculate_average_delay(concurso_id, numbers)
            
            # Save statistics
            cursor.execute('''
                INSERT OR REPLACE INTO estatisticas 
                (concurso_id, qtd_pares, qtd_impares, soma_numeros, 
                 numeros_repetidos_anterior, atraso_medio)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                concurso_id,
                qtd_pares,
                qtd_impares,
                soma_numeros,
                ','.join(map(str, sorted(numeros_repetidos))),
                atraso_medio
            ))
            
        except Exception as e:
            logger.error(f"Error calculating statistics for concurso {concurso_id}: {e}")
            raise
    
    def _calculate_average_delay(self, concurso_id: int, numbers: List[int]) -> float:
        """Calculate the average delay for the given numbers.
        
        Args:
            concurso_id: Current concurso ID
            numbers: List of numbers in the concurso
            
        Returns:
            Average delay for the numbers
        """
        cursor = self.conn.cursor()
        delays = []
        
        for num in numbers:
            # Find the last occurrence of this number before the current concurso
            cursor.execute('''
                SELECT MAX(c.id) as last_concurso
                FROM concurso_numero cn
                JOIN concursos c ON cn.concurso_id = c.id
                WHERE cn.numero = ? AND c.id < ?
            ''', (num, concurso_id))
            
            result = cursor.fetchone()
            if result and result[0] is not None:
                last_concurso = result[0]
                delay = concurso_id - last_concurso
                delays.append(delay)
        
        return float(np.mean(delays)) if delays else 0.0
    
    def get_concursos(self, limit: int = 10, offset: int = 0,
                      concurso_min: Optional[int] = None, concurso_max: Optional[int] = None,
                      date_min: Optional[str] = None, date_max: Optional[str] = None,
                      dezena: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get a list of concursos with pagination and filters.
        
        Args:
            limit: Maximum number of concursos to return
            offset: Number of concursos to skip
            concurso_min: Minimum concurso ID
            concurso_max: Maximum concurso ID
            date_min: Minimum date (YYYY-MM-DD)
            date_max: Maximum date (YYYY-MM-DD)
            dezena: A specific number to filter by
            
        Returns:
            List of concursos with their numbers
        """
        cursor = self.conn.cursor()
        
        query = """
            SELECT c.id, c.data_sorteio, c.acumulado, c.valor_acumulado,
                   group_concat(cn.numero) as numeros
            FROM concursos c
            JOIN concurso_numero cn ON c.id = cn.concurso_id
            WHERE 1=1
        """
        params = []
        
        if concurso_min is not None:
            query += " AND c.id >= ?"
            params.append(concurso_min)
        if concurso_max is not None:
            query += " AND c.id <= ?"
            params.append(concurso_max)
        if date_min is not None:
            query += " AND c.data_sorteio >= ?"
            params.append(date_min)
        if date_max is not None:
            query += " AND c.data_sorteio <= ?"
            params.append(date_max)
        if dezena is not None:
            query += " AND EXISTS (SELECT 1 FROM concurso_numero WHERE concurso_id = c.id AND numero = ?)"
            params.append(dezena)
            
        query += """
            GROUP BY c.id
            ORDER BY c.id DESC
            LIMIT ? OFFSET ?
        """
        params.extend([limit, offset])
        
        cursor.execute(query, tuple(params))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'data_sorteio': row['data_sorteio'],
                'acumulado': bool(row['acumulado']),
                'valor_acumulado': float(row['valor_acumulado'] or 0.0),
                'numeros': sorted(int(n) for n in row['numeros'].split(','))
            })
            
        return results
    
    def get_concurso(self, concurso_id: int) -> Optional[Dict[str, Any]]:
        """Get a single concurso by ID.
        
        Args:
            concurso_id: ID of the concurso to retrieve
            
        Returns:
            The concurso data or None if not found
        """
        cursor = self.conn.cursor()
        
        # Get the concurso
        cursor.execute('''
            SELECT c.id, c.data_sorteio, c.acumulado, c.valor_acumulado,
                   group_concat(cn.numero) as numeros
            FROM concursos c
            JOIN concurso_numero cn ON c.id = cn.concurso_id
            WHERE c.id = ?
            GROUP BY c.id
        ''', (concurso_id,))
        
        row = cursor.fetchone()
        if not row:
            return None
            
        return {
            'id': row['id'],
            'data_sorteio': row['data_sorteio'],
            'acumulado': bool(row['acumulado']),
            'valor_acumulado': float(row['valor_acumulado'] or 0.0),
            'numeros': sorted(int(n) for n in row['numeros'].split(','))
        }
    
    def get_number_frequencies(self) -> List[Dict[str, Any]]:
        """Get frequency statistics for all numbers.
        
        Returns:
            List of dictionaries with number and frequency
        """
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT numero, frequencia, 
                   ROUND((frequencia * 100.0) / total_concursos, 2) as percentual
            FROM vw_frequencia_numeros
            ORDER BY numero
        ''')
        
        return [
            {
                'numero': row['numero'],
                'frequencia': row['frequencia'],
                'percentual': row['percentual']
            }
            for row in cursor.fetchall()
        ]
    
    def get_most_drawn_numbers(self, limit: int = 15) -> List[Dict[str, Any]]:
        """Get the most frequently drawn numbers.
        
        Args:
            limit: Maximum number of numbers to return
            
        Returns:
            List of numbers with their frequencies, sorted by frequency
        """
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT numero, frequencia, 
                   ROUND((frequencia * 100.0) / total_concursos, 2) as percentual
            FROM vw_frequencia_numeros
            ORDER BY frequencia DESC, numero
            LIMIT ?
        ''', (limit,))
        
        return [
            {
                'numero': row['numero'],
                'frequencia': row['frequencia'],
                'percentual': row['percentual']
            }
            for row in cursor.fetchall()
        ]
    
    def get_least_drawn_numbers(self, limit: int = 15) -> List[Dict[str, Any]]:
        """Get the least frequently drawn numbers.
        
        Args:
            limit: Maximum number of numbers to return
            
        Returns:
            List of numbers with their frequencies, sorted by frequency
        """
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT numero, frequencia, 
                   ROUND((frequencia * 100.0) / total_concursos, 2) as percentual
            FROM vw_frequencia_numeros
            ORDER BY frequencia ASC, numero
            LIMIT ?
        ''', (limit,))
        
        return [
            {
                'numero': row['numero'],
                'frequencia': row['frequencia'],
                'percentual': row['percentual']
            }
            for row in cursor.fetchall()
        ]
    
    def get_even_odd_stats(self) -> Dict[str, Any]:
        """Get even/odd statistics.
        
        Returns:
            Dictionary with even/odd statistics
        """
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT 
                AVG(qtd_pares) as media_pares,
                AVG(qtd_impares) as media_impares,
                COUNT(*) as total_concursos
            FROM estatisticas
        ''')
        
        row = cursor.fetchone()
        
        return {
            'media_pares': round(row['media_pares'], 2),
            'media_impares': round(row['media_impares'], 2),
            'total_concursos': row['total_concursos']
        }
    
    def get_number_sums(self) -> Dict[str, Any]:
        """Get statistics about the sum of numbers in concursos.
        
        Returns:
            Dictionary with sum statistics
        """
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT 
                MIN(soma_numeros) as min_soma,
                MAX(soma_numeros) as max_soma,
                AVG(soma_numeros) as media_soma,
                COUNT(*) as total_concursos
            FROM estatisticas
        ''')
        
        row = cursor.fetchone()
        
        return {
            'min_soma': row['min_soma'],
            'max_soma': row['max_soma'],
            'media_soma': round(row['media_soma'], 2),
            'total_concursos': row['total_concursos']
        }
    
    def get_repetition_patterns(self, previous_games: int = 1) -> List[Dict[str, Any]]:
        """Get repetition patterns from previous games.
        
        Args:
            previous_games: Number of previous games to consider
            
        Returns:
            List of repetition patterns
        """
        cursor = self.conn.cursor()
        
        cursor.execute('''
            WITH ranked_concursos AS (
                SELECT id, ROW_NUMBER() OVER (ORDER BY id DESC) as rn
                FROM concursos
                ORDER BY id DESC
                LIMIT ?
            )
            SELECT 
                c.id as concurso_id,
                c.data_sorteio,
                e.numeros_repetidos_anterior,
                e.atraso_medio
            FROM concursos c
            JOIN estatisticas e ON c.id = e.concurso_id
            JOIN ranked_concursos rc ON c.id = rc.id
            ORDER BY c.id DESC
        ''', (previous_games + 1,))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'concurso_id': row['concurso_id'],
                'data_sorteio': row['data_sorteio'],
                'numeros_repetidos_anterior': 
                    [int(n) for n in row['numeros_repetidos_anterior'].split(',')] 
                    if row['numeros_repetidos_anterior'] else [],
                'atraso_medio': row['atraso_medio']
            })
            
        return results
    
    def get_current_delay_per_number(self) -> List[Dict[str, Any]]:
        """
        Calculates the current delay for each number (1-25) based on the latest contest.
        Returns a list of dictionaries with 'numero' and 'atraso' (delay).
        """
        cursor = self.conn.cursor()
        
        # Get the ID of the latest contest
        cursor.execute("SELECT MAX(id) FROM concursos")
        latest_concurso_id = cursor.fetchone()[0]
        
        if not latest_concurso_id:
            return []
            
        delays = []
        for number in range(1, 26):
            # Find the last occurrence of this number
            cursor.execute('''
                SELECT MAX(c.id) as last_concurso_id
                FROM concurso_numero cn
                JOIN concursos c ON cn.concurso_id = c.id
                WHERE cn.numero = ? AND c.id <= ?
            ''', (number, latest_concurso_id))
            
            result = cursor.fetchone()
            last_concurso_id_for_number = result[0]
            
            if last_concurso_id_for_number is None:
                # If the number has never appeared, its delay is effectively the total number of contests
                cursor.execute("SELECT COUNT(id) FROM concursos")
                total_concursos = cursor.fetchone()[0]
                delay = total_concursos
            else:
                delay = latest_concurso_id - last_concurso_id_for_number
            
            delays.append({
                'numero': number,
                'atraso': delay
            })
            
        return sorted(delays, key=lambda x: x['numero'])

    def get_all_sums(self) -> List[int]:
        """
        Retrieves the sum of numbers for all contests.
        Returns a list of integers, where each integer is the sum of numbers for a contest.
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT soma_numeros FROM estatisticas ORDER BY concurso_id ASC")
        return [row['soma_numeros'] for row in cursor.fetchall()]

    def get_row_column_distribution(self) -> Dict[str, Dict[str, int]]:
        """
        Calculates the distribution of numbers by rows and columns in a 5x5 grid.
        Returns a dictionary with counts for each row and column.
        """
        cursor = self.conn.cursor()
        
        # Get all numbers from all contests
        cursor.execute("SELECT numero FROM concurso_numero")
        all_numbers = [row['numero'] for row in cursor.fetchall()]
        
        row_counts = {f'linha_{i}': 0 for i in range(1, 6)}
        col_counts = {f'coluna_{i}': 0 for i in range(1, 6)}
        
        for num in all_numbers:
            # Determine row (1-5)
            row = ((num - 1) // 5) + 1
            row_counts[f'linha_{row}'] += 1
            
            # Determine column (1-5)
            col = ((num - 1) % 5) + 1
            col_counts[f'coluna_{col}'] += 1
            
        return {
            'linhas': row_counts,
            'colunas': col_counts
        }

    def generate_games(self, count: int = 1, **filters) -> List[List[int]]:
        """Generate games based on filters.
        
        Args:
            count: Number of games to generate
            filters: Dictionary of filters to apply
                - min_even: Minimum even numbers
                - max_even: Maximum even numbers
                - min_sum: Minimum sum of numbers
                - max_sum: Maximum sum of numbers
                - exclude: List of numbers to exclude
                - include: List of numbers to include
                
        Returns:
            List of generated games (each game is a list of 15 numbers)
        """
        # Get number frequencies
        frequencies = {}
        cursor = self.conn.cursor()
        cursor.execute('SELECT numero, frequencia FROM vw_frequencia_numeros')
        for row in cursor.fetchall():
            frequencies[row['numero']] = row['frequencia']
        
        # Apply filters
        available_numbers = list(range(1, 26))
        
        # Exclude numbers if specified
        if 'exclude' in filters and filters['exclude']:
            available_numbers = [n for n in available_numbers 
                               if n not in filters['exclude']]
        
        # Include numbers if specified (these will be forced into every game)
        forced_numbers = filters.get('include', [])
        
        games = []
        for _ in range(count):
            # Start with forced numbers
            game = list(forced_numbers)
            remaining = 15 - len(game)
            
            if remaining > 0:
                # Get available numbers (excluding those already in the game)
                pool = [n for n in available_numbers if n not in game]
                
                # Sort by frequency (descending) and take top N
                pool.sort(key=lambda x: frequencies.get(x, 0), reverse=True)
                selected = game + pool[:remaining]
                
                # Sort the numbers
                game = sorted(selected)
                
                # Apply even/odd filter if specified
                if 'min_even' in filters or 'max_even' in filters:
                    even_count = sum(1 for n in game if n % 2 == 0)
                    min_even = filters.get('min_even', 0)
                    max_even = filters.get('max_even', 15)
                    
                    if even_count < min_even or even_count > max_even:
                        # Try to adjust the game to meet the even/odd requirement
                        game = self._adjust_even_odd(
                            game, min_even, max_even, available_numbers, frequencies
                        )
                
                # Apply sum filter if specified
                if 'min_sum' in filters or 'max_sum' in filters:
                    total = sum(game)
                    min_sum = filters.get('min_sum', 0)
                    max_sum = filters.get('max_sum', 1000)
                    
                    if total < min_sum or total > max_sum:
                        # Try to adjust the game to meet the sum requirement
                        game = self._adjust_sum(
                            game, min_sum, max_sum, available_numbers, frequencies
                        )
            
            games.append(game)
            
        return games
    
    def _adjust_even_odd(self, game: List[int], min_even: int, max_even: int,
                        available_numbers: List[int], frequencies: Dict[int, int]) -> List[int]:
        """Adjust a game to meet even/odd requirements."""
        # Implementation of even/odd adjustment
        # This is a simplified version - in a real app, you'd want something more sophisticated
        even_count = sum(1 for n in game if n % 2 == 0)
        
        while even_count < min_even:
            # Need more even numbers
            odds = [n for n in game if n % 2 != 0]
            if not odds:
                break
                
            # Replace an odd number with an even one
            odd_to_remove = min(odds, key=lambda x: frequencies.get(x, 0))
            game.remove(odd_to_remove)
            
            # Find an even number not in the game
            evens = [n for n in available_numbers 
                    if n % 2 == 0 and n not in game]
            if not evens:
                break
                
            # Add the most frequent even number
            even_to_add = max(evens, key=lambda x: frequencies.get(x, 0))
            game.append(even_to_add)
            even_count += 1
            
        while even_count > max_even:
            # Need fewer even numbers
            evens = [n for n in game if n % 2 == 0]
            if not evens:
                break
                
            # Replace an even number with an odd one
            even_to_remove = min(evens, key=lambda x: frequencies.get(x, 0))
            game.remove(even_to_remove)
            
            # Find an odd number not in the game
            odds = [n for n in available_numbers 
                   if n % 2 != 0 and n not in game]
            if not odds:
                break
                
            # Add the most frequent odd number
            odd_to_add = max(odds, key=lambda x: frequencies.get(x, 0))
            game.append(odd_to_add)
            even_count -= 1
            
        return sorted(game)
    
    def _adjust_sum(self, game: List[int], min_sum: int, max_sum: int,
                   available_numbers: List[int], frequencies: Dict[int, int]) -> List[int]:
        """Adjust a game to meet sum requirements."""
        # Implementation of sum adjustment
        # This is a simplified version - in a real app, you'd want something more sophisticated
        total = sum(game)
        
        while total < min_sum:
            # Sum is too low, replace a small number with a larger one
            smallest = min(game)
            game.remove(smallest)
            
            # Find a larger number not in the game
            larger = [n for n in available_numbers 
                     if n > smallest and n not in game]
            if not larger:
                break
                
            # Add the most frequent larger number
            new_num = max(larger, key=lambda x: frequencies.get(x, 0))
            game.append(new_num)
            total = total - smallest + new_num
            
        while total > max_sum:
            # Sum is too high, replace a large number with a smaller one
            largest = max(game)
            game.remove(largest)
            
            # Find a smaller number not in the game
            smaller = [n for n in available_numbers 
                      if n < largest and n not in game]
            if not smaller:
                break
                
            # Add the most frequent smaller number
            new_num = max(smaller, key=lambda x: frequencies.get(x, 0))
            game.append(new_num)
            total = total - largest + new_num
            
        return sorted(game)
