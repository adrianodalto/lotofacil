import csv
import os

def detect_dialect():
    csv_path = os.path.join('Arquivos', 'games_csv', 'games.csv')
    
    try:
        # Read first 1000 bytes to detect dialect
        with open(csv_path, 'r', encoding='latin1') as f:
            sample = f.read(1000)
            
        # Try to detect the dialect
        dialect = csv.Sniffer().sniff(sample)
        print(f"Detected CSV dialect:")
        print(f"  Delimiter: {repr(dialect.delimiter)}")
        print(f"  Doublequote: {dialect.doublequote}")
        print(f"  Escapechar: {repr(dialect.escapechar) if dialect.escapechar else 'None'}")
        print(f"  Lineterminator: {repr(dialect.lineterminator)}")
        print(f"  Quotechar: {repr(dialect.quotechar)}")
        print(f"  Quoting: {dialect.quoting}")
        print(f"  Skipinitialspace: {dialect.skipinitialspace}")
        
        # Now try to read the first few rows with the detected dialect
        print("\nFirst 5 rows with detected dialect:")
        with open(csv_path, 'r', encoding='latin1') as f:
            reader = csv.reader(f, dialect)
            for i, row in enumerate(reader):
                if i < 5:  # Print first 5 rows
                    print(f"Row {i+1}: {row}")
                else:
                    break
        
    except Exception as e:
        print(f"Error: {str(e)}")
        
        # Try with common delimiters if detection fails
        print("\nTrying common delimiters...")
        delimiters = [',', ';', '\t', '|']
        
        for delim in delimiters:
            try:
                print(f"\nTrying delimiter: {repr(delim)}")
                with open(csv_path, 'r', encoding='latin1') as f:
                    reader = csv.reader(f, delimiter=delim)
                    for i, row in enumerate(reader):
                        if i < 3:  # Print first 3 rows
                            print(f"Row {i+1}: {row}")
                        else:
                            break
            except Exception as e:
                print(f"  Failed with {repr(delim)}: {str(e)}")

if __name__ == "__main__":
    detect_dialect()
