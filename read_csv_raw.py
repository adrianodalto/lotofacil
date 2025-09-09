import csv
import os

def read_csv_raw():
    csv_path = os.path.join('Arquivos', 'games_csv', 'games.csv')
    
    try:
        with open(csv_path, 'r', encoding='latin1') as f:
            # Read the first 5 lines
            for i, line in enumerate(f):
                if i < 5:  # Print first 5 lines
                    print(f"Line {i+1}: {line.strip()}")
                else:
                    break
        
        # Now try to read with csv reader
        print("\nTrying to parse with CSV reader:")
        with open(csv_path, 'r', encoding='latin1') as f:
            reader = csv.reader(f)
            for i, row in enumerate(reader):
                if i < 3:  # Print first 3 rows
                    print(f"Row {i+1}: {row}")
                else:
                    break
                    
    except Exception as e:
        print(f"Error reading file: {e}")

if __name__ == "__main__":
    read_csv_raw()
