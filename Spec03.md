# Especificação do Projeto: Análise de Dados da Lotofácil

## 1. Visão Geral

Este projeto visa desenvolver uma aplicação para analisar os resultados da Lotofácil, identificar padrões e fornecer insights para auxiliar na escolha de números. A aplicação será dividida em duas partes principais: um backend em Python (Flask) para processamento de dados e uma API, e um frontend em Python (Streamlit) para visualização interativa.

## 2. Backend (Python - Flask)

### 2.1. Estrutura de Dados

Os dados dos concursos da Lotofácil serão armazenados em um banco de dados SQLite. A tabela principal `concursos` terá a seguinte estrutura:

- `id` (INTEGER PRIMARY KEY): Número do concurso.
- `data` (TEXT): Data do concurso (formato YYYY-MM-DD).
- `bola1` a `bola15` (INTEGER): Os 15 números sorteados.

### 2.2. População do Banco de Dados

A aplicação deve ser capaz de popular o banco de dados a partir de um arquivo CSV (ex: `games.csv`) contendo os resultados dos concursos.

- **Endpoint:** `POST /api/populate_db`
- **Funcionalidade:** Recebe um arquivo CSV e insere os dados no banco de dados. Deve lidar com a inserção de novos concursos e a atualização de concursos existentes.

### 2.3. Endpoints da API

A API RESTful fornecerá os seguintes endpoints:

- **GET /api/concursos**
  - **Funcionalidade:** Retorna todos os concursos ou um número limitado de concursos (ex: últimos 100).
  - **Parâmetros de Query (Opcional):**
    - `limit` (INTEGER): Limita o número de concursos retornados.
- **GET /api/concursos/<id>**
  - **Funcionalidade:** Retorna os detalhes de um concurso específico pelo `id`.
- **GET /api/estatisticas/frequencia_numeros**
  - **Funcionalidade:** Retorna a frequência de cada número (1 a 25) em todos os concursos.
- **GET /api/estatisticas/numeros_mais_sorteados**
  - **Funcionalidade:** Retorna os números mais sorteados em ordem decrescente de frequência.
  - **Parâmetros de Query (Opcional):**
    - `top` (INTEGER): Limita o número de resultados (ex: top 10).
- **GET /api/estatisticas/numeros_menos_sorteados**
  - **Funcionalidade:** Retorna os números menos sorteados em ordem crescente de frequência.
  - **Parâmetros de Query (Opcional):**
    - `top` (INTEGER): Limita o número de resultados (ex: top 10).
- **GET /api/estatisticas/pares_impares**
  - **Funcionalidade:** Retorna a contagem de números pares e ímpares em cada concurso.
- **GET /api/estatisticas/soma_numeros**
  - **Funcionalidade:** Retorna a soma dos números sorteados em cada concurso.
- **GET /api/estatisticas/padroes_repeticao**
  - **Funcionalidade:** Identifica e retorna padrões de repetição de números entre concursos (ex: números que se repetem do concurso anterior).
  - **Parâmetros de Query (Opcional):**
    - `concursos_anteriores` (INTEGER): Número de concursos anteriores para verificar repetição (default: 1).

## 3. Frontend (Python - Streamlit)

O frontend será uma aplicação Streamlit que consumirá a API do backend para exibir as análises de forma interativa.

### 3.1. Páginas/Seções

- **Página Inicial:**
  - Breve descrição do projeto.
  - Opção para carregar um arquivo CSV para popular/atualizar o banco de dados (usando o endpoint `POST /api/populate_db`).
- **Análise de Concursos:**
  - Tabela com os últimos concursos (consumindo `GET /api/concursos`).
  - Detalhes de um concurso específico ao clicar em seu `id` (consumindo `GET /api/concursos/<id>`).
- **Estatísticas de Números:**
  - Gráfico de barras da frequência de cada número (consumindo `GET /api/estatisticas/frequencia_numeros`).
  - Tabela dos números mais sorteados (consumindo `GET /api/estatisticas/numeros_mais_sorteados`).
  - Tabela dos números menos sorteados (consumindo `GET /api/estatisticas/numeros_menos_sorteados`).
- **Padrões e Tendências:**
  - Gráfico da distribuição de números pares e ímpares (consumindo `GET /api/estatisticas/pares_impares`).
  - Gráfico da soma dos números sorteados (consumindo `GET /api/estatisticas/soma_numeros`).
  - Análise de padrões de repetição (consumindo `GET /api/estatisticas/padroes_repeticao`).

## 4. Requisitos Técnicos

- **Backend:** Python 3.x, Flask, SQLAlchemy (ou sqlite3 diretamente), Pandas (para processamento CSV).
- **Frontend:** Python 3.x, Streamlit, Requests (para consumir a API), Matplotlib/Plotly (para gráficos).
- **Banco de Dados:** SQLite.

## 5. Etapas do Projeto

1. **Configuração do Ambiente:**
   - Criar ambiente virtual.
   - Instalar dependências (Flask, Streamlit, Pandas, etc.).
2. **Desenvolvimento do Backend:**
   - Definir o modelo do banco de dados (SQLite).
   - Implementar a lógica de população do banco de dados a partir de CSV.
   - Implementar os endpoints da API para concursos e estatísticas.
   - Testar os endpoints da API (ex: com Postman ou `curl`).
3. **Desenvolvimento do Frontend:**
   - Criar a estrutura básica do aplicativo Streamlit.
   - Implementar as páginas/seções conforme especificado.
   - Conectar o frontend à API do backend para buscar e exibir os dados.
   - Criar visualizações interativas (gráficos, tabelas).
4. **Documentação:**
   - Atualizar o `README.md` com instruções de instalação e uso.
   - Documentar a API (ex: com Swagger/OpenAPI - opcional, mas recomendado).
5. **Deploy (Opcional):**
   - Configurar a aplicação para deploy em uma plataforma como Heroku ou Railway.
