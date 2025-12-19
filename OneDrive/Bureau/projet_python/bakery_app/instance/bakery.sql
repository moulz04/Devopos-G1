USE bakery_db;

-- Table Bakery
CREATE TABLE bakery (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

-- Table User (Propriétaires et Gestionnaires)
CREATE TABLE user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(128) NOT NULL,
    role VARCHAR(20) DEFAULT 'manager',
    bakery_id INT,
    bakery_id_manager INT,
    FOREIGN KEY (bakery_id) REFERENCES bakery(id),
    FOREIGN KEY (bakery_id_manager) REFERENCES bakery(id)
);

-- Table Agent
CREATE TABLE agent (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    address VARCHAR(200),
    phone VARCHAR(20),
    bakery_id INT NOT NULL,
    FOREIGN KEY (bakery_id) REFERENCES bakery(id)
);

-- Table Expense (Dépenses)
CREATE TABLE expense (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    date DATE DEFAULT CURRENT_DATE,
    bakery_id INT NOT NULL,
    FOREIGN KEY (bakery_id) REFERENCES bakery(id)
);

-- Table Absence
CREATE TABLE absence (
    id INT AUTO_INCREMENT PRIMARY KEY,
    agent_id INT NOT NULL,
    date DATE DEFAULT CURRENT_DATE,
    FOREIGN KEY (agent_id) REFERENCES agent(id)
);

-- Table SalaryAdvance (Avances de Salaire)
CREATE TABLE salary_advance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    agent_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    date DATE DEFAULT CURRENT_DATE,
    bakery_id INT NOT NULL,
    FOREIGN KEY (agent_id) REFERENCES agent(id),
    FOREIGN KEY (bakery_id) REFERENCES bakery(id)
);

-- Table Followup (Suivi des Ventes)
CREATE TABLE followup (
    id INT AUTO_INCREMENT PRIMARY KEY,
    agent_id INT NOT NULL,
    date DATE DEFAULT CURRENT_DATE,
    pain500_matin INT DEFAULT 0,
    pain500_soir INT DEFAULT 0,
    pain1k_matin INT DEFAULT 0,
    pain1k_soir INT DEFAULT 0,
    retour500 INT DEFAULT 0,
    retour1k INT DEFAULT 0,
    ration_source VARCHAR(10) DEFAULT '500',
    ration_amount INT DEFAULT 0,
    prix_unit500 DECIMAL(10,2) DEFAULT 0,
    prix_unit1k DECIMAL(10,2) DEFAULT 0,
    avance DECIMAL(10,2) DEFAULT 0,
    relica DECIMAL(10,2) DEFAULT 0,
    total_vendu500 INT,
    total_vendu1k INT,
    prix_vente_total DECIMAL(10,2),
    bakery_id INT NOT NULL,
    FOREIGN KEY (agent_id) REFERENCES agent(id),
    FOREIGN KEY (bakery_id) REFERENCES bakery(id)
);

-- Table Relica
CREATE TABLE relica (
    id INT AUTO_INCREMENT PRIMARY KEY,
    agent_id INT NOT NULL,
    date DATE DEFAULT CURRENT_DATE,
    amount DECIMAL(10,2) NOT NULL,
    remaining DECIMAL(10,2) DEFAULT 0,
    bakery_id INT NOT NULL,
    FOREIGN KEY (agent_id) REFERENCES agent(id),
    FOREIGN KEY (bakery_id) REFERENCES bakery(id)
);

-- Index pour performances (optionnel)
CREATE INDEX idx_bakery_id ON agent(bakery_id);
CREATE INDEX idx_date ON expense(date);
CREATE INDEX idx_agent_date ON absence(agent_id, date);
CREATE INDEX idx_advance_date ON salary_advance(date);
CREATE INDEX idx_followup_date ON followup(date);
CREATE INDEX idx_rellica_remaining ON relica(remaining);

-- Insertion d'exemple (optionnel, pour test)
-- INSERT INTO bakery (name) VALUES ('Ma Boulangerie Test');
-- Puis adaptez les autres avec l'ID de bakery.