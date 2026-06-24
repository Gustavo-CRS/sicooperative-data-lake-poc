-- Criação da tabela associado
CREATE TABLE associado (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    sobrenome VARCHAR(100) NOT NULL,
    idade INT NOT NULL,
    email VARCHAR(100) NOT NULL
);

-- Criação da tabela conta
CREATE TABLE conta (
    id SERIAL PRIMARY KEY,
    tipo_conta VARCHAR(50) NOT NULL, -- Simplificando tipo_conta para VARCHAR
    data_criacao TIMESTAMP NOT NULL,
    id_associado INT NOT NULL REFERENCES associado(id)
);

-- Criação da tabela cartao
CREATE TABLE cartao (
    id SERIAL PRIMARY KEY,
    num_cartao BIGINT NOT NULL,
    nom_impresso VARCHAR(100) NOT NULL,
    data_criacao TIMESTAMP NOT NULL, -- Coluna adicionada conforme requisito do arquivo de saída
    id_conta INT NOT NULL REFERENCES conta(id),
    id_associado INT NOT NULL REFERENCES associado(id)
);

-- Criação da tabela movimento
CREATE TABLE movimento (
    id SERIAL PRIMARY KEY,
    vlr_transacao DECIMAL(10,2) NOT NULL,
    des_transacao VARCHAR(255) NOT NULL,
    data_movimento TIMESTAMP NOT NULL,
    id_cartao INT NOT NULL REFERENCES cartao(id)
);

-- Inserção de dados fictícios

INSERT INTO associado (id, nome, sobrenome, idade, email) VALUES
(1, 'João', 'Silva', 35, 'joao.silva@email.com'),
(2, 'Maria', 'Santos', 28, 'maria.santos@email.com'),
(3, 'Carlos', 'Oliveira', 42, 'carlos.oliveira@email.com');

-- Ajustar a sequência do SERIAL para associado (pois inserimos o ID manualmente)
SELECT setval('associado_id_seq', (SELECT MAX(id) FROM associado));

INSERT INTO conta (id, tipo_conta, data_criacao, id_associado) VALUES
(1, 'Corrente', '2020-01-15 10:30:00', 1),
(2, 'Poupança', '2020-01-15 10:35:00', 1),
(3, 'Corrente', '2021-05-20 14:00:00', 2),
(4, 'Corrente', '2019-11-10 09:15:00', 3);

SELECT setval('conta_id_seq', (SELECT MAX(id) FROM conta));

INSERT INTO cartao (id, num_cartao, nom_impresso, data_criacao, id_conta, id_associado) VALUES
(1, 1234567890123456, 'JOAO SILVA', '2020-01-20 12:00:00', 1, 1),
(2, 9876543210987654, 'MARIA SANTOS', '2021-05-25 15:30:00', 3, 2),
(3, 1111222233334444, 'CARLOS OLIVEIRA', '2019-11-15 10:00:00', 4, 3),
(4, 5555666677778888, 'JOAO SILVA', '2022-03-10 08:45:00', 1, 1);

SELECT setval('cartao_id_seq', (SELECT MAX(id) FROM cartao));

INSERT INTO movimento (id, vlr_transacao, des_transacao, data_movimento, id_cartao) VALUES
(1, 150.50, 'Supermercado', '2023-10-01 10:15:23', 1),
(2, 45.00, 'Farmácia', '2023-10-02 09:10:00', 1),
(3, 200.00, 'Restaurante', '2023-10-05 20:30:00', 2),
(4, 15.50, 'Padaria', '2023-10-06 07:45:00', 3),
(5, 500.00, 'Eletrônicos', '2023-10-10 14:20:00', 1),
(6, 120.00, 'Posto de Gasolina', '2023-10-12 18:00:00', 4);

SELECT setval('movimento_id_seq', (SELECT MAX(id) FROM movimento));
