import pandas as pd
import os

def check_csv():
    csv_path = os.path.join('Arquivos', 'games_csv', 'games.csv')
    try:
        # Try reading with different encodings
        try:
            df = pd.read_csv(csv_path, encoding='utf-8')
            print("Successfully read with UTF-8 encoding")
        except UnicodeDecodeError:
            try:
                df = pd.read_csv(csv_path, encoding='latin1')
                print("Successfully read with Latin1 encoding")
            except Exception as e:
                print(f"Error reading with Latin1: {e}")
                return
        
        print(f"\nCSV file info:")
        print(f"Number of rows: {len(df)}")
        print(f"Columns: {df.columns.tolist()}")
        print("\nFirst 5 rows:")
        print(df.head())
        
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    check_csv()
