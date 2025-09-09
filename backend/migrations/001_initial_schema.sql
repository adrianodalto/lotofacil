-- Drop existing tables if they exist
DROP TABLE IF EXISTS concurso_numero;
DROP TABLE IF EXISTS concursos;
DROP TABLE IF EXISTS numeros;
DROP TABLE IF EXISTS estatisticas;

-- Create concursos table
CREATE TABLE IF NOT EXISTS concursos (
    id INTEGER PRIMARY KEY,
    data_sorteio DATE NOT NULL,
    acumulado BOOLEAN DEFAULT FALSE,
    valor_acumulado DECIMAL(15, 2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create numeros table (1-25)
CREATE TABLE IF NOT EXISTS numeros (
    numero INTEGER PRIMARY KEY CHECK (numero BETWEEN 1 AND 25)
);

-- Insert numbers 1-25
INSERT OR IGNORE INTO numeros (numero) 
WITH RECURSIVE nums(n) AS (
    SELECT 1
    UNION ALL
    SELECT n+1 FROM nums WHERE n < 25
)
SELECT n FROM nums;

-- Create junction table for concursos and numeros
CREATE TABLE IF NOT EXISTS concurso_numero (
    concurso_id INTEGER,
    numero INTEGER,
    ordem INTEGER NOT NULL CHECK (ordem BETWEEN 1 AND 15),
    PRIMARY KEY (concurso_id, numero),
    FOREIGN KEY (concurso_id) REFERENCES concursos(id) ON DELETE CASCADE,
    FOREIGN KEY (numero) REFERENCES numeros(numero)
);

-- Create estatisticas table
CREATE TABLE IF NOT EXISTS estatisticas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    concurso_id INTEGER,
    qtd_pares INTEGER NOT NULL,
    qtd_impares INTEGER NOT NULL,
    soma_numeros INTEGER NOT NULL,
    numeros_repetidos_anterior TEXT,
    atraso_medio REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (concurso_id) REFERENCES concursos(id) ON DELETE CASCADE
);

-- Create views for common queries
CREATE VIEW IF NOT EXISTS vw_frequencia_numeros AS
SELECT 
    n.numero,
    COUNT(cn.numero) as frequencia,
    (SELECT COUNT(DISTINCT concurso_id) FROM concurso_numero) as total_concursos
FROM 
    numeros n
LEFT JOIN 
    concurso_numero cn ON n.numero = cn.numero
GROUP BY 
    n.numero
ORDER BY 
    frequencia DESC, n.numero;

CREATE VIEW IF NOT EXISTS vw_estatisticas_concursos AS
SELECT 
    c.id as concurso_id,
    c.data_sorteio,
    e.qtd_pares,
    e.qtd_impares,
    e.soma_numeros,
    e.numeros_repetidos_anterior,
    e.atraso_medio
FROM 
    concursos c
JOIN 
    estatisticas e ON c.id = e.concurso_id
ORDER BY 
    c.id DESC;
