import os

def check_file_access():
    csv_path = os.path.join('Arquivos', 'games_csv', 'games.csv')
    abs_path = os.path.abspath(csv_path)
    
    print(f"Checking file: {abs_path}")
    
    # Check if file exists
    if not os.path.exists(abs_path):
        print("Error: File does not exist.")
        return
    
    # Check file size
    file_size = os.path.getsize(abs_path)
    print(f"File size: {file_size} bytes")
    
    # Check file permissions
    print(f"Readable: {os.access(abs_path, os.R_OK)}")
    print(f"Writable: {os.access(abs_path, os.W_OK)}")
    
    # Try to read first 100 bytes in binary mode
    try:
        with open(abs_path, 'rb') as f:
            first_100 = f.read(100)
            print("\nFirst 100 bytes (hex):")
            print(' '.join(f'{b:02x}' for b in first_100))
            print("\nFirst 100 bytes (ASCII):")
            print(''.join(chr(b) if 32 <= b <= 126 else '.' for b in first_100))
    except Exception as e:
        print(f"Error reading file: {e}")

if __name__ == "__main__":
    check_file_access()
