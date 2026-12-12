-- Verificar registros duplicados removidos nas tabelas silver

WITH lojas_raw AS (
    SELECT
        ctid,
        shop_id::INTEGER AS shop_id,
        regexp_replace(
            trim(shop_name),
            '[[:space:]]+',
            ' ',
            'g'
        ) AS shop_name
    FROM raw_shops
    WHERE shop_id ~ '^[0-9]+$'
),

lojas_por_id AS (
    SELECT DISTINCT ON (shop_id)
        ctid,
        shop_id,
        shop_name
    FROM lojas_raw
    ORDER BY shop_id, ctid
),

lojas_canonicas AS (
    SELECT DISTINCT ON (shop_name)
        shop_name,
        shop_id AS shop_id_canonico
    FROM lojas_por_id
    ORDER BY shop_name, ctid
),

mapa_lojas AS (
    SELECT
        l.shop_id AS shop_id_original,
        c.shop_id_canonico
    FROM lojas_por_id l
    JOIN lojas_canonicas c
        ON l.shop_name = c.shop_name
),

vendas_validas AS (
    SELECT
        r.ctid,
        to_date(r.date, 'DD.MM.YYYY') AS data_venda,
        m.shop_id_canonico AS shop_id,
        r.item_id::INTEGER AS item_id,
        r.item_price::NUMERIC AS item_price,
        r.item_cnt_day::NUMERIC AS item_cnt_day
    FROM raw_sales r
    JOIN mapa_lojas m
        ON r.shop_id::INTEGER = m.shop_id_original
    WHERE r.date ~ '^[0-9]{2}\.[0-9]{2}\.[0-9]{4}$'
      AND r.date_block_num ~ '^[0-9]+$'
      AND r.date_block_num::INTEGER BETWEEN 0 AND 11
      AND r.shop_id ~ '^[0-9]+$'
      AND r.item_id ~ '^[0-9]+$'
      AND r.item_price ~ '^[+-]?[0-9]+(\.[0-9]+)?$'
      AND r.item_cnt_day ~ '^[+-]?[0-9]+(\.[0-9]+)?$'
      AND r.item_price::NUMERIC >= 0
      AND EXISTS (
          SELECT 1
          FROM silver_items i
          WHERE i.item_id = r.item_id::INTEGER
      )
),

duplicidades AS (
    SELECT
        *,
        COUNT(*) OVER (
            PARTITION BY data_venda, shop_id, item_id
        ) AS quantidade_registros,

        ROW_NUMBER() OVER (
            PARTITION BY data_venda, shop_id, item_id
            ORDER BY ctid
        ) AS ordem_registro

    FROM vendas_validas
)

SELECT
    data_venda,
    shop_id,
    item_id,
    item_price,
    item_cnt_day,
    CASE
        WHEN item_cnt_day < 0 THEN 'Possível devolução'
        ELSE 'Venda/quantidade não negativa'
    END AS tipo_registro,
    ordem_registro,
    quantidade_registros,
    ctid
FROM duplicidades
WHERE quantidade_registros > 1
ORDER BY data_venda, shop_id, item_id, ctid;
