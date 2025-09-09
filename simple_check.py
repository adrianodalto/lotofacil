import sys

def main():
    file_path = "Arquivos/lotofacil_resultados.xlsx"
    
    try:
        print(f"Verificando o arquivo: {file_path}")
        
        # Tentar abrir o arquivo para leitura binária
        with open(file_path, 'rb') as f:
            print("Arquivo aberto com sucesso!")
            print(f"Tamanho do arquivo: {len(f.read())} bytes")
            
    except FileNotFoundError:
        print(f"Erro: O arquivo {file_path} não foi encontrado.")
    except Exception as e:
        print(f"Erro ao processar o arquivo: {str(e)}")

if __name__ == "__main__":
    main()
