-- Requête 1 (avec filtre) : pays actifs
SELECT *
FROM countries
WHERE is_active = 1;

-- Requête 2 (enrichissement) : référentiel des pays
SELECT *
FROM countries;

-- Requête 3 (enrichissement) : canaux de vente
SELECT channel_code, channel_name, acquisition_cost_gbp
FROM channels;

-- Requête 4 (agrégation) : nombre de pays par région
SELECT region, COUNT(country_name) AS nb_countries
FROM countries
GROUP BY region;