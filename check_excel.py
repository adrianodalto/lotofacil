import pandas as pd
import sys

def check_excel_structure(file_path):
    try:
        # Ler o arquivo Excel
        xls = pd.ExcelFile(file_path)
        
        print(f"Planilhas disponíveis no arquivo: {xls.sheet_names}")
        
        # Verificar cada planilha
        for sheet_name in xls.sheet_names:
            print(f"\n--- Planilha: {sheet_name} ---")
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            
            # Mostrar informações básicas
            print(f"Número de linhas: {len(df)}")
            print(f"Colunas: {list(df.columns)}")
            
            # Mostrar as primeiras 2 linhas
            print("\nPrimeiras 2 linhas:")
            print(df.head(2).to_string())
            
            # Verificar valores únicos nas colunas numéricas
            print("\nValores únicos nas colunas numéricas:")
            for col in df.select_dtypes(include=['int64', 'float64']).columns:
                unique_vals = df[col].unique()
                print(f"{col}: {len(unique_vals)} valores únicos")
                if len(unique_vals) < 10:  # Mostrar valores se forem poucos
                    print(f"   {sorted(unique_vals)}")
            
    except Exception as e:
        print(f"Erro ao processar o arquivo: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python check_excel.py <caminho_para_arquivo_excel>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    print(f"Verificando estrutura do arquivo: {file_path}")
    check_excel_structure(file_path)
