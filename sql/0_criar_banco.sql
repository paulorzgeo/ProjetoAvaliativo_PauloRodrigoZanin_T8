-- =====================================================
-- FASE_0 (CRIAÇÃO DAS TABELAS DO PROJETO)
-- =====================================================

-- TABELAS RAW (Dados originais, sem tipagem ou constraints)

CREATE TABLE IF NOT EXISTS raw_sales (
    date TEXT,
    date_block_num TEXT,
    shop_id TEXT,
    item_id TEXT,
    item_price TEXT,
    item_cnt_day TEXT
);

CREATE TABLE IF NOT EXISTS raw_items (
    item_name TEXT,
    item_id TEXT,
    item_category_id TEXT
);

CREATE TABLE IF NOT EXISTS raw_categories (
    item_category_name TEXT,
    item_category_id TEXT
);

CREATE TABLE IF NOT EXISTS raw_shops (
    shop_name TEXT,
    shop_id TEXT
);

-- TABELAS SILVER (Dados tipados, limpos e relacionados)

CREATE TABLE IF NOT EXISTS silver_shops (
    shop_id INTEGER PRIMARY KEY,
    shop_name VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS silver_categories (
    item_category_id INTEGER PRIMARY KEY,
    item_category_name VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS silver_items (
    item_id INTEGER PRIMARY KEY,
    item_name VARCHAR(255) NOT NULL,
    item_category_id INTEGER NOT NULL,

    CONSTRAINT fk_items_categories
        FOREIGN KEY (item_category_id)
        REFERENCES silver_categories (item_category_id),

    CONSTRAINT chk_item_name
        CHECK (char_length(trim(item_name)) > 0)
);

CREATE TABLE IF NOT EXISTS silver_sales (
    id_venda BIGSERIAL PRIMARY KEY,
    data_venda DATE NOT NULL,
    date_block_num INTEGER NOT NULL,
    shop_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    item_price NUMERIC(12,2) NOT NULL,
    item_cnt_day NUMERIC(10,3) NOT NULL,
    receita_linha NUMERIC(14,2),

    CONSTRAINT fk_sales_shops
        FOREIGN KEY (shop_id)
        REFERENCES silver_shops (shop_id),

    CONSTRAINT fk_sales_items
        FOREIGN KEY (item_id)
        REFERENCES silver_items (item_id),

    CONSTRAINT chk_item_price
        CHECK (item_price >= 0),

    CONSTRAINT uq_sales
        UNIQUE (data_venda, shop_id, item_id)
);
