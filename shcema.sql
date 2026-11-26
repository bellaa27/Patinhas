-- =====================================================================
-- Projeto: Patinhas do Bem — Resgate de Cães de Rua
-- Desafio Tech Solutions 2026 — 3º A
-- Banco: MySQL
-- =====================================================================

CREATE DATABASE IF NOT EXISTS patinhas
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE patinhas;

-- ---------------------------------------------------------------------
-- Tabela: caes
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS caes (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    nome          VARCHAR(100) NOT NULL,
    raca          VARCHAR(80),
    porte         ENUM('Pequeno','Médio','Grande'),
    idade         ENUM('Filhote','Adulto','Idoso'),
    sexo          ENUM('Macho','Fêmea'),
    status        ENUM('Disponível','Em tratamento','Adotado')
                  NOT NULL DEFAULT 'Disponível',
    data_resgate  DATE NOT NULL,
    observacoes   TEXT
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Tabela: adotantes (relacionada com caes)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS adotantes (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    nome         VARCHAR(100) NOT NULL,
    telefone     VARCHAR(20)  NOT NULL,
    email        VARCHAR(120),
    cidade       VARCHAR(80),
    cao_id       INT,
    data_adocao  DATE,
    CONSTRAINT fk_adotante_cao
        FOREIGN KEY (cao_id) REFERENCES caes(id)
        ON DELETE SET NULL
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Tabela: denuncias
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS denuncias (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    nome_denun   VARCHAR(100) NOT NULL,
    telefone     VARCHAR(20)  NOT NULL,
    local        VARCHAR(200) NOT NULL,
    situacao     VARCHAR(60)  NOT NULL,
    descricao    TEXT NOT NULL,
    data_denun   DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Dados de exemplo (opcional, mas ajuda na demo)
-- ---------------------------------------------------------------------
INSERT INTO caes (nome, raca, porte, idade, sexo, status, data_resgate, observacoes)
VALUES
('Mel',   'SRD',      'Pequeno', 'Filhote', 'Fêmea', 'Disponível',     '2026-01-10', 'Dócil e brincalhona'),
('Thor',  'Pastor',   'Grande',  'Adulto',  'Macho', 'Disponível',     '2026-01-15', 'Protetor'),
('Luna',  'SRD',      'Médio',   'Adulto',  'Fêmea', 'Em tratamento',  '2026-02-02', 'Em recuperação'),
('Bob',   'Beagle',   'Médio',   'Filhote', 'Macho', 'Disponível',     '2026-02-10', 'Muito ativo'),
('Nina',  'Poodle',   'Pequeno', 'Idoso',   'Fêmea', 'Adotado',        '2026-02-20', 'Adotada pela família Silva');