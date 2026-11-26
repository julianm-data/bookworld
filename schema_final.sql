-- Base finale : bookworld_final.db
-- Les noms et prénoms des clients ont été exclus (RGPD).

CREATE TABLE sales_by_country (
    country_code TEXT PRIMARY KEY,
    country_name TEXT,
    total_quantity INTEGER,
    total_revenue_gbp REAL,
    total_revenue_eur REAL,
    total_orders INTEGER,
    avg_order_eur REAL
);

CREATE TABLE sales_clean (
    order_id TEXT PRIMARY KEY,
    order_date TEXT,
    book_id TEXT,
    country_code TEXT,
    channel_code TEXT,
    quantity INTEGER,
    discount_rate REAL,
    book_name TEXT,
    price REAL,
    country_name TEXT,
    revenue_gbp REAL,
    revenue_eur REAL,
    FOREIGN KEY (country_code) REFERENCES sales_by_country(country_code)
);