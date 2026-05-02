-- =============================================================
-- DemandIQ Seed: India Geographic Hierarchy
-- MySQL 8.0+
-- Covers: 1 Country -> 36 States/UTs -> Key Districts -> Sample Pincodes
-- =============================================================

USE demandiq;

-- =============================================================
-- LEVEL 1: COUNTRY
-- =============================================================

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
    ('gr-001', 'India', 'IN', 'country', NULL, 1380004385, 3287263.0000, 31.16, 'lower_middle', NULL);

-- =============================================================
-- LEVEL 2: 28 STATES + 8 UNION TERRITORIES (36 total)
-- =============================================================

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
-- ── SOUTHERN STATES ──────────────────────────────────────────
('gr-ka',  'Karnataka',            'IN-KA',  'state', 'gr-001', 'Karnataka',            61095297,  191791.0000, 38.57, 'middle',       NULL),
('gr-tn',  'Tamil Nadu',           'IN-TN',  'state', 'gr-001', 'Tamil Nadu',           72147030,  130058.0000, 48.40, 'middle',       NULL),
('gr-ap',  'Andhra Pradesh',       'IN-AP',  'state', 'gr-001', 'Andhra Pradesh',       49386799,  162975.0000, 29.47, 'lower_middle', NULL),
('gr-ts',  'Telangana',            'IN-TS',  'state', 'gr-001', 'Telangana',            35003674,  112077.0000, 38.90, 'middle',       NULL),
('gr-kl',  'Kerala',               'IN-KL',  'state', 'gr-001', 'Kerala',               33406061,   38852.0000, 47.72, 'middle',       NULL),

-- ── WESTERN STATES ───────────────────────────────────────────
('gr-mh',  'Maharashtra',          'IN-MH',  'state', 'gr-001', 'Maharashtra',         112374333,  307713.0000, 45.23, 'middle',       NULL),
('gr-gj',  'Gujarat',              'IN-GJ',  'state', 'gr-001', 'Gujarat',              60439692,  196024.0000, 42.58, 'middle',       NULL),
('gr-ga',  'Goa',                  'IN-GA',  'state', 'gr-001', 'Goa',                   1458545,    3702.0000, 62.17, 'upper_middle', NULL),
('gr-rj',  'Rajasthan',            'IN-RJ',  'state', 'gr-001', 'Rajasthan',            68548437,  342239.0000, 24.87, 'lower_middle', NULL),

-- ── NORTHERN STATES ──────────────────────────────────────────
('gr-dl',  'Delhi',                'IN-DL',  'state', 'gr-001', 'Delhi',                16787941,    1484.0000, 97.50, 'upper_middle', 1),
('gr-up',  'Uttar Pradesh',        'IN-UP',  'state', 'gr-001', 'Uttar Pradesh',       199812341,  240928.0000, 22.27, 'low',          NULL),
('gr-hr',  'Haryana',              'IN-HR',  'state', 'gr-001', 'Haryana',              25351462,   44212.0000, 34.87, 'middle',       NULL),
('gr-pb',  'Punjab',               'IN-PB',  'state', 'gr-001', 'Punjab',               27743338,   50362.0000, 37.48, 'middle',       NULL),
('gr-hp',  'Himachal Pradesh',     'IN-HP',  'state', 'gr-001', 'Himachal Pradesh',      6864602,   55673.0000, 10.04, 'lower_middle', NULL),
('gr-uk',  'Uttarakhand',          'IN-UK',  'state', 'gr-001', 'Uttarakhand',          10086292,   53483.0000, 30.23, 'lower_middle', NULL),
('gr-jk',  'Jammu & Kashmir',      'IN-JK',  'state', 'gr-001', 'Jammu & Kashmir',      12541302,   42241.0000, 27.40, 'lower_middle', NULL),
('gr-la',  'Ladakh',               'IN-LA',  'state', 'gr-001', 'Ladakh',                 274289,   59146.0000,  8.52, 'low',          NULL),

-- ── CENTRAL STATES ───────────────────────────────────────────
('gr-mp',  'Madhya Pradesh',       'IN-MP',  'state', 'gr-001', 'Madhya Pradesh',       72626809,  308252.0000, 27.63, 'lower_middle', NULL),
('gr-ch',  'Chhattisgarh',         'IN-CG',  'state', 'gr-001', 'Chhattisgarh',         25545198,  135192.0000, 23.24, 'lower_middle', NULL),

-- ── EASTERN STATES ───────────────────────────────────────────
('gr-wb',  'West Bengal',          'IN-WB',  'state', 'gr-001', 'West Bengal',          91276115,   88752.0000, 31.87, 'lower_middle', NULL),
('gr-bi',  'Bihar',                'IN-BR',  'state', 'gr-001', 'Bihar',               104099452,   94163.0000, 11.29, 'low',          NULL),
('gr-jh',  'Jharkhand',            'IN-JH',  'state', 'gr-001', 'Jharkhand',            32988134,   79716.0000, 24.05, 'low',          NULL),
('gr-od',  'Odisha',               'IN-OD',  'state', 'gr-001', 'Odisha',               41974218,  155707.0000, 16.69, 'low',          NULL),

-- ── NORTH-EASTERN STATES ─────────────────────────────────────
('gr-as',  'Assam',                'IN-AS',  'state', 'gr-001', 'Assam',                31205576,   78438.0000, 14.08, 'lower_middle', NULL),
('gr-mg',  'Meghalaya',            'IN-ML',  'state', 'gr-001', 'Meghalaya',             2966889,   22429.0000, 20.08, 'lower_middle', NULL),
('gr-mn',  'Manipur',              'IN-MN',  'state', 'gr-001', 'Manipur',               2855794,   22327.0000, 32.46, 'lower_middle', NULL),
('gr-mi',  'Mizoram',              'IN-MZ',  'state', 'gr-001', 'Mizoram',               1097206,   21081.0000, 52.11, 'lower_middle', NULL),
('gr-nag', 'Nagaland',             'IN-NL',  'state', 'gr-001', 'Nagaland',              1978502,   16579.0000, 28.97, 'lower_middle', NULL),
('gr-sk',  'Sikkim',               'IN-SK',  'state', 'gr-001', 'Sikkim',                 610577,    7096.0000, 25.15, 'lower_middle', NULL),
('gr-ar',  'Arunachal Pradesh',    'IN-AR',  'state', 'gr-001', 'Arunachal Pradesh',     1383727,   83743.0000, 22.67, 'lower_middle', NULL),
('gr-tr',  'Tripura',              'IN-TR',  'state', 'gr-001', 'Tripura',               3673917,   10486.0000, 26.18, 'lower_middle', NULL),

-- ── UNION TERRITORIES ────────────────────────────────────────
('gr-ch-ut','Chandigarh',          'IN-CH',  'state', 'gr-001', 'Chandigarh',            1055450,     114.0000, 97.25, 'upper_middle', 2),
('gr-dn',  'Dadra & Nagar Haveli and Daman & Diu', 'IN-DN', 'state', 'gr-001', 'Dadra & Nagar Haveli and Daman & Diu', 586956, 603.0000, 47.09, 'middle', NULL),
('gr-lk',  'Lakshadweep',          'IN-LD',  'state', 'gr-001', 'Lakshadweep',             64473,      32.0000, 78.06, 'lower_middle', NULL),
('gr-py',  'Puducherry',           'IN-PY',  'state', 'gr-001', 'Puducherry',             1247953,     479.0000, 68.33, 'middle',       NULL),
('gr-an',  'Andaman & Nicobar',    'IN-AN',  'state', 'gr-001', 'Andaman & Nicobar',      380581,    8249.0000, 37.69, 'lower_middle', NULL);

-- =============================================================
-- LEVEL 3: KEY DISTRICTS
-- =============================================================

-- ── KARNATAKA DISTRICTS ──────────────────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
('gr-ka-blr', 'Bengaluru Urban',   'IN-KA-BLR', 'district', 'gr-ka', 'Karnataka', 'Bengaluru Urban',   12.971599, 77.594566,  9621551, 2190.0000, 96.10, 'upper_middle', 1),
('gr-ka-mys', 'Mysuru',            'IN-KA-MYS', 'district', 'gr-ka', 'Karnataka', 'Mysuru',            12.295810, 76.639381,  3001127, 6584.0000, 43.86, 'middle',       2),
('gr-ka-hub', 'Hubballi-Dharwad',  'IN-KA-HUB', 'district', 'gr-ka', 'Karnataka', 'Hubballi-Dharwad',  15.362900, 75.124100,  2143543, 4263.0000, 56.72, 'middle',       2),
('gr-ka-blg', 'Belagavi',          'IN-KA-BLG', 'district', 'gr-ka', 'Karnataka', 'Belagavi',          15.849600, 74.497600,  4779661, 8901.0000, 25.71, 'lower_middle', 3),
('gr-ka-mng', 'Mangaluru',         'IN-KA-MNG', 'district', 'gr-ka', 'Karnataka', 'Dakshina Kannada',  12.914200, 74.855957,  2089649, 4560.0000, 47.49, 'middle',       2),
('gr-ka-klg', 'Kalaburagi',        'IN-KA-KLG', 'district', 'gr-ka', 'Karnataka', 'Kalaburagi',        17.329800, 76.820000,  2564892, 9512.0000, 24.55, 'lower_middle', 3),
('gr-ka-shv', 'Shivamogga',        'IN-KA-SHV', 'district', 'gr-ka', 'Karnataka', 'Shivamogga',        13.932900, 75.568100,  1752753, 8477.0000, 32.17, 'lower_middle', 3),
('gr-ka-bal', 'Ballari',           'IN-KA-BAL', 'district', 'gr-ka', 'Karnataka', 'Ballari',           15.152800, 76.922000,  2532383, 8447.0000, 36.14, 'lower_middle', 3),
('gr-ka-vjp', 'Vijayapura',        'IN-KA-VJP', 'district', 'gr-ka', 'Karnataka', 'Vijayapura',        16.825800, 75.715300,  2175102, 5089.0000, 23.80, 'lower_middle', 3),
('gr-ka-tmk', 'Tumakuru',          'IN-KA-TMK', 'district', 'gr-ka', 'Karnataka', 'Tumakuru',          13.342800, 77.101600,  2681449, 9657.0000, 22.06, 'lower_middle', 3);

-- ── MAHARASHTRA DISTRICTS ─────────────────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
('gr-mh-mum', 'Mumbai',            'IN-MH-MUM', 'district', 'gr-mh', 'Maharashtra', 'Mumbai',            19.076090, 72.877426, 20667656, 603.4000,  99.50, 'upper_middle', 1),
('gr-mh-pun', 'Pune',              'IN-MH-PUN', 'district', 'gr-mh', 'Maharashtra', 'Pune',              18.520430, 73.856744,  9429408, 15642.0000, 57.87, 'upper_middle', 1),
('gr-mh-nsh', 'Nashik',            'IN-MH-NSH', 'district', 'gr-mh', 'Maharashtra', 'Nashik',            19.997454, 73.789803,  6107187, 15582.0000, 45.12, 'middle',       2),
('gr-mh-ngp', 'Nagpur',            'IN-MH-NGP', 'district', 'gr-mh', 'Maharashtra', 'Nagpur',            21.144600, 79.088100,  4653171, 9892.0000,  72.02, 'middle',       2),
('gr-mh-ald', 'Chhatrapati Sambhajinagar', 'IN-MH-CSN', 'district', 'gr-mh', 'Maharashtra', 'Chhatrapati Sambhajinagar', 19.876165, 75.343313, 3701282, 10107.0000, 42.85, 'middle', 2),
('gr-mh-slp', 'Solapur',           'IN-MH-SLP', 'district', 'gr-mh', 'Maharashtra', 'Solapur',           17.686800, 75.905800,  4317756, 14895.0000, 43.24, 'lower_middle', 2),
('gr-mh-klp', 'Kolhapur',          'IN-MH-KLP', 'district', 'gr-mh', 'Maharashtra', 'Kolhapur',          16.701700, 74.224300,  3876001, 7685.0000,  31.55, 'middle',       2);

-- ── TAMIL NADU DISTRICTS ─────────────────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
('gr-tn-chn', 'Chennai',           'IN-TN-CHN', 'district', 'gr-tn', 'Tamil Nadu', 'Chennai',           13.082680, 80.270718,  7088000, 426.0000,  100.00, 'upper_middle', 1),
('gr-tn-cbe', 'Coimbatore',        'IN-TN-CBE', 'district', 'gr-tn', 'Tamil Nadu', 'Coimbatore',        11.016844, 76.955832,  3458045, 7469.0000,  76.14, 'middle',       2),
('gr-tn-mdu', 'Madurai',           'IN-TN-MDU', 'district', 'gr-tn', 'Tamil Nadu', 'Madurai',            9.925200, 78.119800,  3038252, 3741.0000,  65.05, 'middle',       2),
('gr-tn-tri', 'Tiruchirappalli',   'IN-TN-TRI', 'district', 'gr-tn', 'Tamil Nadu', 'Tiruchirappalli',   10.805500, 78.687000,  2722290, 4404.0000,  60.22, 'middle',       2),
('gr-tn-slm', 'Salem',             'IN-TN-SLM', 'district', 'gr-tn', 'Tamil Nadu', 'Salem',             11.664300, 78.145900,  3482056, 5237.0000,  55.34, 'lower_middle', 2);

-- ── DELHI DISTRICTS ───────────────────────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
('gr-dl-cen', 'Central Delhi',     'IN-DL-CEN', 'district', 'gr-dl', 'Delhi', 'Central Delhi',     28.640700, 77.215800,   582320,   24.6000, 100.00, 'upper_middle', 1),
('gr-dl-est', 'East Delhi',        'IN-DL-EST', 'district', 'gr-dl', 'Delhi', 'East Delhi',        28.660400, 77.290700,  1710900,   64.0000, 100.00, 'middle',       1),
('gr-dl-wst', 'West Delhi',        'IN-DL-WST', 'district', 'gr-dl', 'Delhi', 'West Delhi',        28.651200, 77.102500,  2543243,  129.0000, 100.00, 'middle',       1),
('gr-dl-sth', 'South Delhi',       'IN-DL-STH', 'district', 'gr-dl', 'Delhi', 'South Delhi',       28.538800, 77.257800,  2731929,  249.0000, 100.00, 'upper_middle', 1),
('gr-dl-nth', 'North Delhi',       'IN-DL-NTH', 'district', 'gr-dl', 'Delhi', 'North Delhi',       28.706500, 77.196100,   887978,   59.0000, 100.00, 'middle',       1);

-- ── UTTAR PRADESH DISTRICTS ──────────────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
('gr-up-lko', 'Lucknow',           'IN-UP-LKO', 'district', 'gr-up', 'Uttar Pradesh', 'Lucknow',          26.846700, 80.946200,  4589838,  2528.0000, 72.12, 'middle',       2),
('gr-up-agr', 'Agra',              'IN-UP-AGR', 'district', 'gr-up', 'Uttar Pradesh', 'Agra',             27.176700, 78.008100,  4418797,  4027.0000, 44.74, 'lower_middle', 2),
('gr-up-var', 'Varanasi',          'IN-UP-VAR', 'district', 'gr-up', 'Uttar Pradesh', 'Varanasi',         25.317600, 82.973500,  3676841,  1578.0000, 43.60, 'lower_middle', 2),
('gr-up-knp', 'Kanpur',            'IN-UP-KNP', 'district', 'gr-up', 'Uttar Pradesh', 'Kanpur Nagar',     26.449900, 80.331900,  4581268,  3155.0000, 87.73, 'middle',       2),
('gr-up-prg', 'Prayagraj',         'IN-UP-PRG', 'district', 'gr-up', 'Uttar Pradesh', 'Prayagraj',        25.435400, 81.846300,  5959798,  7560.0000, 25.00, 'lower_middle', 2),
('gr-up-nda', 'Noida',             'IN-UP-NDA', 'district', 'gr-up', 'Uttar Pradesh', 'Gautam Buddha Nagar', 28.535500, 77.391000, 1648115, 1442.0000, 90.55, 'upper_middle', 1),
('gr-up-gzb', 'Ghaziabad',         'IN-UP-GZB', 'district', 'gr-up', 'Uttar Pradesh', 'Ghaziabad',        28.669300, 77.453800,  4681645,  1179.0000, 81.12, 'middle',       1);

-- ── ADDITIONAL MAJOR CITY DISTRICTS ──────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
-- Gujarat
('gr-gj-ahm', 'Ahmedabad',         'IN-GJ-AHM', 'district', 'gr-gj', 'Gujarat',     'Ahmedabad',         23.022500, 72.571300,  7650732, 8707.0000,  86.14, 'upper_middle', 1),
('gr-gj-srt', 'Surat',             'IN-GJ-SRT', 'district', 'gr-gj', 'Gujarat',     'Surat',             21.170200, 72.831100,  6081322, 7657.0000,  85.12, 'middle',       1),
('gr-gj-vdr', 'Vadodara',          'IN-GJ-VDR', 'district', 'gr-gj', 'Gujarat',     'Vadodara',          22.307159, 73.181221,  3639775, 7794.0000,  49.53, 'middle',       2),
-- West Bengal
('gr-wb-kol', 'Kolkata',           'IN-WB-KOL', 'district', 'gr-wb', 'West Bengal', 'Kolkata',           22.572646, 88.363895, 14681589, 1886.0000,  98.40, 'middle',       1),
-- Rajasthan
('gr-rj-jai', 'Jaipur',            'IN-RJ-JAI', 'district', 'gr-rj', 'Rajasthan',   'Jaipur',            26.912434, 75.787271,  6626178, 11117.0000, 70.12, 'middle',       1),
('gr-rj-jod', 'Jodhpur',           'IN-RJ-JOD', 'district', 'gr-rj', 'Rajasthan',   'Jodhpur',           26.283400, 73.020900,  3687165, 22850.0000, 50.83, 'lower_middle', 2),
-- Punjab
('gr-pb-ldh', 'Ludhiana',          'IN-PB-LDH', 'district', 'gr-pb', 'Punjab',      'Ludhiana',          30.900965, 75.857277,  3498739, 3767.0000,  73.00, 'middle',       2),
('gr-pb-asr', 'Amritsar',          'IN-PB-ASR', 'district', 'gr-pb', 'Punjab',      'Amritsar',          31.634000, 74.872000,  2490891, 5083.0000,  46.86, 'middle',       2),
-- Madhya Pradesh
('gr-mp-ind', 'Indore',            'IN-MP-IND', 'district', 'gr-mp', 'Madhya Pradesh', 'Indore',          22.719568, 75.857727,  3276697, 3898.0000,  79.61, 'middle',       2),
('gr-mp-bho', 'Bhopal',            'IN-MP-BHO', 'district', 'gr-mp', 'Madhya Pradesh', 'Bhopal',          23.259933, 77.412615,  2371061, 2772.0000,  68.36, 'middle',       2),
-- Telangana
('gr-ts-hyd', 'Hyderabad',         'IN-TS-HYD', 'district', 'gr-ts', 'Telangana',   'Hyderabad',         17.385044, 78.486671,  9746970, 217.0000,  100.00, 'upper_middle', 1),
-- Andhra Pradesh
('gr-ap-vij', 'Visakhapatnam',     'IN-AP-VIZ', 'district', 'gr-ap', 'Andhra Pradesh', 'Visakhapatnam',  17.686816, 83.218480,  5338435, 11161.0000, 47.61, 'middle',       2),
-- Kerala
('gr-kl-koc', 'Kochi',             'IN-KL-KOC', 'district', 'gr-kl', 'Kerala',      'Ernakulam',         9.931233,  76.267303,  3282388, 3068.0000,  68.10, 'middle',       2),
-- Assam
('gr-as-guw', 'Guwahati',          'IN-AS-GUW', 'district', 'gr-as', 'Assam',       'Kamrup Metropolitan', 26.144518, 91.736237, 1253938, 1528.0000, 89.27, 'lower_middle', 2);

-- =============================================================
-- LEVEL 4: SAMPLE PINCODES / LOCALITIES
-- =============================================================

-- ── BENGALURU PINCODES ───────────────────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, taluk_name, pincode, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
('gr-ka-blr-560038', 'Indiranagar',      'IN-KA-BLR-560038', 'pincode', 'gr-ka-blr', 'Karnataka', 'Bengaluru Urban', 'Indiranagar',      '560038', 12.978100, 77.641100, 142000, 4.2000, 100.00, 'upper_middle', 1),
('gr-ka-blr-560034', 'Koramangala',      'IN-KA-BLR-560034', 'pincode', 'gr-ka-blr', 'Karnataka', 'Bengaluru Urban', 'Koramangala',      '560034', 12.935000, 77.624100, 185000, 5.8000, 100.00, 'upper_middle', 1),
('gr-ka-blr-560066', 'Whitefield',       'IN-KA-BLR-560066', 'pincode', 'gr-ka-blr', 'Karnataka', 'Bengaluru Urban', 'Whitefield',       '560066', 12.969700, 77.750000, 320000, 14.2000, 100.00, 'upper_middle', 1),
('gr-ka-blr-560078', 'JP Nagar',         'IN-KA-BLR-560078', 'pincode', 'gr-ka-blr', 'Karnataka', 'Bengaluru Urban', 'JP Nagar',         '560078', 12.891300, 77.582700, 195000, 6.4000, 100.00, 'upper_middle', 1),
('gr-ka-blr-560041', 'Jayanagar',        'IN-KA-BLR-560041', 'pincode', 'gr-ka-blr', 'Karnataka', 'Bengaluru Urban', 'Jayanagar',        '560041', 12.924700, 77.583700, 160000, 5.2000, 100.00, 'upper_middle', 1),
('gr-ka-blr-560102', 'HSR Layout',       'IN-KA-BLR-560102', 'pincode', 'gr-ka-blr', 'Karnataka', 'Bengaluru Urban', 'HSR Layout',       '560102', 12.911400, 77.644400, 210000, 7.1000, 100.00, 'upper_middle', 1),
('gr-ka-blr-560100', 'Electronic City',  'IN-KA-BLR-560100', 'pincode', 'gr-ka-blr', 'Karnataka', 'Bengaluru Urban', 'Electronic City',  '560100', 12.845100, 77.664600, 275000, 11.4000, 100.00, 'middle',       1),
('gr-ka-blr-560064', 'Yelahanka',        'IN-KA-BLR-560064', 'pincode', 'gr-ka-blr', 'Karnataka', 'Bengaluru Urban', 'Yelahanka',        '560064', 13.100500, 77.596000, 180000, 8.9000, 100.00, 'middle',       1);

-- ── MUMBAI PINCODES ──────────────────────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, taluk_name, pincode, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
('gr-mh-mum-400050', 'Bandra',       'IN-MH-MUM-400050', 'pincode', 'gr-mh-mum', 'Maharashtra', 'Mumbai', 'Bandra',       '400050', 19.054900, 72.841400, 340000, 5.6000, 100.00, 'upper_middle', 1),
('gr-mh-mum-400053', 'Andheri',      'IN-MH-MUM-400053', 'pincode', 'gr-mh-mum', 'Maharashtra', 'Mumbai', 'Andheri',      '400053', 19.119100, 72.848000, 720000, 18.4000, 100.00, 'middle',       1),
('gr-mh-mum-400092', 'Borivali',     'IN-MH-MUM-400092', 'pincode', 'gr-mh-mum', 'Maharashtra', 'Mumbai', 'Borivali',     '400092', 19.231100, 72.856400, 540000, 12.8000, 100.00, 'middle',       1),
('gr-mh-mum-400014', 'Dadar',        'IN-MH-MUM-400014', 'pincode', 'gr-mh-mum', 'Maharashtra', 'Mumbai', 'Dadar',        '400014', 19.018200, 72.844000, 280000, 3.9000, 100.00, 'middle',       1),
('gr-mh-mum-400703', 'Navi Mumbai',  'IN-MH-MUM-400703', 'pincode', 'gr-mh-mum', 'Maharashtra', 'Mumbai', 'Navi Mumbai',  '400703', 19.033100, 73.029900, 420000, 10.1000, 100.00, 'middle',       1),
('gr-mh-mum-400601', 'Thane',        'IN-MH-MUM-400601', 'pincode', 'gr-mh-mum', 'Maharashtra', 'Mumbai', 'Thane',        '400601', 19.218300, 72.978100, 690000, 16.3000, 100.00, 'middle',       1);

-- ── DELHI PINCODES ───────────────────────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, taluk_name, pincode, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
('gr-dl-110001', 'Connaught Place', 'IN-DL-110001', 'pincode', 'gr-dl-cen', 'Delhi', 'Central Delhi', 'Connaught Place', '110001', 28.632700, 77.219800, 85000,  2.1000, 100.00, 'upper_middle', 1),
('gr-dl-110017', 'Saket',           'IN-DL-110017', 'pincode', 'gr-dl-sth', 'Delhi', 'South Delhi',   'Saket',           '110017', 28.523100, 77.205100, 215000, 6.7000, 100.00, 'upper_middle', 1),
('gr-dl-110075', 'Dwarka',          'IN-DL-110075', 'pincode', 'gr-dl-wst', 'Delhi', 'West Delhi',    'Dwarka',          '110075', 28.589500, 77.041900, 580000, 14.8000, 100.00, 'middle',       1),
('gr-dl-110085', 'Rohini',          'IN-DL-110085', 'pincode', 'gr-dl-nth', 'Delhi', 'North Delhi',   'Rohini',          '110085', 28.732300, 77.123600, 650000, 17.2000, 100.00, 'middle',       1),
('gr-dl-110070', 'Vasant Kunj',     'IN-DL-110070', 'pincode', 'gr-dl-sth', 'Delhi', 'South Delhi',   'Vasant Kunj',     '110070', 28.524400, 77.158000, 145000, 5.4000, 100.00, 'upper_middle', 1);

-- ── HYDERABAD PINCODES ───────────────────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, taluk_name, pincode, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
('gr-ts-hyd-500081', 'HITEC City',      'IN-TS-HYD-500081', 'pincode', 'gr-ts-hyd', 'Telangana', 'Hyderabad', 'HITEC City',      '500081', 17.445400, 78.379700, 210000, 8.2000, 100.00, 'upper_middle', 1),
('gr-ts-hyd-500034', 'Banjara Hills',   'IN-TS-HYD-500034', 'pincode', 'gr-ts-hyd', 'Telangana', 'Hyderabad', 'Banjara Hills',   '500034', 17.411000, 78.447100, 165000, 5.9000, 100.00, 'upper_middle', 1),
('gr-ts-hyd-500016', 'Secunderabad',    'IN-TS-HYD-500016', 'pincode', 'gr-ts-hyd', 'Telangana', 'Hyderabad', 'Secunderabad',    '500016', 17.441700, 78.498000, 385000, 12.4000, 100.00, 'middle',       1);

-- ── CHENNAI PINCODES ─────────────────────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, taluk_name, pincode, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
('gr-tn-chn-600001', 'Chennai Central', 'IN-TN-CHN-600001', 'pincode', 'gr-tn-chn', 'Tamil Nadu', 'Chennai', 'Chennai Central', '600001', 13.083800, 80.278400, 120000, 3.8000, 100.00, 'upper_middle', 1),
('gr-tn-chn-600028', 'T. Nagar',        'IN-TN-CHN-600028', 'pincode', 'gr-tn-chn', 'Tamil Nadu', 'Chennai', 'T. Nagar',        '600028', 13.035200, 80.231400, 265000, 7.1000, 100.00, 'upper_middle', 1),
('gr-tn-chn-600096', 'OMR Sholinganallur','IN-TN-CHN-600096','pincode', 'gr-tn-chn', 'Tamil Nadu', 'Chennai', 'Sholinganallur',  '600096', 12.900700, 80.227600, 310000, 11.5000, 100.00, 'upper_middle', 1);

-- ── PUNE PINCODES ────────────────────────────────────────────

INSERT IGNORE INTO geo_regions
    (id, name, code, level, parent_id, state_name, district_name, taluk_name, pincode, latitude, longitude, population, area_sqkm, urban_population_pct, income_class, tier)
VALUES
('gr-mh-pun-411001', 'Pune Camp',       'IN-MH-PUN-411001', 'pincode', 'gr-mh-pun', 'Maharashtra', 'Pune', 'Pune Camp',       '411001', 18.520000, 73.860000, 195000, 5.4000, 100.00, 'upper_middle', 1),
('gr-mh-pun-411045', 'Kharadi',         'IN-MH-PUN-411045', 'pincode', 'gr-mh-pun', 'Maharashtra', 'Pune', 'Kharadi',         '411045', 18.551900, 73.944600, 280000, 9.8000, 100.00, 'upper_middle', 1),
('gr-mh-pun-411057', 'Hinjewadi',       'IN-MH-PUN-411057', 'pincode', 'gr-mh-pun', 'Maharashtra', 'Pune', 'Hinjewadi',       '411057', 18.590900, 73.738800, 245000, 8.6000, 100.00, 'upper_middle', 1);
