-- =============================================================
-- DemandIQ Seed: Master Data
-- Tenant, Users, Products, Outlets, Competitors, Demand Snapshots,
-- Gap Alerts, AI Insights, Action Tasks, Sales Transactions
-- =============================================================

USE demandiq;

-- =============================================================
-- TENANT
-- =============================================================

INSERT IGNORE INTO tenants (id, name, slug, plan, is_active) VALUES
('t-001', 'DemandIQ Demo', 'demandiq-demo', 'enterprise', TRUE);

-- =============================================================
-- USERS
-- password_hash = bcrypt("password", rounds=12)
-- =============================================================

INSERT IGNORE INTO users (id, email, username, password_hash, role, tenant_id, is_active) VALUES
('u-001', 'admin@demandiq.ai',   'admin',       '$2b$12$3FMCZDWL8sttf4ZfzSLNzO1mRaairAGlV4HABPvibu.xfs.8CU2Ry', 'admin',       't-001', TRUE),
('u-002', 'analyst@demandiq.ai', 'analyst',     '$2b$12$3FMCZDWL8sttf4ZfzSLNzO1mRaairAGlV4HABPvibu.xfs.8CU2Ry', 'analyst',     't-001', TRUE),
('u-003', 'field@demandiq.ai',   'field_agent', '$2b$12$3FMCZDWL8sttf4ZfzSLNzO1mRaairAGlV4HABPvibu.xfs.8CU2Ry', 'field_agent', 't-001', TRUE);

-- =============================================================
-- PRODUCTS — 33 FMCG SKUs across all categories
-- =============================================================

INSERT IGNORE INTO products (id, name, brand, sku, category, sub_category, unit, price, mrp) VALUES
-- Beverages
('p-001', 'Thums Up 600ml',            'Coca-Cola',     'BEVG-TU-600',    'beverages',    'Carbonated',   'bottle',  35.00,  40.00),
('p-002', 'Sprite 600ml',              'Coca-Cola',     'BEVG-SP-600',    'beverages',    'Carbonated',   'bottle',  35.00,  40.00),
('p-003', 'Pepsi 600ml',               'PepsiCo',       'BEVG-PE-600',    'beverages',    'Carbonated',   'bottle',  35.00,  40.00),
('p-004', 'Real Mango Juice 1L',       'Dabur',         'BEVG-RM-1L',     'beverages',    'Juice',        'pack',    80.00,  95.00),
('p-005', 'Tropicana Orange 1L',       'PepsiCo',       'BEVG-TR-1L',     'beverages',    'Juice',        'pack',    85.00, 100.00),
('p-006', 'Red Bull 250ml',            'Red Bull',      'BEVG-RB-250',    'beverages',    'Energy',       'can',    115.00, 125.00),
-- Snacks
('p-007', 'Lay''s Classic 26g',        'PepsiCo',       'SNCK-LA-26',     'snacks',       'Chips',        'pack',    10.00,  10.00),
('p-008', 'Kurkure Masala 90g',        'PepsiCo',       'SNCK-KU-90',     'snacks',       'Chips',        'pack',    18.00,  20.00),
('p-009', 'Bingo Mad Angles 75g',      'ITC',           'SNCK-BI-75',     'snacks',       'Chips',        'pack',    18.00,  20.00),
('p-010', 'Haldiram''s Aloo Bhujia 200g','Haldiram',    'SNCK-HA-200',    'snacks',       'Namkeen',      'pack',    68.00,  75.00),
('p-011', 'Parle-G Biscuits 800g',     'Parle',         'SNCK-PG-800',    'snacks',       'Biscuit',      'pack',    40.00,  45.00),
('p-012', 'Britannia Good Day 200g',   'Britannia',     'SNCK-GD-200',    'snacks',       'Biscuit',      'pack',    28.00,  32.00),
-- Dairy
('p-013', 'Amul Milk 1L Toned',        'Amul',          'DARY-AM-1L',     'dairy',        'Milk',         'pack',    54.00,  58.00),
('p-014', 'Amul Butter 500g',          'Amul',          'DARY-AB-500',    'dairy',        'Butter',       'pack',   230.00, 250.00),
('p-015', 'Mother Dairy Curd 400g',    'Mother Dairy',  'DARY-MD-400',    'dairy',        'Curd',         'pack',    36.00,  40.00),
('p-016', 'Nestle KitKat 4-finger',    'Nestle',        'CNFY-KK-4F',     'confectionery','Chocolate',    'piece',   45.00,  50.00),
-- Personal Care
('p-017', 'Dove Soap 100g',            'Hindustan Unilever','PCAR-DV-100',  'personal_care','Soap',         'bar',    52.00,  60.00),
('p-018', 'Pantene Shampoo 340ml',     'P&G',           'PCAR-PA-340',    'personal_care','Shampoo',      'bottle', 205.00, 230.00),
('p-019', 'Colgate Strong Teeth 200g', 'Colgate',       'PCAR-CS-200',    'personal_care','Toothpaste',   'tube',    68.00,  75.00),
('p-020', 'Dettol Soap 75g',           'Reckitt',       'PCAR-DE-75',     'personal_care','Soap',         'bar',    34.00,  38.00),
('p-021', 'Nivea Body Lotion 400ml',   'Nivea',         'PCAR-NV-400',    'personal_care','Lotion',       'bottle', 198.00, 220.00),
-- Home Care
('p-022', 'Ariel Matic 1kg',           'P&G',           'HCAR-AR-1KG',    'home_care',    'Detergent',    'pack',   155.00, 175.00),
('p-023', 'Surf Excel Easy Wash 1kg',  'HUL',           'HCAR-SE-1KG',    'home_care',    'Detergent',    'pack',   148.00, 165.00),
('p-024', 'Harpic Power Plus 500ml',   'Reckitt',       'HCAR-HP-500',    'home_care',    'Cleaner',      'bottle', 108.00, 120.00),
('p-025', 'Dettol Antiseptic 500ml',   'Reckitt',       'HCAR-DA-500',    'home_care',    'Antiseptic',   'bottle', 180.00, 200.00),
-- Staples
('p-026', 'Fortune Soya Refined Oil 1L','Adani',        'STPL-FO-1L',     'staples',      'Oil',          'bottle', 138.00, 155.00),
('p-027', 'India Gate Basmati Rice 5kg','KRBL',         'STPL-IG-5KG',    'staples',      'Rice',         'bag',   545.00, 600.00),
('p-028', 'Aashirvaad Atta 5kg',       'ITC',           'STPL-AA-5KG',    'staples',      'Flour',        'bag',   185.00, 210.00),
('p-029', 'MDH Garam Masala 100g',     'MDH',           'STPL-MD-100',    'staples',      'Spices',       'pack',    58.00,  65.00),
-- Frozen & Bakery
('p-030', 'McCain Smiles 400g',        'McCain',        'FRZN-MC-400',    'frozen',       'Potato',       'pack',   108.00, 120.00),
('p-031', 'Amul Ice Cream Butterscotch 1L','Amul',      'FRZN-AI-1L',     'frozen',       'Ice Cream',    'pack',   198.00, 220.00),
('p-032', 'Britannia Bread 400g',      'Britannia',     'BKRY-BB-400',    'bakery',       'Bread',        'loaf',    38.00,  42.00),
('p-033', 'Harvest Gold Bread 400g',   'Harvest Gold',  'BKRY-HG-400',    'bakery',       'Bread',        'loaf',    35.00,  40.00);

-- =============================================================
-- OUTLETS — across key districts (general_trade heavy)
-- =============================================================

INSERT IGNORE INTO outlets (id, name, region_id, tenant_id, outlet_type, address, is_active, monthly_footfall, shelf_space_sqft) VALUES
-- Bengaluru outlets
('o-001', 'Majestic Provision Store',      'gr-ka-blr', 't-001', 'general_trade',  'Majestic, Bengaluru',           TRUE, 3200, 800.0),
('o-002', 'Indiranagar Supermart',         'gr-ka-blr', 't-001', 'modern_trade',   'Indiranagar, Bengaluru',        TRUE, 8500, 2400.0),
('o-003', 'Electronic City Kirana',        'gr-ka-blr', 't-001', 'general_trade',  'Electronic City, Bengaluru',    TRUE, 2100, 500.0),
('o-004', 'Koramangala Daily Needs',       'gr-ka-blr', 't-001', 'modern_trade',   'Koramangala, Bengaluru',        TRUE, 6200, 1800.0),
-- Mumbai outlets
('o-005', 'Dadar Central Provisions',      'gr-mh-mum', 't-001', 'general_trade',  'Dadar, Mumbai',                 TRUE, 4100, 700.0),
('o-006', 'Andheri Hyperstore',            'gr-mh-mum', 't-001', 'modern_trade',   'Andheri West, Mumbai',          TRUE, 9800, 3200.0),
('o-007', 'Dharavi Community Store',       'gr-mh-mum', 't-001', 'general_trade',  'Dharavi, Mumbai',               TRUE, 1800, 350.0),
('o-008', 'Bandra Quick Shop',             'gr-mh-mum', 't-001', 'quick_commerce', 'Bandra, Mumbai',                TRUE, 5400, 0.0),
-- Chennai outlets
('o-009', 'T.Nagar Grocery World',         'gr-tn-chn', 't-001', 'modern_trade',   'T.Nagar, Chennai',              TRUE, 7200, 2100.0),
('o-010', 'Adyar Provisions',              'gr-tn-chn', 't-001', 'general_trade',  'Adyar, Chennai',                TRUE, 2800, 650.0),
-- Delhi outlets
('o-011', 'Connaught Place Retail Hub',    'gr-dl-cen', 't-001', 'modern_trade',   'Connaught Place, Delhi',        TRUE, 11200, 3800.0),
('o-012', 'Lajpat Nagar Daily Store',      'gr-dl-sth', 't-001', 'general_trade',  'Lajpat Nagar, Delhi',           TRUE, 3500, 900.0),
-- Hyderabad outlets
('o-013', 'Hitech City Superstore',        'gr-ts-hyd', 't-001', 'modern_trade',   'Hitech City, Hyderabad',        TRUE, 8900, 2600.0),
('o-014', 'Old City Kirana',               'gr-ts-hyd', 't-001', 'general_trade',  'Charminar, Hyderabad',          TRUE, 2400, 480.0),
-- Lucknow outlets
('o-015', 'Hazratganj Bazaar',             'gr-up-lko', 't-001', 'general_trade',  'Hazratganj, Lucknow',           TRUE, 3100, 720.0),
('o-016', 'Alambagh Modern Mart',          'gr-up-lko', 't-001', 'modern_trade',   'Alambagh, Lucknow',             TRUE, 5200, 1400.0);

-- =============================================================
-- COMPETITORS — 13 records across beverage, snacks, personal care
-- =============================================================

INSERT IGNORE INTO competitors (id, name, brand, category, product_id, region_id, market_share_pct, avg_price, distribution_score, ecommerce_rating, ecommerce_reviews_count, quick_commerce_available, stock_availability_pct, data_source) VALUES
-- Beverage competitors
('c-001', 'Coca-Cola Thums Up 600ml',     'Coca-Cola',  'beverages',    'p-001', NULL,        28.500,  40.00, 0.920, 4.3, 12400, TRUE,  95.00, 'ecommerce'),
('c-002', 'PepsiCo Pepsi 600ml',          'PepsiCo',    'beverages',    'p-003', NULL,        22.300,  40.00, 0.880, 4.1, 9800,  TRUE,  92.00, 'ecommerce'),
('c-003', 'Parle Agro Frooti 600ml',      'Parle Agro', 'beverages',    NULL,    NULL,        15.200,  38.00, 0.750, 4.0, 6500,  FALSE, 78.00, 'field_survey'),
('c-004', 'Red Bull Energy 250ml',        'Red Bull',   'beverages',    'p-006', 'gr-ka-blr', 8.400,  125.00, 0.650, 4.6, 4200,  TRUE,  85.00, 'ecommerce'),
-- Snack competitors
('c-005', 'PepsiCo Lay''s 26g',           'PepsiCo',    'snacks',       'p-007', NULL,        31.800,  10.00, 0.950, 4.4, 18600, TRUE,  97.00, 'ecommerce'),
('c-006', 'ITC Bingo 75g',               'ITC',        'snacks',       'p-009', NULL,        18.600,  20.00, 0.820, 4.2, 8900,  TRUE,  90.00, 'quick_commerce'),
('c-007', 'Haldiram''s Bhujia 400g',      'Haldiram',   'snacks',       'p-010', NULL,        24.100,  140.00,0.780, 4.5, 14200, TRUE,  88.00, 'ecommerce'),
-- Dairy competitors
('c-008', 'Amul Milk 1L',                 'Amul',       'dairy',        'p-013', NULL,        45.200,  58.00, 0.960, 4.7, 22000, TRUE,  99.00, 'distributor'),
('c-009', 'Mother Dairy Milk 1L',         'Mother Dairy','dairy',       NULL,    'gr-dl-sth', 28.800,  56.00, 0.870, 4.5, 11000, TRUE,  95.00, 'distributor'),
-- Personal care competitors
('c-010', 'HUL Dove Soap 100g',           'HUL',        'personal_care','p-017', NULL,        19.500,  60.00, 0.900, 4.3, 16400, TRUE,  93.00, 'ecommerce'),
('c-011', 'Colgate Strong Teeth 200g',    'Colgate',    'personal_care','p-019', NULL,        35.200,  75.00, 0.940, 4.5, 21000, TRUE,  96.00, 'ecommerce'),
-- Staple competitors
('c-012', 'Fortune Refined Oil 1L',       'Adani',      'staples',      'p-026', NULL,        22.400, 155.00, 0.850, 4.2, 9800,  TRUE,  91.00, 'ecommerce'),
('c-013', 'Aashirvaad Atta 5kg',          'ITC',        'staples',      'p-028', NULL,        30.600, 210.00, 0.880, 4.4, 18200, TRUE,  94.00, 'ecommerce');

-- =============================================================
-- DEMAND SNAPSHOTS — last 7 days for key regions + products
-- Uses NOW() - interval to be always-current
-- =============================================================

INSERT IGNORE INTO demand_snapshots
    (id, region_id, product_id, date, base_demand, weather_factor, season_factor, promo_factor, competitor_factor, adjusted_demand, actual_sales, coverage_score, gap_score, opportunity_value)
VALUES
-- Bengaluru — Beverages (7 days)
('ds-001', 'gr-ka-blr', 'p-001', DATE(NOW() - INTERVAL 6 DAY), 18500, 1.080, 1.150, 1.050, 0.920, 24185.1, 19800, 0.68, 0.42, 214650),
('ds-002', 'gr-ka-blr', 'p-001', DATE(NOW() - INTERVAL 5 DAY), 18500, 1.080, 1.150, 1.050, 0.920, 24185.1, 20100, 0.68, 0.41, 205620),
('ds-003', 'gr-ka-blr', 'p-001', DATE(NOW() - INTERVAL 4 DAY), 18500, 1.090, 1.150, 1.050, 0.920, 24393.9, 18900, 0.68, 0.44, 277380),
('ds-004', 'gr-ka-blr', 'p-001', DATE(NOW() - INTERVAL 3 DAY), 18500, 1.095, 1.150, 1.050, 0.920, 24497.3, 21200, 0.68, 0.38, 166530),
('ds-005', 'gr-ka-blr', 'p-001', DATE(NOW() - INTERVAL 2 DAY), 18500, 1.100, 1.150, 1.050, 0.920, 24600.8, 19500, 0.68, 0.43, 255080),
('ds-006', 'gr-ka-blr', 'p-001', DATE(NOW() - INTERVAL 1 DAY), 18500, 1.105, 1.150, 1.050, 0.920, 24704.2, 20800, 0.68, 0.40, 190840),
('ds-007', 'gr-ka-blr', 'p-001', DATE(NOW()),                  18500, 1.110, 1.150, 1.050, 0.920, 24807.7, 21600, 0.68, 0.36, 130770),
-- Mumbai — Snacks (7 days)
('ds-008', 'gr-mh-mum', 'p-007', DATE(NOW() - INTERVAL 6 DAY), 25000, 1.020, 1.050, 1.000, 0.880, 23562.0, 18900, 0.72, 0.38, 229620),
('ds-009', 'gr-mh-mum', 'p-007', DATE(NOW() - INTERVAL 5 DAY), 25000, 1.020, 1.050, 1.000, 0.880, 23562.0, 19400, 0.72, 0.37, 209580),
('ds-010', 'gr-mh-mum', 'p-007', DATE(NOW() - INTERVAL 4 DAY), 25000, 1.025, 1.050, 1.000, 0.880, 23680.1, 17800, 0.72, 0.41, 293610),
('ds-011', 'gr-mh-mum', 'p-007', DATE(NOW() - INTERVAL 3 DAY), 25000, 1.025, 1.050, 1.000, 0.880, 23680.1, 20200, 0.72, 0.34, 174010),
('ds-012', 'gr-mh-mum', 'p-007', DATE(NOW() - INTERVAL 2 DAY), 25000, 1.030, 1.050, 1.000, 0.880, 23798.3, 19800, 0.72, 0.35, 179830),
('ds-013', 'gr-mh-mum', 'p-007', DATE(NOW() - INTERVAL 1 DAY), 25000, 1.030, 1.050, 1.000, 0.880, 23798.3, 20600, 0.72, 0.32, 143830),
('ds-014', 'gr-mh-mum', 'p-007', DATE(NOW()),                  25000, 1.035, 1.050, 1.000, 0.880, 23916.4, 21400, 0.72, 0.30, 115640),
-- Delhi — Staples (7 days)
('ds-015', 'gr-dl-sth', 'p-028', DATE(NOW() - INTERVAL 6 DAY), 32000, 0.980, 0.950, 1.020, 0.960, 29160.0, 24500, 0.58, 0.44, 965000),
('ds-016', 'gr-dl-sth', 'p-028', DATE(NOW() - INTERVAL 5 DAY), 32000, 0.980, 0.950, 1.020, 0.960, 29160.0, 25100, 0.58, 0.43, 840000),
('ds-017', 'gr-dl-sth', 'p-028', DATE(NOW() - INTERVAL 4 DAY), 32000, 0.975, 0.950, 1.020, 0.960, 29038.8, 23900, 0.58, 0.45, 1076880),
('ds-018', 'gr-dl-sth', 'p-028', DATE(NOW() - INTERVAL 3 DAY), 32000, 0.975, 0.950, 1.020, 0.960, 29038.8, 25800, 0.58, 0.40, 651880),
('ds-019', 'gr-dl-sth', 'p-028', DATE(NOW() - INTERVAL 2 DAY), 32000, 0.970, 0.950, 1.020, 0.960, 28917.6, 24200, 0.58, 0.46, 1171760),
('ds-020', 'gr-dl-sth', 'p-028', DATE(NOW() - INTERVAL 1 DAY), 32000, 0.970, 0.950, 1.020, 0.960, 28917.6, 26100, 0.58, 0.38, 538760),
('ds-021', 'gr-dl-sth', 'p-028', DATE(NOW()),                  32000, 0.965, 0.950, 1.020, 0.960, 28796.4, 25600, 0.58, 0.40, 651640),
-- Chennai — Dairy (7 days)
('ds-022', 'gr-tn-chn', 'p-013', DATE(NOW() - INTERVAL 6 DAY), 21000, 1.050, 1.000, 1.000, 0.940, 20727.0, 17200, 0.62, 0.41, 310000),
('ds-023', 'gr-tn-chn', 'p-013', DATE(NOW() - INTERVAL 5 DAY), 21000, 1.050, 1.000, 1.000, 0.940, 20727.0, 17800, 0.62, 0.39, 262700),
('ds-024', 'gr-tn-chn', 'p-013', DATE(NOW() - INTERVAL 4 DAY), 21000, 1.055, 1.000, 1.000, 0.940, 20825.7, 16900, 0.62, 0.43, 369570),
('ds-025', 'gr-tn-chn', 'p-013', DATE(NOW() - INTERVAL 3 DAY), 21000, 1.055, 1.000, 1.000, 0.940, 20825.7, 18200, 0.62, 0.37, 219570),
('ds-026', 'gr-tn-chn', 'p-013', DATE(NOW() - INTERVAL 2 DAY), 21000, 1.060, 1.000, 1.000, 0.940, 20924.4, 17500, 0.62, 0.40, 299440),
('ds-027', 'gr-tn-chn', 'p-013', DATE(NOW() - INTERVAL 1 DAY), 21000, 1.060, 1.000, 1.000, 0.940, 20924.4, 18500, 0.62, 0.36, 209440),
('ds-028', 'gr-tn-chn', 'p-013', DATE(NOW()),                  21000, 1.065, 1.000, 1.000, 0.940, 21023.1, 18800, 0.62, 0.35, 189310),
-- Hyderabad — Personal Care (7 days)
('ds-029', 'gr-ts-hyd', 'p-017', DATE(NOW() - INTERVAL 6 DAY), 15000, 1.070, 1.050, 1.100, 0.880, 18290.3, 13200, 0.55, 0.48, 626180),
('ds-030', 'gr-ts-hyd', 'p-017', DATE(NOW() - INTERVAL 5 DAY), 15000, 1.070, 1.050, 1.100, 0.880, 18290.3, 13800, 0.55, 0.46, 566180),
('ds-031', 'gr-ts-hyd', 'p-017', DATE(NOW() - INTERVAL 4 DAY), 15000, 1.075, 1.050, 1.100, 0.880, 18375.8, 12900, 0.55, 0.50, 712580),
('ds-032', 'gr-ts-hyd', 'p-017', DATE(NOW() - INTERVAL 3 DAY), 15000, 1.075, 1.050, 1.100, 0.880, 18375.8, 14100, 0.55, 0.44, 481580),
('ds-033', 'gr-ts-hyd', 'p-017', DATE(NOW() - INTERVAL 2 DAY), 15000, 1.080, 1.050, 1.100, 0.880, 18461.3, 13600, 0.55, 0.47, 596130),
('ds-034', 'gr-ts-hyd', 'p-017', DATE(NOW() - INTERVAL 1 DAY), 15000, 1.080, 1.050, 1.100, 0.880, 18461.3, 14500, 0.55, 0.43, 406130),
('ds-035', 'gr-ts-hyd', 'p-017', DATE(NOW()),                  15000, 1.085, 1.050, 1.100, 0.880, 18546.8, 15200, 0.55, 0.40, 334680),
-- Lucknow — Snacks (7 days)
('ds-036', 'gr-up-lko', 'p-010', DATE(NOW() - INTERVAL 6 DAY), 8500,  0.990, 0.980, 1.000, 0.860, 7141.6,  4800, 0.38, 0.62, 1702160),
('ds-037', 'gr-up-lko', 'p-010', DATE(NOW() - INTERVAL 5 DAY), 8500,  0.990, 0.980, 1.000, 0.860, 7141.6,  5100, 0.38, 0.60, 1532160),
('ds-038', 'gr-up-lko', 'p-010', DATE(NOW() - INTERVAL 4 DAY), 8500,  0.995, 0.980, 1.000, 0.860, 7177.8,  4600, 0.38, 0.63, 1794780),
('ds-039', 'gr-up-lko', 'p-010', DATE(NOW() - INTERVAL 3 DAY), 8500,  0.995, 0.980, 1.000, 0.860, 7177.8,  5200, 0.38, 0.59, 1397780),
('ds-040', 'gr-up-lko', 'p-010', DATE(NOW() - INTERVAL 2 DAY), 8500,  1.000, 0.980, 1.000, 0.860, 7214.0,  4900, 0.38, 0.61, 1604000),
('ds-041', 'gr-up-lko', 'p-010', DATE(NOW() - INTERVAL 1 DAY), 8500,  1.000, 0.980, 1.000, 0.860, 7214.0,  5300, 0.38, 0.58, 1334000),
('ds-042', 'gr-up-lko', 'p-010', DATE(NOW()),                  8500,  1.005, 0.980, 1.000, 0.860, 7250.2,  5500, 0.38, 0.57, 1250200);

-- =============================================================
-- SALES TRANSACTIONS — last 7 days matching demand snapshots
-- =============================================================

INSERT IGNORE INTO sales_transactions (id, product_id, region_id, tenant_id, date, quantity, revenue, channel) VALUES
-- Bengaluru — Beverages
('st-001', 'p-001', 'gr-ka-blr', 't-001', DATE(NOW() - INTERVAL 6 DAY), 495, 17325.00, 'modern_trade'),
('st-002', 'p-001', 'gr-ka-blr', 't-001', DATE(NOW() - INTERVAL 5 DAY), 503, 17605.00, 'modern_trade'),
('st-003', 'p-001', 'gr-ka-blr', 't-001', DATE(NOW() - INTERVAL 4 DAY), 473, 16555.00, 'general_trade'),
('st-004', 'p-001', 'gr-ka-blr', 't-001', DATE(NOW() - INTERVAL 3 DAY), 530, 18550.00, 'modern_trade'),
('st-005', 'p-001', 'gr-ka-blr', 't-001', DATE(NOW() - INTERVAL 2 DAY), 488, 17080.00, 'general_trade'),
('st-006', 'p-001', 'gr-ka-blr', 't-001', DATE(NOW() - INTERVAL 1 DAY), 520, 18200.00, 'modern_trade'),
('st-007', 'p-001', 'gr-ka-blr', 't-001', DATE(NOW()),                  540, 18900.00, 'general_trade'),
-- Mumbai — Snacks
('st-008', 'p-007', 'gr-mh-mum', 't-001', DATE(NOW() - INTERVAL 6 DAY), 1890, 18900.00, 'general_trade'),
('st-009', 'p-007', 'gr-mh-mum', 't-001', DATE(NOW() - INTERVAL 5 DAY), 1940, 19400.00, 'general_trade'),
('st-010', 'p-007', 'gr-mh-mum', 't-001', DATE(NOW() - INTERVAL 4 DAY), 1780, 17800.00, 'general_trade'),
('st-011', 'p-007', 'gr-mh-mum', 't-001', DATE(NOW() - INTERVAL 3 DAY), 2020, 20200.00, 'modern_trade'),
('st-012', 'p-007', 'gr-mh-mum', 't-001', DATE(NOW() - INTERVAL 2 DAY), 1980, 19800.00, 'general_trade'),
('st-013', 'p-007', 'gr-mh-mum', 't-001', DATE(NOW() - INTERVAL 1 DAY), 2060, 20600.00, 'modern_trade'),
('st-014', 'p-007', 'gr-mh-mum', 't-001', DATE(NOW()),                  2140, 21400.00, 'general_trade'),
-- Delhi — Staples
('st-015', 'p-028', 'gr-dl-sth', 't-001', DATE(NOW() - INTERVAL 6 DAY), 4900, 901500.00, 'modern_trade'),
('st-016', 'p-028', 'gr-dl-sth', 't-001', DATE(NOW() - INTERVAL 5 DAY), 5020, 923680.00, 'modern_trade'),
('st-017', 'p-028', 'gr-dl-sth', 't-001', DATE(NOW() - INTERVAL 4 DAY), 4780, 879720.00, 'general_trade'),
('st-018', 'p-028', 'gr-dl-sth', 't-001', DATE(NOW() - INTERVAL 3 DAY), 5160, 949440.00, 'modern_trade'),
('st-019', 'p-028', 'gr-dl-sth', 't-001', DATE(NOW() - INTERVAL 2 DAY), 4840, 890560.00, 'general_trade'),
('st-020', 'p-028', 'gr-dl-sth', 't-001', DATE(NOW() - INTERVAL 1 DAY), 5220, 960480.00, 'modern_trade'),
('st-021', 'p-028', 'gr-dl-sth', 't-001', DATE(NOW()),                  5120, 941600.00, 'general_trade'),
-- Chennai — Dairy
('st-022', 'p-013', 'gr-tn-chn', 't-001', DATE(NOW() - INTERVAL 6 DAY), 3150, 170100.00, 'general_trade'),
('st-023', 'p-013', 'gr-tn-chn', 't-001', DATE(NOW() - INTERVAL 5 DAY), 3260, 176040.00, 'modern_trade'),
('st-024', 'p-013', 'gr-tn-chn', 't-001', DATE(NOW() - INTERVAL 4 DAY), 3095, 167130.00, 'general_trade'),
('st-025', 'p-013', 'gr-tn-chn', 't-001', DATE(NOW() - INTERVAL 3 DAY), 3335, 180090.00, 'modern_trade'),
('st-026', 'p-013', 'gr-tn-chn', 't-001', DATE(NOW() - INTERVAL 2 DAY), 3205, 173070.00, 'general_trade'),
('st-027', 'p-013', 'gr-tn-chn', 't-001', DATE(NOW() - INTERVAL 1 DAY), 3390, 183060.00, 'modern_trade'),
('st-028', 'p-013', 'gr-tn-chn', 't-001', DATE(NOW()),                  3445, 186030.00, 'general_trade'),
-- Hyderabad — Personal Care
('st-029', 'p-017', 'gr-ts-hyd', 't-001', DATE(NOW() - INTERVAL 6 DAY), 2200, 114400.00, 'general_trade'),
('st-030', 'p-017', 'gr-ts-hyd', 't-001', DATE(NOW() - INTERVAL 5 DAY), 2300, 119600.00, 'general_trade'),
('st-031', 'p-017', 'gr-ts-hyd', 't-001', DATE(NOW() - INTERVAL 4 DAY), 2150, 111800.00, 'general_trade'),
('st-032', 'p-017', 'gr-ts-hyd', 't-001', DATE(NOW() - INTERVAL 3 DAY), 2350, 122200.00, 'modern_trade'),
('st-033', 'p-017', 'gr-ts-hyd', 't-001', DATE(NOW() - INTERVAL 2 DAY), 2267, 117884.00, 'general_trade'),
('st-034', 'p-017', 'gr-ts-hyd', 't-001', DATE(NOW() - INTERVAL 1 DAY), 2417, 125684.00, 'modern_trade'),
('st-035', 'p-017', 'gr-ts-hyd', 't-001', DATE(NOW()),                  2533, 131716.00, 'general_trade'),
-- Lucknow — Namkeen Snacks
('st-036', 'p-010', 'gr-up-lko', 't-001', DATE(NOW() - INTERVAL 6 DAY),  640, 43200.00, 'general_trade'),
('st-037', 'p-010', 'gr-up-lko', 't-001', DATE(NOW() - INTERVAL 5 DAY),  680, 45900.00, 'general_trade'),
('st-038', 'p-010', 'gr-up-lko', 't-001', DATE(NOW() - INTERVAL 4 DAY),  613, 41378.00, 'general_trade'),
('st-039', 'p-010', 'gr-up-lko', 't-001', DATE(NOW() - INTERVAL 3 DAY),  693, 46778.00, 'general_trade'),
('st-040', 'p-010', 'gr-up-lko', 't-001', DATE(NOW() - INTERVAL 2 DAY),  653, 44078.00, 'general_trade'),
('st-041', 'p-010', 'gr-up-lko', 't-001', DATE(NOW() - INTERVAL 1 DAY),  707, 47723.00, 'general_trade'),
('st-042', 'p-010', 'gr-up-lko', 't-001', DATE(NOW()),                   733, 49478.00, 'general_trade');

-- =============================================================
-- GAP ALERTS — 8 actionable gaps across regions
-- =============================================================

INSERT IGNORE INTO gap_alerts (id, region_id, product_id, gap_type, severity, title, description, expected_demand, actual_value, gap_pct, opportunity_value, is_resolved) VALUES
('ga-001', 'gr-up-lko', 'p-010', 'coverage_gap',    'critical', 'Critical Coverage Gap: Haldiram''s Bhujia in Lucknow',
 'Only 38% of outlets stocking product vs 65% benchmark. Tier-3 city with high demand for namkeen.',
 7214.0, 2742.0, 61.98, 14500000.00, FALSE),

('ga-002', 'gr-ts-hyd', 'p-017', 'demand_gap',      'high',     'High Demand Gap: Dove Soap in Hyderabad',
 'Estimated demand exceeds actual sales by 47%. Premium soap segment growing at 18% YoY in Telangana.',
 18461.3, 9785.0, 46.98, 6261800.00, FALSE),

('ga-003', 'gr-dl-sth', 'p-028', 'demand_gap',      'high',     'Significant Demand Gap: Aashirvaad Atta in Delhi',
 'Delhi''s large household staple demand is 44% unmet. Competitor Pillsbury has 28% share in modern trade.',
 29038.8, 16242.0, 44.06, 9650000.00, FALSE),

('ga-004', 'gr-ka-blr', 'p-001', 'market_share_gap','medium',   'Market Share Opportunity: Thums Up in Bengaluru',
 'Brand holds 28% market share vs 38% potential. Quick commerce expansion can recapture 5-8% share.',
 24185.1, 16606.0, 31.33, 2146500.00, FALSE),

('ga-005', 'gr-tn-chn', 'p-013', 'supply_issue',    'medium',   'Supply Shortfall: Amul Toned Milk in Chennai',
 'Distribution frequency 3x/week vs needed 5x/week. Stockout risk at 18 key outlets exceeds 60%.',
 20924.4, 17500.0, 16.36, 1849440.00, FALSE),

('ga-006', 'gr-mh-mum', 'p-007', 'coverage_gap',    'high',     'Coverage Opportunity: Lay''s Chips in Mumbai',
 'Quick commerce coverage at only 28% of eligible dark-stores. Competitor Bingo has 45% QC penetration.',
 23798.3, 19800.0, 16.80, 2296200.00, FALSE),

('ga-007', 'gr-up-lko', NULL,    'demand_gap',      'critical', 'Overall Demand Gap: Lucknow Market Severely Underpenetrated',
 'Lucknow shows consistent 57-62% demand gap across FMCG categories. Low distribution coverage is primary driver.',
 45000.0, 17100.0, 62.00, 45000000.00, FALSE),

('ga-008', 'gr-ka-blr', 'p-007', 'market_share_gap','low',      'Quick Commerce Lag: Lay''s in Bengaluru vs Bangalore Competitors',
 'Bengaluru QC market is growing 35% QoQ. Brand is present in only 60% of eligible Blinkit/Swiggy slots.',
 23000.0, 18400.0, 20.00, 920000.00, FALSE);

-- =============================================================
-- AI INSIGHTS — 8 insights linked to gaps and regions
-- =============================================================

INSERT IGNORE INTO ai_insights (id, region_id, product_id, insight_type, title, summary, why_analysis, action_recommended, expected_impact_pct, confidence_score, is_applied) VALUES
('ai-001', 'gr-up-lko', 'p-010', 'coverage_issue',
 'Lucknow is Your Highest-Opportunity Untapped Market',
 'Lucknow has 62% unmet demand for Haldiram''s Bhujia. Current coverage is only 38% of outlets with over ₹1.45Cr monthly opportunity sitting unrealised.',
 'Low distributor density in Alambagh and Amausi zones. Nearest warehouse is 85km — delivery economics limit daily replenishment cycles.',
 'Appoint 2 sub-distributors in Alambagh and Gomti Nagar. Target 45 GT outlets in first 60 days with consignment stocking model.',
 38.00, 0.920, FALSE),

('ai-002', 'gr-ts-hyd', 'p-017', 'competitor_threat',
 'HUL Expanding Dove Premium Range in Hyderabad — Defensive Action Needed',
 'Dove soap demand is 47% above actual sales in Hyderabad. HUL has increased Blinkit and Swiggy Instamart slots by 40% in the last quarter, capturing the premium soap restocking segment.',
 'HUL is cross-subsidising quick commerce launches with trade margins. Dove''s QC in-stock rate is 93% vs our 55% stock availability.',
 'Negotiate 3 new Swiggy Instamart dark-store slots in Hitech City, Kondapur, and Gachibowli. Increase safety stock at Uppal warehouse by 20%.',
 22.00, 0.880, FALSE),

('ai-003', 'gr-dl-sth', 'p-028', 'demand_gap',
 'Delhi Atta Market: ₹9.65Cr Monthly Gap Requires Immediate Distribution Push',
 'Aashirvaad Atta faces a 44% demand gap in Delhi. Rapid growth of nuclear household sizes and rising preference for branded atta creates strong structural tailwind.',
 'Modern trade (Spencer''s, Reliance Fresh) accounts for 60% of atta purchases in South Delhi, yet shelf fill-rate is only 72%. Stockouts happen every weekend.',
 'Increase weekly MT replenishment from 2 to 4 deliveries. Add 8 exclusive shelf-end displays in Lajpat Nagar and Saket malls. Target ₹3Cr incremental revenue in Q1.',
 18.00, 0.850, FALSE),

('ai-004', 'gr-ka-blr', 'p-001', 'opportunity',
 'Bengaluru IT Corridor Offers Premium Beverage Upselling Opportunity',
 'Electronic City and Whitefield zones show 2.8x higher per-capita beverage spend than city average. Thums Up premium SKUs are absent from 65% of modern trade stores in these zones.',
 'IT professionals consume 35% more beverages per day than urban average. Current SKU mix lacks 1.25L and multipacks which are top movers in comparable markets (Pune IT park analysis).',
 'Introduce 1.25L Thums Up and 6-can multipack SKUs in 28 MT stores along the Outer Ring Road tech corridor. Run geo-targeted digital offer in Bengaluru. Expected 12% revenue uplift.',
 12.00, 0.780, FALSE),

('ai-005', 'gr-mh-mum', 'p-007', 'coverage_issue',
 'Quick Commerce is the Next 30% Revenue Unlock for Mumbai Snacks',
 'Mumbai QC platforms (Blinkit, Zepto, Swiggy Instamart) collectively serve 4.2M daily active users. Lay''s is only in 28% of dark-store slots vs competitor Bingo at 45%.',
 'QC platforms charge listing fees but provide 4-7x higher sell-through rates for impulse snacks. Blinkit top-10 snack slots generate ₹82K/month per store.',
 'List Lay''s Classic, Kurkure, and Lay''s Lime in 80 Mumbai dark-stores by end of Q2. Set up a dedicated QC replenishment team based in Thane warehouse.',
 28.00, 0.910, FALSE),

('ai-006', 'gr-tn-chn', 'p-013', 'supply_issue',
 'Chennai Milk Supply Chain Disruption Risk — 18 Outlets at High Stockout Risk',
 'Amul Toned Milk in Chennai has a 16% demand shortfall driven by supply timing issues. Milk''s 3-day shelf life and 3x/week delivery frequency creates predictable Friday-Saturday stockout windows.',
 'Route analysis shows last-mile vans arrive at 48% of outlets after 11am. Post-10am deliveries increase sell-through losses by 22% due to competition from nearby stores with earlier deliveries.',
 'Restructure Chennai South delivery route to prioritise 18 high-risk outlets for before-9am delivery. Add 1 additional delivery day (Sunday) for top 30 outlets. Expected stockout reduction: 65%.',
 16.00, 0.870, FALSE),

('ai-007', 'gr-up-lko', NULL, 'demand_gap',
 'Lucknow Represents Single Largest Geographic Expansion Opportunity',
 'At 62% demand gap across all FMCG categories, Lucknow with population 3.2M is the single largest untapped market in the Central India zone. ₹4.5Cr monthly opportunity.',
 'Post-COVID infrastructure improvements (new NHAI highway) have cut transit time from Kanpur distribution hub from 3.5hrs to 1.8hrs. Market entry economics now positive.',
 'Assign dedicated Regional Sales Manager for Lucknow. Recruit 3 distributors via Kanpur-based C&F agent. Launch with 5 anchor categories and expand to full range in 6 months.',
 45.00, 0.940, FALSE),

('ai-008', 'gr-ka-blr', NULL, 'seasonality',
 'Summer Season Demand Surge: Beverages and Dairy Will Peak in April-June',
 'Bengaluru''s April-June summer season drives a 15-22% demand spike for beverages and dairy. Last year saw 3-day stockout events across 40% of GT outlets in Week 2 of April.',
 'Historical data shows demand peaks sharply in 2nd and 3rd week of April. Pre-season stock build-up at Peenya Industrial Area depot averages only 12 days stock vs needed 21 days.',
 'Build safety stock to 21-day cover at Peenya depot by April 1st. Pre-deploy 10% extra stock at top-50 GT outlets in Bengaluru South. Negotiate priority shelf space for summer.',
 18.00, 0.830, FALSE);

-- =============================================================
-- ACTION TASKS — linked to insights, assigned to users
-- =============================================================

INSERT IGNORE INTO action_tasks (id, title, description, region_id, product_id, insight_id, assignee_id, status, priority, due_date, completed_at) VALUES
('at-001', 'Appoint Sub-Distributors in Lucknow (Alambagh & Gomti Nagar)',
 'Identify and onboard 2 sub-distributors. Target: 45 GT outlets in 60 days.',
 'gr-up-lko', 'p-010', 'ai-001', 'u-002', 'in_progress', 'critical',
 DATE(NOW() + INTERVAL 30 DAY), NULL),

('at-002', 'Negotiate Swiggy Instamart Slots in Hyderabad',
 'Secure 3 dark-store slots in Hitech City, Kondapur, Gachibowli for Dove.',
 'gr-ts-hyd', 'p-017', 'ai-002', 'u-002', 'pending', 'high',
 DATE(NOW() + INTERVAL 21 DAY), NULL),

('at-003', 'Increase Delhi MT Replenishment Frequency (2→4 deliveries/week)',
 'Coordinate with Delhi distributor to double replenishment runs to Reliance Fresh and Spencer''s.',
 'gr-dl-sth', 'p-028', 'ai-003', 'u-003', 'pending', 'high',
 DATE(NOW() + INTERVAL 14 DAY), NULL),

('at-004', 'Launch Premium SKUs in Bengaluru Tech Corridor',
 'Introduce 1.25L Thums Up and multipacks in 28 Outer Ring Road MT stores.',
 'gr-ka-blr', 'p-001', 'ai-004', 'u-002', 'pending', 'medium',
 DATE(NOW() + INTERVAL 45 DAY), NULL),

('at-005', 'List Snack SKUs on Mumbai QC Platforms',
 'List Lay''s Classic, Kurkure, and Lime in 80 Mumbai dark-stores by end of Q2.',
 'gr-mh-mum', 'p-007', 'ai-005', 'u-003', 'in_progress', 'high',
 DATE(NOW() + INTERVAL 60 DAY), NULL),

('at-006', 'Restructure Chennai Milk Delivery Route',
 'Prioritise 18 high-risk outlets for before-9am delivery. Add Sunday run for top 30.',
 'gr-tn-chn', 'p-013', 'ai-006', 'u-003', 'pending', 'medium',
 DATE(NOW() + INTERVAL 10 DAY), NULL),

('at-007', 'Build Pre-Summer Beverage Stock at Peenya Depot',
 'Increase safety stock to 21-day cover by April 1st. Pre-deploy extra stock at top-50 GT outlets.',
 'gr-ka-blr', NULL, 'ai-008', 'u-002', 'completed', 'critical',
 DATE(NOW() - INTERVAL 15 DAY), NOW() - INTERVAL 16 DAY),

('at-008', 'Assign Lucknow Regional Sales Manager',
 'Post and fill RSM role for Lucknow market. Recruit 3 distributors via Kanpur C&F agent.',
 'gr-up-lko', NULL, 'ai-007', 'u-001', 'pending', 'critical',
 DATE(NOW() + INTERVAL 30 DAY), NULL);

-- =============================================================
-- WEATHER DATA — current season context
-- =============================================================

INSERT IGNORE INTO weather_data (id, region_id, date, weather_type, temperature_max, temperature_min, rainfall_mm, humidity_pct) VALUES
('wd-001', 'gr-ka-blr', DATE(NOW()), 'sunny',     34.5, 22.0, 0.0,  48.0),
('wd-002', 'gr-mh-mum', DATE(NOW()), 'hot',       35.2, 26.5, 2.1,  72.0),
('wd-003', 'gr-dl-sth', DATE(NOW()), 'hot',       38.8, 24.0, 0.0,  35.0),
('wd-004', 'gr-tn-chn', DATE(NOW()), 'hot',       38.2, 28.0, 0.0,  65.0),
('wd-005', 'gr-ts-hyd', DATE(NOW()), 'sunny',     36.5, 24.5, 0.0,  42.0),
('wd-006', 'gr-up-lko', DATE(NOW()), 'hot',       39.5, 26.0, 0.0,  38.0);
