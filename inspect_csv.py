import pandas as pd
import os

def inspect_csv():
    csv_path = os.path.join('Arquivos', 'games_csv', 'games.csv')
    
    # Try different encodings
    encodings = ['utf-8', 'latin1', 'cp1252', 'iso-8859-1']
    
    for encoding in encodings:
        try:
            print(f"Trying encoding: {encoding}")
            df = pd.read_csv(csv_path, encoding=encoding, nrows=5)
            print("Success! First 5 rows:")
            print(df.head())
            print("\nColumns:", df.columns.tolist())
            print("\nData types:")
            print(df.dtypes)
            return df
        except Exception as e:
            print(f"Failed with {encoding}: {str(e)}")
    
    print("All encoding attempts failed.")
    return None

if __name__ == "__main__":
    inspect_csv()
