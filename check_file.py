import pandas as pd
import sys

def check_file(file_path):
    try:
        print(f"Verificando o arquivo: {file_path}")
        
        # Tentar ler o arquivo Excel
        xls = pd.ExcelFile(file_path)
        print(f"Planilhas encontradas: {xls.sheet_names}")
        
        # Ler a primeira planilha
        df = pd.read_excel(file_path, sheet_name=0)
        
        # Mostrar informações básicas
        print(f"\nFormato do DataFrame: {df.shape}")
        print("\nColunas encontradas:")
        for col in df.columns:
            print(f"- {col}")
        
        # Mostrar as primeiras linhas
        print("\nPrimeiras 2 linhas dos dados:")
        print(df.head(2).to_string())
        
        # Verificar valores únicos nas colunas numéricas
        print("\nValores únicos nas colunas numéricas:")
        for col in df.select_dtypes(include=['int64', 'float64']).columns:
            unique_vals = df[col].unique()
            print(f"{col}: {len(unique_vals)} valores únicos")
            if len(unique_vals) <= 10:  # Mostrar valores se forem poucos
                print(f"   {sorted(unique_vals)}")
        
        return True
        
    except Exception as e:
        print(f"\nErro ao processar o arquivo: {str(e)}")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python check_file.py <caminho_para_arquivo_excel>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    check_file(file_path)
