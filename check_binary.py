def check_binary():
    file_path = os.path.join('Arquivos', 'games_csv', 'games.csv')
    
    try:
        with open(file_path, 'rb') as f:
            # Read first 200 bytes
            data = f.read(200)
            
            # Print hex dump
            print("Hex dump of first 200 bytes:")
            for i in range(0, len(data), 16):
                chunk = data[i:i+16]
                hex_str = ' '.join(f'{b:02x}' for b in chunk)
                ascii_str = ''.join(chr(b) if 32 <= b <= 126 else '.' for b in chunk)
                print(f"{i:04x}: {hex_str.ljust(47)}  {ascii_str}")
            
            # Check for BOM (Byte Order Mark)
            if data.startswith(b'\xef\xbb\xbf'):
                print("\nFile has UTF-8 BOM")
            elif data.startswith((b'\xff\xfe', b'\xfe\xff')):
                print("\nFile has UTF-16 BOM")
            else:
                print("\nNo BOM detected")
                
    except Exception as e:
        print(f"Error reading file: {e}")

if __name__ == "__main__":
    import os
    check_binary()
