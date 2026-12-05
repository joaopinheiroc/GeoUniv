-- =====================================================================
-- GeoUniv - Entrega 3: Modelo Relacional e Implementação (PostgreSQL)
-- =====================================================================

-- =====================================================================
-- BLOCO 0: Limpeza (permite rodar o script várias vezes)
-- =====================================================================
DROP TABLE IF EXISTS evento_espaco, manutencao, equipamento, evento, ocorrencia, reserva,
                     usuario, departamento, espaco, bloco, campus CASCADE;

-- =====================================================================
-- BLOCO 1: DDL - Criação das tabelas
-- Política de ON DELETE:
--   CASCADE  -> composição/entidade fraca (campus->bloco->espaco->evento)
--   SET NULL -> chefia de departamento
--   RESTRICT -> demais FKs (preserva histórico de reservas, ocorrências,
--               equipamentos e manutenções)
-- =====================================================================

-- Tabela campus
CREATE TABLE campus (
  id_campus SERIAL PRIMARY KEY,
  nome      VARCHAR(100) NOT NULL,
  endereco  VARCHAR(200) NOT NULL
);

-- Tabela bloco (relacionamento abriga: campus 1:N bloco)
CREATE TABLE bloco (
  id_bloco  SERIAL PRIMARY KEY,
  nome      VARCHAR(100) NOT NULL,
  sigla     VARCHAR(10)  NOT NULL,
  id_campus INT NOT NULL,
  CONSTRAINT fk_bloco_campus FOREIGN KEY (id_campus)
    REFERENCES campus(id_campus) ON DELETE CASCADE
);

-- Tabela espaco (entidade fraca de bloco: identificada por id_bloco + numero)
-- Chave substituta id_espaco; a identificação por bloco é garantida por UNIQUE.
CREATE TABLE espaco (
  id_espaco  SERIAL PRIMARY KEY,
  numero     VARCHAR(20)  NOT NULL,
  nome       VARCHAR(100) NOT NULL,
  capacidade INT NOT NULL CHECK (capacidade > 0),
  tipo       VARCHAR(50)  NOT NULL
             CHECK (tipo IN ('Laboratório', 'Sala de Aula', 'Auditório', 'Reunião')),
  id_bloco   INT NOT NULL,
  CONSTRAINT fk_espaco_bloco FOREIGN KEY (id_bloco)
    REFERENCES bloco(id_bloco) ON DELETE CASCADE,
  CONSTRAINT uq_espaco_bloco_numero UNIQUE (id_bloco, numero)
);

-- Tabela departamento (FK da chefia é adicionada após criar usuario)
CREATE TABLE departamento (
  id_depto         SERIAL PRIMARY KEY,
  nome             VARCHAR(100) NOT NULL,
  centro_academico VARCHAR(100) NOT NULL,
  id_chefe         INT,
  CONSTRAINT uq_departamento_chefe UNIQUE (id_chefe)   -- chefia 1:1
);

-- Tabela usuario (relacionamento vincula: departamento 1:N usuario)
CREATE TABLE usuario (
  id_usuario SERIAL PRIMARY KEY,
  matricula  VARCHAR(20)  NOT NULL UNIQUE,
  nome       VARCHAR(100) NOT NULL,
  email      VARCHAR(100) NOT NULL UNIQUE,
  id_depto   INT NOT NULL,
  CONSTRAINT fk_usuario_departamento FOREIGN KEY (id_depto)
    REFERENCES departamento(id_depto) ON DELETE RESTRICT
);

-- Relacionamento chefia (departamento 1:1 usuario)
ALTER TABLE departamento
  ADD CONSTRAINT fk_departamento_chefe FOREIGN KEY (id_chefe)
  REFERENCES usuario(id_usuario) ON DELETE SET NULL;

-- Tabela reserva (solicita: usuario 1:N reserva; aloca: espaco 1:N reserva)
CREATE TABLE reserva (
  id_reserva       SERIAL PRIMARY KEY,
  data_hora_inicio TIMESTAMP NOT NULL,
  data_hora_fim    TIMESTAMP NOT NULL,
  status           VARCHAR(20) NOT NULL DEFAULT 'Pendente'
                   CHECK (status IN ('Pendente', 'Aprovada', 'Cancelada')),
  id_usuario       INT NOT NULL,
  id_espaco        INT NOT NULL,
  CONSTRAINT fk_reserva_usuario FOREIGN KEY (id_usuario)
    REFERENCES usuario(id_usuario) ON DELETE RESTRICT,
  CONSTRAINT fk_reserva_espaco FOREIGN KEY (id_espaco)
    REFERENCES espaco(id_espaco) ON DELETE RESTRICT,
  CONSTRAINT chk_reserva_horario CHECK (data_hora_fim > data_hora_inicio)
);

-- Tabela ocorrencia (relata: usuario 1:N; envolve: espaco 1:N)
CREATE TABLE ocorrencia (
  id_ocorrencia      SERIAL PRIMARY KEY,
  descricao_problema TEXT NOT NULL,
  data_registro      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status_resolucao   VARCHAR(30) NOT NULL DEFAULT 'Aberta'
                     CHECK (status_resolucao IN ('Aberta', 'Em Análise', 'Resolvida')),
  id_usuario         INT NOT NULL,
  id_espaco          INT NOT NULL,
  CONSTRAINT fk_ocorrencia_usuario FOREIGN KEY (id_usuario)
    REFERENCES usuario(id_usuario) ON DELETE RESTRICT,
  CONSTRAINT fk_ocorrencia_espaco FOREIGN KEY (id_espaco)
    REFERENCES espaco(id_espaco) ON DELETE RESTRICT
);

-- Tabela evento (entidade fraca de espaco; relacionamento ocorre_em 1:N)
-- carga_horaria e publico_estimado são atributos do relacionamento ocorre_em,
-- migrados para o lado N.
CREATE TABLE evento (
  id_evento        SERIAL PRIMARY KEY,
  nome             VARCHAR(100) NOT NULL,
  descricao        TEXT,
  data_evento      DATE NOT NULL,
  carga_horaria    INT NOT NULL CHECK (carga_horaria > 0),
  publico_estimado INT NOT NULL CHECK (publico_estimado >= 0),
  id_espaco        INT NOT NULL,
  CONSTRAINT fk_evento_espaco FOREIGN KEY (id_espaco)
    REFERENCES espaco(id_espaco) ON DELETE CASCADE
);

-- Tabela equipamento (armazena: espaco 1:N equipamento)
CREATE TABLE equipamento (
  id_equipamento     SERIAL PRIMARY KEY,
  num_patrimonio     VARCHAR(50)  NOT NULL UNIQUE,
  nome               VARCHAR(100) NOT NULL,
  estado_conservacao VARCHAR(30)  NOT NULL
                     CHECK (estado_conservacao IN ('Excelente', 'Bom', 'Necessita Manutenção')),
  id_espaco          INT NOT NULL,
  CONSTRAINT fk_equipamento_espaco FOREIGN KEY (id_espaco)
    REFERENCES espaco(id_espaco) ON DELETE RESTRICT
);

-- Tabela manutencao (passa_por: espaco 1:N manutencao)
CREATE TABLE manutencao (
  id_manutencao   SERIAL PRIMARY KEY,
  tipo_manutencao VARCHAR(50) NOT NULL
                  CHECK (tipo_manutencao IN ('Preventiva', 'Corretiva', 'Limpeza/Higienização')),
  data_execucao   DATE NOT NULL,
  custo_estimado  NUMERIC(10, 2) NOT NULL CHECK (custo_estimado >= 0),
  id_espaco       INT NOT NULL,
  CONSTRAINT fk_manutencao_espaco FOREIGN KEY (id_espaco)
    REFERENCES espaco(id_espaco) ON DELETE RESTRICT
);

-- Índices nas FKs mais consultadas
CREATE INDEX idx_reserva_usuario ON reserva(id_usuario);
CREATE INDEX idx_reserva_espaco  ON reserva(id_espaco);
CREATE INDEX idx_espaco_bloco    ON espaco(id_bloco);
CREATE INDEX idx_usuario_depto   ON usuario(id_depto);

-- =====================================================================
-- BLOCO 2: DML - Povoamento (130 registros por tabela)
-- Cada INSERT usa generate_series(1, 130). As FKs usam (i % N) + 1
-- para criar relações 1:N reais (alguns registros pai ficam sem filhos).
-- =====================================================================

-- Povoamento de campus (130)
INSERT INTO campus (nome, endereco)
SELECT 'Campus ' || (ARRAY['Pici','Benfica','Quixadá','Russas','Sobral'])[(i % 5) + 1] || ' ' || i,
       'Avenida Universitária, nº ' || (i * 10) || ', Ceará'
FROM generate_series(1, 130) AS g(i);

-- Povoamento de bloco (130): distribuídos em 20 campi
INSERT INTO bloco (nome, sigla, id_campus)
SELECT 'Bloco ' || CHR(65 + (i % 26)) || ' - Edifício ' || i,
       'BL-' || LPAD(i::text, 3, '0'),
       (i % 20) + 1
FROM generate_series(1, 130) AS g(i);

-- Povoamento de espaco (130): distribuídos em 40 blocos
INSERT INTO espaco (numero, nome, capacidade, tipo, id_bloco)
SELECT 'Sala ' || (100 + i),
       (ARRAY['Laboratório de Informática','Sala Teórica','Auditório','Sala de Reunião'])[(i % 4) + 1] || ' ' || i,
       30 + (i % 70),
       (ARRAY['Laboratório','Sala de Aula','Auditório','Reunião'])[(i % 4) + 1],
       (i % 40) + 1
FROM generate_series(1, 130) AS g(i);

-- Povoamento de departamento (130): chefe definido depois do povoamento de usuario
INSERT INTO departamento (nome, centro_academico, id_chefe)
SELECT 'Departamento de ' ||
       (ARRAY['Computação','Matemática','Engenharia','Física','Arquitetura',
              'Química','Biologia','Letras','Direito','Administração'])[(i % 10) + 1] || ' ' || i,
       (ARRAY['Centro de Ciências','Centro de Tecnologia','Centro de Humanidades',
              'Centro de Ciências Agrárias','Centro de Ciências da Saúde'])[(i % 5) + 1],
       NULL
FROM generate_series(1, 130) AS g(i);

-- Povoamento de usuario (130): distribuídos em 100 departamentos
INSERT INTO usuario (matricula, nome, email, id_depto)
SELECT 'MAT' || LPAD(i::text, 6, '0'),
       (ARRAY['Ana','Bruno','Carla','Daniel','Elisa','Felipe','Gabriela','Henrique','Isabela','João',
              'Karla','Lucas','Mariana','Nicolas','Olívia','Paulo','Rafaela','Samuel','Tatiane','Victor'])[(i % 20) + 1]
         || ' ' ||
       (ARRAY['Silva','Souza','Oliveira','Santos','Pereira','Lima','Costa','Ribeiro','Almeida',
              'Nascimento','Moreira','Cavalcante'])[(i % 12) + 1],
       'usuario' || i || '@ufc.br',
       (i % 100) + 1
FROM generate_series(1, 130) AS g(i);

-- Definição do chefe de cada departamento (um usuário do próprio departamento)
UPDATE departamento d
SET id_chefe = (SELECT MIN(u.id_usuario) FROM usuario u WHERE u.id_depto = d.id_depto);

-- Povoamento de reserva (130): usuários 1..60 reservam espaços 1..50
INSERT INTO reserva (data_hora_inicio, data_hora_fim, status, id_usuario, id_espaco)
SELECT CURRENT_TIMESTAMP + i * INTERVAL '1 hour',
       CURRENT_TIMESTAMP + (i + 2) * INTERVAL '1 hour',
       (ARRAY['Aprovada','Pendente','Cancelada'])[(i % 3) + 1],
       (i % 60) + 1,
       (i % 50) + 1
FROM generate_series(1, 130) AS g(i);

-- Povoamento de ocorrencia (130)
INSERT INTO ocorrencia (descricao_problema, data_registro, status_resolucao, id_usuario, id_espaco)
SELECT (ARRAY['Projetor sem imagem','Ar-condicionado não resfria','Lâmpadas queimadas',
              'Infiltração no teto','Computador não liga','Cadeiras quebradas',
              'Internet instável','Fechadura da porta com defeito'])[(i % 8) + 1]
         || ' (ocorrência nº ' || i || ')',
       CURRENT_TIMESTAMP - i * INTERVAL '1 day',
       (ARRAY['Resolvida','Em Análise','Aberta'])[(i % 3) + 1],
       (i % 60) + 1,
       (i % 50) + 1
FROM generate_series(1, 130) AS g(i);

-- Povoamento de evento (130): sediados em 60 espaços
INSERT INTO evento (nome, descricao, data_evento, carga_horaria, publico_estimado, id_espaco)
SELECT (ARRAY['Semana de Computação','Palestra sobre Inovação','Workshop de Banco de Dados',
              'Defesa de TCC','Congresso de Pesquisa','Mostra de Projetos',
              'Minicurso de Python','Feira de Estágios'])[(i % 8) + 1] || ' ' || i,
       'Descrição detalhada do evento ' || i || ' sobre inovação e pesquisa.',
       CURRENT_DATE + i,
       (i % 10) + 2,
       20 + (i % 150),
       (i % 60) + 1
FROM generate_series(1, 130) AS g(i);

-- Povoamento de equipamento (130): distribuídos em 80 espaços
INSERT INTO equipamento (num_patrimonio, nome, estado_conservacao, id_espaco)
SELECT 'PATR-' || LPAD(i::text, 6, '0'),
       (ARRAY['Projetor Epson','Ar-Condicionado Split','Computador i7','Lousa Interativa'])[(i % 4) + 1] || ' ' || i,
       (ARRAY['Excelente','Bom','Necessita Manutenção'])[(i % 3) + 1],
       (i % 80) + 1
FROM generate_series(1, 130) AS g(i);

-- Povoamento de manutencao (130): distribuídas em 50 espaços
INSERT INTO manutencao (tipo_manutencao, data_execucao, custo_estimado, id_espaco)
SELECT (ARRAY['Preventiva','Corretiva','Limpeza/Higienização'])[(i % 3) + 1],
       CURRENT_DATE - i,
       150.00 + (i * 12.50),
       (i % 50) + 1
FROM generate_series(1, 130) AS g(i);

-- Conferência: deve retornar 130 em todas as linhas
SELECT 'campus' AS tabela, COUNT(*) FROM campus UNION ALL
SELECT 'bloco', COUNT(*) FROM bloco UNION ALL
SELECT 'espaco', COUNT(*) FROM espaco UNION ALL
SELECT 'departamento', COUNT(*) FROM departamento UNION ALL
SELECT 'usuario', COUNT(*) FROM usuario UNION ALL
SELECT 'reserva', COUNT(*) FROM reserva UNION ALL
SELECT 'ocorrencia', COUNT(*) FROM ocorrencia UNION ALL
SELECT 'evento', COUNT(*) FROM evento UNION ALL
SELECT 'equipamento', COUNT(*) FROM equipamento UNION ALL
SELECT 'manutencao', COUNT(*) FROM manutencao;

-- =====================================================================
-- BLOCO 3: Consultas SQL (8 com JOIN + 4 com subconsulta)
-- =====================================================================

-- Consulta 1 (JOIN): Reservas aprovadas com usuário, espaço e bloco
SELECT r.id_reserva, u.nome AS usuario, e.nome AS espaco, b.nome AS bloco,
       r.data_hora_inicio AS inicio, r.data_hora_fim AS fim
FROM reserva AS r
INNER JOIN usuario AS u ON r.id_usuario = u.id_usuario
INNER JOIN espaco  AS e ON r.id_espaco  = e.id_espaco
INNER JOIN bloco   AS b ON e.id_bloco   = b.id_bloco
WHERE r.status = 'Aprovada'
ORDER BY r.data_hora_inicio;

-- Consulta 2 (JOIN): Equipamentos que necessitam de manutenção e sua localização
SELECT eq.num_patrimonio, eq.nome AS equipamento, e.nome AS espaco,
       b.sigla AS bloco, c.nome AS campus
FROM equipamento AS eq
INNER JOIN espaco AS e ON eq.id_espaco = e.id_espaco
INNER JOIN bloco  AS b ON e.id_bloco   = b.id_bloco
INNER JOIN campus AS c ON b.id_campus  = c.id_campus
WHERE eq.estado_conservacao = 'Necessita Manutenção'
ORDER BY c.nome, b.sigla;

-- Consulta 3 (JOIN): Chefe de cada departamento
SELECT d.nome AS departamento, d.centro_academico, u.nome AS chefe, u.email
FROM departamento AS d
INNER JOIN usuario AS u ON d.id_chefe = u.id_usuario
ORDER BY d.nome;

-- Consulta 4 (JOIN): Ocorrências não resolvidas com usuário, departamento e espaço
SELECT o.id_ocorrencia, o.descricao_problema, o.status_resolucao,
       u.nome AS usuario, d.nome AS departamento, e.nome AS espaco
FROM ocorrencia AS o
INNER JOIN usuario      AS u ON o.id_usuario = u.id_usuario
INNER JOIN departamento AS d ON u.id_depto   = d.id_depto
INNER JOIN espaco       AS e ON o.id_espaco  = e.id_espaco
WHERE o.status_resolucao IN ('Aberta', 'Em Análise')
ORDER BY o.data_registro DESC;

-- Consulta 5 (JOIN): Eventos com espaço, bloco, carga horária e público estimado
SELECT ev.nome AS evento, ev.data_evento, e.nome AS espaco, b.nome AS bloco,
       ev.carga_horaria, ev.publico_estimado
FROM evento AS ev
INNER JOIN espaco AS e ON ev.id_espaco = e.id_espaco
INNER JOIN bloco  AS b ON e.id_bloco   = b.id_bloco
ORDER BY ev.publico_estimado DESC;

-- Consulta 6 (JOIN + HAVING): Custo total de manutenção por tipo de espaço
-- (mantém apenas tipos cujo total supera R$ 30.000)
SELECT e.tipo AS tipo_espaco, COUNT(m.id_manutencao) AS quantidade,
       SUM(m.custo_estimado) AS custo_total, MAX(m.custo_estimado) AS maior_custo
FROM manutencao AS m
INNER JOIN espaco AS e ON m.id_espaco = e.id_espaco
GROUP BY e.tipo
HAVING SUM(m.custo_estimado) > 30000
ORDER BY custo_total DESC;

-- Consulta 7 (LEFT JOIN): Reservas por departamento, incluindo os com 0 reservas
SELECT d.id_depto, d.nome AS departamento, COUNT(r.id_reserva) AS total_reservas
FROM departamento AS d
LEFT JOIN usuario AS u ON u.id_depto   = d.id_depto
LEFT JOIN reserva AS r ON r.id_usuario = u.id_usuario
GROUP BY d.id_depto, d.nome
ORDER BY total_reservas DESC, d.nome;

-- Consulta 8 (JOIN): Os 10 campi com maior custo de manutenção
SELECT c.id_campus, c.nome AS campus,
       COUNT(m.id_manutencao) AS qtd_manutencoes, SUM(m.custo_estimado) AS custo_total
FROM manutencao AS m
INNER JOIN espaco AS e ON m.id_espaco = e.id_espaco
INNER JOIN bloco  AS b ON e.id_bloco  = b.id_bloco
INNER JOIN campus AS c ON b.id_campus = c.id_campus
GROUP BY c.id_campus, c.nome
ORDER BY custo_total DESC
LIMIT 10;

-- Consulta 9 (SUBCONSULTA com IN): Usuários que possuem reserva aprovada
SELECT u.id_usuario, u.nome, u.email
FROM usuario AS u
WHERE u.id_usuario IN (SELECT r.id_usuario FROM reserva AS r WHERE r.status = 'Aprovada')
ORDER BY u.nome;

-- Consulta 10 (SUBCONSULTA com NOT EXISTS): Espaços sem nenhuma reserva aprovada
SELECT e.id_espaco, e.nome, e.tipo, e.capacidade
FROM espaco AS e
WHERE NOT EXISTS (SELECT 1 FROM reserva AS r
                  WHERE r.id_espaco = e.id_espaco AND r.status = 'Aprovada')
ORDER BY e.nome;

-- Consulta 11 (SUBCONSULTA aninhada): Espaços com manutenção acima do custo médio
SELECT e.id_espaco, e.nome, e.tipo
FROM espaco AS e
WHERE e.id_espaco IN (SELECT m.id_espaco FROM manutencao AS m
                      WHERE m.custo_estimado > (SELECT AVG(custo_estimado) FROM manutencao))
ORDER BY e.nome;

-- Consulta 12 (SUBCONSULTA escalar): Eventos com público acima da média geral
SELECT ev.id_evento, ev.nome, ev.data_evento, ev.publico_estimado
FROM evento AS ev
WHERE ev.publico_estimado > (SELECT AVG(publico_estimado) FROM evento)
ORDER BY ev.data_evento;
