# Analisador Lotofácil

Este projeto oferece uma aplicação web para analisar os resultados da loteria Lotofácil, importar dados de várias fontes, visualizar estatísticas e gerar sugestões de jogos com base em diferentes estratégias. A aplicação é dividida em uma API de backend Flask e um frontend Streamlit.

## Funcionalidades

- **Importar Dados da Caixa**: Busca automaticamente os últimos dados de concursos da Lotofácil do site da Caixa Econômica Federal.
- **Importar Dados de Arquivos**: Permite aos usuários carregar e importar dados de concursos de arquivos SQL ou CSV.
- **Visualizar Concursos**: Exibe uma lista de todos os concursos da Lotofácil importados, com uma opção para filtrar por número de concurso.
- **Visualizar Estatísticas**: Calcula e visualiza várias estatísticas, incluindo frequência de números, distribuição de pares/ímpares, soma dos números, análise de linhas/colunas e números primos.
- **Gerar Jogos**: Gera sugestões de jogos da Lotofácil usando diferentes estratégias (aleatório, números mais frequentes, números menos frequentes, equilibrado).
- **Exportar Jogos**: Exporta os jogos gerados para um arquivo CSV.

## Estrutura do Projeto

O projeto está organizado em duas partes principais:

- **`backend/`**: Contém a API Flask que lida com a importação de dados, interações com o banco de dados e cálculos estatísticos.
  - [`backend/app.py`](backend/app.py): A aplicação Flask principal.
  - [`backend/lotofacil.py`](backend/lotofacil.py): Contém a classe `LotofacilAnalyzer` com toda a lógica central para processamento de dados, operações de banco de dados e geração de jogos.
  - [`backend/data/concursos.db`](backend/data/concursos.db): Arquivo de banco de dados SQLite onde os dados dos concursos são armazenados.
- **`frontend/`**: Contém a aplicação Streamlit para a interface do usuário.
  - [`frontend/app.py`](frontend/app.py): A aplicação Streamlit que interage com o backend Flask.

## Configuração e Instalação

Siga estas etapas para configurar e executar o projeto localmente:

1.  **Clonar o repositório (se aplicável):**

    ```bash
    git clone [url-do-seu-repositorio]
    cd lotofacil-analise
    ```

2.  **Criar um Ambiente Virtual Python:**
    É recomendável usar um ambiente virtual para gerenciar as dependências.

    ```bash
    python -m venv .venv
    ```

3.  **Ativar o Ambiente Virtual:**

    - **Windows:**
      ```bash
      .venv\Scripts\activate
      ```
    - **macOS/Linux:**
      ```bash
      source .venv/bin/activate
      ```

4.  **Instalar Dependências:**
    Instale os pacotes Python necessários usando `pip`.

    ```bash
    pip install -r requirements.txt
    ```

    (Certifique-se de que `requirements.txt` contenha `Flask`, `pandas`, `requests`, `streamlit`, `sqlite3` - embora `sqlite3` geralmente seja embutido no Python).

5.  **Executar o Backend Flask:**
    Navegue até o diretório `backend` e execute a aplicação Flask.

    ```bash
    cd backend
    python app.py
    ```

    A API do backend geralmente será executada em `http://127.0.0.1:5000`.

6.  **Executar o Frontend Streamlit:**
    Abra um **novo terminal**, ative o ambiente virtual, navegue até o diretório `frontend` e execute a aplicação Streamlit.
    ```bash
    cd frontend
    streamlit run app.py
    ```
    A aplicação Streamlit será aberta em seu navegador web (geralmente `http://localhost:8501`).

## Uso

### Importando Dados

1.  **Da Caixa**: Na página "Importar Dados", clique em "Importar Dados da Caixa" para buscar os últimos resultados.
2.  **De Arquivo (SQL/CSV)**: Na página "Importar Dados", use o carregador "Escolha um arquivo (SQL ou CSV)" para selecionar seu arquivo de dados. A aplicação detectará o tipo de arquivo. Clique no botão "Importar Arquivo [TIPO_DO_ARQUIVO]" para processar.
    - **Arquivos SQL**: Devem conter instruções `CREATE TABLE` e `INSERT` compatíveis com o esquema da tabela `concursos`.
    - **Arquivos CSV**: Devem ter as colunas `concurso`, `data_sorteio` e `numeros` (onde `numeros` é uma string de números separados por vírgula, por exemplo, "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15").

### Visualizando Concursos e Estatísticas

Navegue para as páginas "Visualizar Concursos" ou "Visualizar Estatísticas" usando a barra lateral. Use os botões fornecidos para carregar dados ou calcular estatísticas.

### Gerando Jogos

Vá para a página "Gerar Jogos", selecione sua estratégia e quantidade preferidas e clique em "Gerar Jogos". Você também pode exportar os jogos gerados para um arquivo CSV.

## Melhorias Futuras

Para transformar este sistema Lotofácil em uma aplicação mais abrangente e robusta, considere os seguintes próximos passos:

1.  **Autenticação e Perfis de Usuário**:

    - Implementar registro e login de usuários.
    - Permitir que os usuários salvem seus jogos gerados, números favoritos e estratégias personalizadas em seus perfis.
    - Estatísticas personalizadas com base em critérios definidos pelo usuário.

2.  **Análise Estatística Avançada**:

    - **Integração com Machine Learning**: Explorar o uso de modelos de ML (por exemplo, classificação, regressão) para prever padrões de números ou probabilidades com base em dados históricos.
    - **Números Quentes/Frios ao Longo do Tempo**: Acompanhar a frequência dos números em diferentes períodos de tempo (por exemplo, últimos 10, 50, 100 concursos).
    - **Análise de Combinações de Números**: Analisar a frequência de pares, trincas ou outras combinações de números.
    - **Análise de Atraso**: Acompanhar por quanto tempo cada número esteve ausente dos sorteios.

3.  **Estratégias Aprimoradas de Geração de Jogos**:

    - **Estratégias Personalizáveis**: Permitir que os usuários definam suas próprias regras para a geração de jogos (por exemplo, "sempre incluir estes 3 números", "evitar estes 2 números", "garantir 7 números ímpares e 8 pares").
    - **Reconhecimento de Padrões**: Implementar algoritmos para identificar e aproveitar padrões históricos em sequências de números.
    - **Simulações de Monte Carlo**: Executar simulações para avaliar os resultados potenciais de diferentes estratégias de jogo.

4.  **Atualizações de Dados em Tempo Real**:

    - Implementar uma tarefa agendada (por exemplo, usando Celery ou um simples cron job) para buscar e atualizar automaticamente os dados dos concursos da Caixa regularmente, em vez de depender da importação manual.

5.  **Interface de Usuário Aprimorada (Frontend)**:

    - **Visualizações Interativas**: Usar bibliotecas de gráficos mais avançadas (por exemplo, Plotly, Altair) para visualizações de dados mais ricas e interativas.
    - **Design Responsivo**: Garantir que a aplicação seja totalmente responsiva e funcione bem em vários dispositivos (desktop, tablet, celular).
    - **Interface de Simulação de Jogos**: Permitir que os usuários simulem seus jogos gerados contra dados históricos para ver os ganhos potenciais.

6.  **Gerenciamento de Banco de Dados**:

    - **Backup/Restauração do Banco de Dados**: Implementar recursos para fazer backup e restaurar facilmente o banco de dados `concursos.db`.
    - **Limpeza/Validação de Dados**: Adicionar validação de dados mais robusta durante a importação para lidar com dados malformados.

7.  **Notificações e Alertas**:

    - Notificar os usuários quando novos resultados de concursos estiverem disponíveis ou quando seus jogos gerados corresponderem aos números vencedores.

8.  **Implantação**:
    - Instruções e scripts para implantar a aplicação em uma plataforma de nuvem (por exemplo, Heroku, AWS, Google Cloud, Azure).
