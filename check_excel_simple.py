import pandas as pd

print("Tentando ler o arquivo Excel...")
df = pd.read_excel("Arquivos/lotofacil_resultados.xlsx")
print("Arquivo lido com sucesso!")
print("\nPrimeiras 2 linhas:")
print(df.head(2).to_string())
print("\nColunas:", list(df.columns))
