def read_file_directly():
    file_path = os.path.join('Arquivos', 'games_csv', 'games.csv')
    
    # Try different encodings
    encodings = ['utf-8', 'latin1', 'cp1252', 'iso-8859-1', 'utf-16']
    
    for encoding in encodings:
        try:
            print(f"\nTrying encoding: {encoding}")
            with open(file_path, 'r', encoding=encoding) as f:
                # Read and print first 5 lines
                print("First 5 lines:")
                for i in range(5):
                    line = f.readline().strip()
                    print(f"{i+1}: {line[:100]}")  # Print first 100 chars of each line
                
                # Print file info
                f.seek(0, 2)  # Go to end of file
                file_size = f.tell()
                f.seek(0)  # Go back to start
                
                # Count lines
                line_count = sum(1 for _ in f)
                print(f"\nFile info with {encoding} encoding:")
                print(f"  Size: {file_size} bytes")
                print(f"  Lines: {line_count}")
                
                # Successfully read the file with this encoding
                return encoding
                
        except Exception as e:
            print(f"  Failed with {encoding}: {str(e)}")
    
    print("\nAll encoding attempts failed.")
    return None

if __name__ == "__main__":
    import os
    read_file_directly()
