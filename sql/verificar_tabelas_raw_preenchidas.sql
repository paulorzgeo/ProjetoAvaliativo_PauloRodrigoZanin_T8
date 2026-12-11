-- Verificar se as 4 tabelas "raw" foram preenchidas corretamente

SELECT 'raw_items' AS tabela, COUNT(*) AS registros FROM raw_items
UNION ALL
SELECT 'raw_categories', COUNT(*) FROM raw_categories
UNION ALL
SELECT 'raw_shops', COUNT(*) FROM raw_shops
UNION ALL
SELECT 'raw_sales', COUNT(*) FROM raw_sales;
