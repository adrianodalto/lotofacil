import pandas as pd
import sqlite3
from backend.database import DATABASE_FILE, create_connection, create_tables

import io
import pandas as pd
import sqlite3
from backend.database import DATABASE_FILE, create_connection, create_tables

def populate_db_from_csv_content(csv_content: str) -> bool:
    """
    Populates the 'concursos' table in the SQLite database from CSV content (string).
    Handles insertion of new contests and updates existing ones.
    """
    create_tables() # Ensure tables exist

    try:
        df = pd.read_csv(io.StringIO(csv_content))
    except Exception as e:
        print(f"Error reading CSV content: {e}")
        return False

    conn = create_connection()
    if not conn:
        print("Error: Could not connect to the database.")
        return False

    cursor = conn.cursor()
    success_count = 0
    fail_count = 0

    for index, row in df.iterrows():
        try:
            concurso_id = int(row['Concurso'])
            data = row['Data']
            bolas = [int(row[f'Bola{i}']) for i in range(1, 16)]

            # Check if contest already exists
            cursor.execute("SELECT id FROM concursos WHERE id = ?", (concurso_id,))
            existing_concurso = cursor.fetchone()

            if existing_concurso:
                # Update existing contest
                update_query = f"""
                    UPDATE concursos
                    SET data = ?, bola1 = ?, bola2 = ?, bola3 = ?, bola4 = ?, bola5 = ?,
                        bola6 = ?, bola7 = ?, bola8 = ?, bola9 = ?, bola10 = ?,
                        bola11 = ?, bola12 = ?, bola13 = ?, bola14 = ?, bola15 = ?
                    WHERE id = ?;
                """
                cursor.execute(update_query, (data, *bolas, concurso_id))
                # print(f"Updated contest {concurso_id}") # Removed for less verbose output
            else:
                # Insert new contest
                insert_query = f"""
                    INSERT INTO concursos (id, data, bola1, bola2, bola3, bola4, bola5,
                                          bola6, bola7, bola8, bola9, bola10,
                                          bola11, bola12, bola13, bola14, bola15)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """
                cursor.execute(insert_query, (concurso_id, data, *bolas))
                # print(f"Inserted contest {concurso_id}") # Removed for less verbose output
            success_count += 1
        except KeyError as ke:
            print(f"Skipping row {index} due to missing column: {ke}")
            fail_count += 1
        except ValueError as ve:
            print(f"Skipping row {index} due to data conversion error: {ve}")
            fail_count += 1
        except sqlite3.Error as sqle:
            print(f"Database error for row {index} (Concurso {row.get('Concurso', 'N/A')}): {sqle}")
            fail_count += 1
        except Exception as e:
            print(f"An unexpected error occurred for row {index}: {e}")
            fail_count += 1

    conn.commit()
    conn.close()
    print(f"Database population complete. Successfully processed {success_count} rows, failed {fail_count} rows.")
    return True

# The original populate_db_from_csv can be kept or removed based on need.
# For now, I'll keep it but comment out the __main__ block to avoid automatic execution.
# def populate_db_from_csv(csv_file_path):
#     """
#     Populates the 'concursos' table in the SQLite database from a CSV file.
#     Handles insertion of new contests and updates existing ones.
#     """
#     create_tables() # Ensure tables exist

#     try:
#         df = pd.read_csv(csv_file_path)
#     except FileNotFoundError:
#         print(f"Error: CSV file not found at {csv_file_path}")
#         return False
#     except Exception as e:
#         print(f"Error reading CSV file: {e}")
#         return False

#     conn = create_connection()
#     if not conn:
#         print("Error: Could not connect to the database.")
#         return False

#     cursor = conn.cursor()
#     success_count = 0
#     fail_count = 0

#     for index, row in df.iterrows():
#         try:
#             concurso_id = int(row['Concurso'])
#             data = row['Data']
#             bolas = [int(row[f'Bola{i}']) for i in range(1, 16)]

#             # Check if contest already exists
#             cursor.execute("SELECT id FROM concursos WHERE id = ?", (concurso_id,))
#             existing_concurso = cursor.fetchone()

#             if existing_concurso:
#                 # Update existing contest
#                 update_query = f"""
#                     UPDATE concursos
#                     SET data = ?, bola1 = ?, bola2 = ?, bola3 = ?, bola4 = ?, bola5 = ?,
#                         bola6 = ?, bola7 = ?, bola8 = ?, bola9 = ?, bola10 = ?,
#                         bola11 = ?, bola12 = ?, bola13 = ?, bola14 = ?, bola15 = ?
#                     WHERE id = ?;
#                 """
#                 cursor.execute(update_query, (data, *bolas, concurso_id))
#                 # print(f"Updated contest {concurso_id}")
#             else:
#                 # Insert new contest
#                 insert_query = f"""
#                     INSERT INTO concursos (id, data, bola1, bola2, bola3, bola4, bola5,
#                                           bola6, bola7, bola8, bola9, bola10,
#                                           bola11, bola12, bola13, bola14, bola15)
#                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
#                 """
#                 cursor.execute(insert_query, (concurso_id, data, *bolas))
#                 # print(f"Inserted contest {concurso_id}")
#             success_count += 1
#         except KeyError as ke:
#             print(f"Skipping row {index} due to missing column: {ke}")
#             fail_count += 1
#         except ValueError as ve:
#             print(f"Skipping row {index} due to data conversion error: {ve}")
#             fail_count += 1
#         except sqlite3.Error as sqle:
#             print(f"Database error for row {index} (Concurso {row.get('Concurso', 'N/A')}): {sqle}")
#             fail_count += 1
#         except Exception as e:
#             print(f"An unexpected error occurred for row {index}: {e}")
#             fail_count += 1

#     conn.commit()
#     conn.close()
#     print(f"Database population complete. Successfully processed {success_count} rows, failed {fail_count} rows.")
#     return True

# if __name__ == '__main__':
#     # Example usage:
#     # Make sure 'games.csv' is in 'Arquivos/games_csv/'
#     csv_path = 'Arquivos/games_csv/games.csv'
#     if populate_db_from_csv(csv_path):
#         print("Database populated successfully!")
#     else:
#         print("Failed to populate database.")