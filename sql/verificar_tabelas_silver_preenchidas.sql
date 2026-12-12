-- Verificar se as 4 tabelas "silver" foram preenchidas corretamente

SELECT 'silver_categories' AS tabela, COUNT(*) AS registros
FROM silver_categories
UNION ALL
SELECT 'silver_shops', COUNT(*)
FROM silver_shops
UNION ALL
SELECT 'silver_items', COUNT(*)
FROM silver_items
UNION ALL
SELECT 'silver_sales', COUNT(*)
FROM silver_sales;
