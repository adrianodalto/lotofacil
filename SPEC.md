# Especificação Técnica do Sistema Analisador Lotofácil

Este documento detalha as funcionalidades atuais, a arquitetura técnica, a estratégia de implantação e os próximos passos para o desenvolvimento do sistema Analisador Lotofácil.

## 1. Funcionalidades Atuais

O sistema Analisador Lotofácil oferece as seguintes funcionalidades principais:

### 1.1. Importação de Dados

- **Importação da Caixa Econômica Federal**: Permite buscar e importar os resultados mais recentes dos concursos da Lotofácil diretamente do site da Caixa.
- **Importação de Arquivos (SQL/CSV)**: Suporta o upload de arquivos SQL e CSV para popular o banco de dados com dados de concursos.
  - **SQL**: Executa scripts SQL contendo `CREATE TABLE` e `INSERT` para a tabela de concursos.
  - **CSV**: Lê arquivos CSV com colunas `concurso`, `data_sorteio` e `numeros` (números separados por vírgula).

### 1.2. Visualização e Análise

- **Visualização de Concursos**: Exibe uma tabela paginada de todos os concursos importados, com opção de filtro por número de concurso.
- **Estatísticas Detalhadas**: Calcula e apresenta estatísticas sobre os concursos, incluindo:
  - Frequência de cada número.
  - Distribuição de números pares e ímpares.
  - Soma média dos números sorteados.
  - Análise de frequência por linha e coluna.
  - Contagem de números primos.
  - Números mais e menos sorteados.

### 1.3. Geração de Jogos

- **Estratégias de Geração**: Gera jogos da Lotofácil com base em diferentes estratégias:
  - **Aleatório**: Seleção totalmente aleatória de 15 números.
  - **Mais Sorteados**: Prioriza números com maior frequência histórica.
  - **Menos Sorteados**: Prioriza números com menor frequência histórica.
  - **Equilibrado**: Combina números mais e menos sorteados para um jogo balanceado.
- **Exportação de Jogos**: Permite exportar os jogos gerados para um arquivo CSV.

## 2. Arquitetura Técnica

O sistema é composto por duas aplicações distintas que se comunicam via HTTP:

### 2.1. Backend (Flask API)

- **Tecnologia**: Python com framework Flask.
- **Função**: Responsável pela lógica de negócios, acesso ao banco de dados, cálculos estatísticos e geração de jogos.
- **Banco de Dados**: SQLite (`backend/data/concursos.db`) para armazenamento dos dados dos concursos.
- **Endpoints Principais**:
  - `GET /`: Mensagem de boas-vindas.
  - `POST /import_data`: Importa dados da Caixa.
  - `POST /import_file`: Importa dados de arquivos SQL/CSV.
  - `GET /concursos`: Carrega concursos (com filtro opcional).
  - `GET /statistics`: Calcula e retorna estatísticas.
  - `POST /generate_game`: Gera jogos com base em estratégia.

### 2.2. Frontend (Streamlit Application)

- **Tecnologia**: Python com framework Streamlit.
- **Função**: Fornece a interface de usuário interativa para interagir com a API do backend.
- **Comunicação**: Utiliza a biblioteca `requests` para fazer chamadas HTTP para o backend Flask.

## 3. Estratégia de Implantação

A implantação do sistema envolve a execução independente do backend Flask e do frontend Streamlit.

### 3.1. Ambiente de Desenvolvimento Local

1.  **Pré-requisitos**: Python 3.8+, `pip`.
2.  **Clonagem**: Clonar o repositório do projeto.
3.  **Ambiente Virtual**: Criar e ativar um ambiente virtual Python.
4.  **Dependências**: Instalar as dependências listadas em `requirements.txt`.
5.  **Execução do Backend**: Iniciar o `backend/app.py` usando `python app.py`.
6.  **Execução do Frontend**: Iniciar o `frontend/app.py` usando `streamlit run app.py` em um terminal separado.

### 3.2. Implantação em Produção (Sugestões)

Para implantação em produção, recomenda-se:

- **Backend**: Utilizar um servidor WSGI (ex: Gunicorn, uWSGI) para servir a aplicação Flask, atrás de um proxy reverso (ex: Nginx, Apache).
- **Frontend**: O Streamlit pode ser implantado em plataformas como Streamlit Cloud, Heroku, ou como uma aplicação Dockerizada.
- **Containerização**: Empacotar o backend e o frontend em contêineres Docker para facilitar a portabilidade e o gerenciamento.
- **Orquestração**: Utilizar ferramentas como Docker Compose ou Kubernetes para gerenciar a implantação de múltiplos contêineres.
- **Banco de Dados**: Para maior escalabilidade e robustez, considerar a migração do SQLite para um banco de dados mais robusto como PostgreSQL ou MySQL.

## 4. Próximos Passos e Melhorias Futuras (Roadmap)

As seguintes melhorias são propostas para evoluir o sistema:

### 4.1. Autenticação e Perfis de Usuário

- **Registro/Login**: Implementar um sistema de autenticação de usuários (ex: JWT, OAuth).
- **Perfis de Usuário**: Criar perfis para que os usuários possam salvar:
  - Jogos gerados.
  - Números favoritos.
  - Estratégias de jogo personalizadas.
- **Estatísticas Personalizadas**: Gerar estatísticas e recomendações baseadas no histórico e preferências de cada usuário.

### 4.2. Análise Estatística Avançada

- **Integração com Machine Learning**:
  - **Objetivo**: Prever padrões ou probabilidades de números com base em dados históricos.
  - **Tecnologias**: Scikit-learn, TensorFlow/PyTorch.
  - **Modelos**: Regressão logística, redes neurais, árvores de decisão.
- **Análise de Frequência Temporal**:
  - **Funcionalidade**: Rastrear a frequência de números em janelas de tempo específicas (ex: últimos 10, 50, 100 concursos).
  - **Visualização**: Gráficos de linha ou calor para mostrar a evolução da frequência.
- **Análise de Combinações**:
  - **Funcionalidade**: Identificar a frequência de pares, trincas e outras combinações de números.
  - **Algoritmos**: Mineração de conjuntos de itens frequentes (ex: algoritmo Apriori).
- **Análise de Atraso**:
  - **Funcionalidade**: Monitorar por quanto tempo cada número esteve ausente dos sorteios.
  - **Visualização**: Tabela ou gráfico mostrando os números mais "atrasados".

### 4.3. Estratégias Aprimoradas de Geração de Jogos

- **Estratégias Customizáveis pelo Usuário**:
  - **Interface**: Permitir que os usuários definam regras como: "incluir sempre X números", "evitar Y números", "garantir Z números pares/ímpares".
  - **Backend**: Lógica para interpretar e aplicar essas regras na geração.
- **Reconhecimento de Padrões**:
  - **Funcionalidade**: Implementar algoritmos para identificar e replicar padrões históricos de sorteios.
- **Simulações de Monte Carlo**:
  - **Funcionalidade**: Executar simulações para avaliar o desempenho de diferentes estratégias de jogo contra dados históricos.
  - **Relatórios**: Apresentar probabilidades de acerto e retornos esperados.

### 4.4. Atualizações de Dados em Tempo Real

- **Agendamento de Tarefas**:
  - **Tecnologia**: Celery (com Redis/RabbitMQ como broker) ou cron jobs.
  - **Funcionalidade**: Agendar a busca automática de novos resultados da Caixa em intervalos regulares (ex: diariamente, semanalmente).

### 4.5. Interface de Usuário Aprimorada (Frontend)

- **Visualizações Interativas**:
  - **Bibliotecas**: Plotly, Altair, Bokeh.
  - **Funcionalidade**: Gráficos dinâmicos e interativos para estatísticas.
- **Design Responsivo**:
  - **Frameworks**: Bootstrap, CSS Grid/Flexbox.
  - **Objetivo**: Garantir que a aplicação funcione bem em desktops, tablets e celulares.
- **Interface de Simulação de Jogos**:
  - **Funcionalidade**: Uma seção onde os usuários podem testar seus jogos gerados contra o histórico de concursos para ver quantos acertos teriam.

### 4.6. Gerenciamento de Banco de Dados

- **Backup/Restauração**:
  - **Funcionalidade**: Botões na interface para realizar backup e restauração do `concursos.db`.
  - **Backend**: Lógica para copiar/restaurar o arquivo SQLite.
- **Validação e Limpeza de Dados**:
  - **Funcionalidade**: Adicionar validações mais robustas durante a importação para garantir a integridade dos dados.
  - **Ferramentas**: Pandas para limpeza e transformação.

### 4.7. Notificações e Alertas

- **Sistema de Notificação**:
  - **Canais**: E-mail, notificações push (se houver app mobile), alertas na interface.
  - **Eventos**: Novos resultados de concursos, jogos gerados que correspondem a números vencedores.

### 4.8. Implantação

- **Documentação Detalhada**:
  - **Conteúdo**: Guias passo a passo para implantação em diferentes plataformas de nuvem (Heroku, AWS EC2/ECS, Google Cloud Run/App Engine, Azure App Service).
- **Scripts de Implantação**:
  - **Ferramentas**: Dockerfiles, scripts de CI/CD (GitHub Actions, GitLab CI).

Este documento servirá como um guia para o desenvolvimento contínuo do Analisador Lotofácil, garantindo que todas as funcionalidades e melhorias sejam planejadas e implementadas de forma estruturada.
