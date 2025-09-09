# Instruções de Execução do Projeto Lotofácil Analyzer

Este documento contém as instruções passo a passo para configurar e executar o projeto Lotofácil Analyzer localmente.

## 1. Configuração do Ambiente

1.  **Criar e Ativar Ambiente Virtual:**

    ```bash
    python -m venv .venv
    # Para Windows:
    .venv\Scripts\activate
    # Para macOS/Linux:
    source .venv/bin/activate
    ```

2.  **Instalar Dependências:**
    ```bash
    pip install -r requirements.txt
    ```

## 2. Execução do Backend (Flask API)

1.  **Navegar para o Diretório do Backend:**

    ```bash
    cd backend
    ```

2.  **Executar a Aplicação Flask:**
    ```bash
    python app.py
    ```
    (O backend será executado em `http://127.0.0.1:5000`)

## 3. Execução do Frontend (Streamlit Application)

1.  **Abrir um Novo Terminal e Ativar o Ambiente Virtual:**
    (Mantenha o terminal do backend aberto e execute estas etapas em um novo terminal)

    ```bash
    # Para Windows:
    .venv\Scripts\activate
    # Para macOS/Linux:
    source .venv/bin/activate
    ```

2.  **Navegar para o Diretório do Frontend:**

    ```bash
    cd frontend
    ```

3.  **Executar a Aplicação Streamlit:**
    ```bash
    streamlit run app.py
    ```
    (O frontend será aberto no seu navegador, geralmente em `http://localhost:8501` ou `http://localhost:8503`)

## 4. Teste das Funcionalidades

Após ambos o backend e o frontend estarem em execução, acesse a URL do Streamlit no seu navegador e teste as seguintes funcionalidades:

- **Importar Dados da Caixa**: Na página "Importar Dados", clique em "Importar Dados da Caixa".
- **Importar Dados de Arquivos (SQL/CSV)**: Na página "Importar Dados", use o carregador de arquivos para selecionar um arquivo SQL ou CSV e clique em "Importar Arquivo [TIPO]".
- **Visualizar Concursos**: Navegue para a página "Visualizar Concursos" e carregue os dados.
- **Visualizar Estatísticas**: Navegue para a página "Visualizar Estatísticas" e calcule as estatísticas, incluindo as avançadas (frequência por período, atrasos, combinações).
- **Gerar Jogos**: Na página "Gerar Jogos", selecione uma estratégia, defina as restrições personalizadas e gere os jogos.
