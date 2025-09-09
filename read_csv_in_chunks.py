import pandas as pd
import os

def read_csv_in_chunks():
    csv_path = os.path.join('Arquivos', 'games_csv', 'games.csv')
    
    try:
        # Read just the first row to get the column names
        df_sample = pd.read_csv(csv_path, nrows=1, encoding='latin1')
        print("Columns in the CSV file:")
        print(df_sample.columns.tolist())
        
        # Now read the first 5 rows with data
        print("\nFirst 5 rows of data:")
        df_sample = pd.read_csv(csv_path, nrows=5, encoding='latin1')
        print(df_sample)
        
        # Get basic info about the file
        print("\nFile information:")
        print(f"Number of columns: {len(df_sample.columns)}")
        print(f"Column names: {', '.join(df_sample.columns)}")
        
        # Try to read in chunks to handle large file
        print("\nReading file in chunks...")
        chunk_size = 1000
        total_rows = 0
        
        for chunk in pd.read_csv(csv_path, chunksize=chunk_size, encoding='latin1'):
            total_rows += len(chunk)
            print(f"Read {total_rows} rows so far...")
            # Just read the first chunk to get an idea of the data
            if total_rows >= chunk_size:
                print("\nSample from first chunk:")
                print(chunk.head())
                break
                
        print(f"\nTotal rows in file: {total_rows}")
        
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    read_csv_in_chunks()
