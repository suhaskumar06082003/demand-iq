-- =============================================================
-- DemandIQ Database Schema
-- MySQL 8.0+
-- AI-powered FMCG Demand Intelligence Platform for India
-- =============================================================

CREATE DATABASE IF NOT EXISTS demandiq CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE demandiq;

-- =============================================================
-- CORE TABLES
-- =============================================================

CREATE TABLE IF NOT EXISTS tenants (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(100) NOT NULL,
    plan ENUM('free', 'pro', 'enterprise') NOT NULL DEFAULT 'free',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_tenants_slug (slug)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Multi-tenant organizations';

CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    username VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('super_admin','admin','analyst','field_agent','viewer') NOT NULL DEFAULT 'viewer',
    tenant_id VARCHAR(36) NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_login TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_users_email (email),
    KEY idx_users_tenant (tenant_id),
    KEY idx_users_role (role),
    CONSTRAINT fk_users_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Platform users';

CREATE TABLE IF NOT EXISTS geo_regions (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) NOT NULL,
    level ENUM('country','state','district','taluk','pincode') NOT NULL,
    parent_id VARCHAR(36) NULL,
    state_name VARCHAR(100) NULL,
    district_name VARCHAR(100) NULL,
    taluk_name VARCHAR(100) NULL,
    pincode VARCHAR(6) NULL,
    latitude DECIMAL(9,6) NULL,
    longitude DECIMAL(9,6) NULL,
    population BIGINT NOT NULL DEFAULT 0,
    area_sqkm DECIMAL(12,4) NULL,
    urban_population_pct DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    income_class ENUM('low','lower_middle','middle','upper_middle','high') NOT NULL DEFAULT 'middle',
    tier TINYINT NULL COMMENT '1=Metro, 2=Tier2, 3=Tier3',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_geo_code (code),
    KEY idx_geo_level (level),
    KEY idx_geo_state (state_name),
    KEY idx_geo_pincode (pincode),
    KEY idx_geo_parent (parent_id),
    CONSTRAINT fk_geo_parent FOREIGN KEY (parent_id) REFERENCES geo_regions(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='India geographic hierarchy';

CREATE TABLE IF NOT EXISTS products (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    brand VARCHAR(100) NOT NULL,
    sku VARCHAR(100) NOT NULL,
    category ENUM('beverages','snacks','dairy','personal_care','home_care','staples','confectionery','frozen','bakery','other') NOT NULL,
    sub_category VARCHAR(100) NULL,
    unit VARCHAR(20) NOT NULL DEFAULT 'piece',
    price DECIMAL(10,2) NOT NULL,
    mrp DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_products_sku (sku),
    KEY idx_products_category (category),
    KEY idx_products_brand (brand)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='FMCG product catalog';

CREATE TABLE IF NOT EXISTS outlets (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    region_id VARCHAR(36) NOT NULL,
    tenant_id VARCHAR(36) NOT NULL,
    outlet_type ENUM('general_trade','modern_trade','ecommerce','quick_commerce','direct') NOT NULL DEFAULT 'general_trade',
    address VARCHAR(500) NULL,
    latitude DECIMAL(9,6) NULL,
    longitude DECIMAL(9,6) NULL,
    contact_phone VARCHAR(15) NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    monthly_footfall INT NOT NULL DEFAULT 0,
    shelf_space_sqft DECIMAL(8,2) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    KEY idx_outlets_region (region_id),
    KEY idx_outlets_tenant (tenant_id),
    KEY idx_outlets_type (outlet_type),
    CONSTRAINT fk_outlets_region FOREIGN KEY (region_id) REFERENCES geo_regions(id),
    CONSTRAINT fk_outlets_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Retail outlets and distribution points';

CREATE TABLE IF NOT EXISTS sales_transactions (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    outlet_id VARCHAR(36) NULL,
    product_id VARCHAR(36) NOT NULL,
    region_id VARCHAR(36) NOT NULL,
    tenant_id VARCHAR(36) NOT NULL,
    date DATE NOT NULL,
    quantity INT NOT NULL,
    revenue DECIMAL(12,2) NOT NULL,
    channel ENUM('general_trade','modern_trade','ecommerce','quick_commerce','direct') NOT NULL DEFAULT 'general_trade',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_sales_date (date),
    KEY idx_sales_region_date (region_id, date),
    KEY idx_sales_product_date (product_id, date),
    KEY idx_sales_tenant_date (tenant_id, date),
    CONSTRAINT fk_sales_outlet FOREIGN KEY (outlet_id) REFERENCES outlets(id) ON DELETE SET NULL,
    CONSTRAINT fk_sales_product FOREIGN KEY (product_id) REFERENCES products(id),
    CONSTRAINT fk_sales_region FOREIGN KEY (region_id) REFERENCES geo_regions(id),
    CONSTRAINT fk_sales_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Daily sales transactions';

CREATE TABLE IF NOT EXISTS inventory_snapshots (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    outlet_id VARCHAR(36) NULL,
    product_id VARCHAR(36) NOT NULL,
    region_id VARCHAR(36) NOT NULL,
    date DATE NOT NULL,
    stock_level INT NOT NULL DEFAULT 0,
    days_of_supply DECIMAL(6,2) NOT NULL DEFAULT 0.00,
    reorder_needed BOOLEAN NOT NULL DEFAULT FALSE,
    stockout_risk DECIMAL(4,3) NOT NULL DEFAULT 0.000,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_inv_region_date (region_id, date),
    KEY idx_inv_product_date (product_id, date),
    CONSTRAINT fk_inv_outlet FOREIGN KEY (outlet_id) REFERENCES outlets(id) ON DELETE SET NULL,
    CONSTRAINT fk_inv_product FOREIGN KEY (product_id) REFERENCES products(id),
    CONSTRAINT fk_inv_region FOREIGN KEY (region_id) REFERENCES geo_regions(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Inventory stock snapshots';

CREATE TABLE IF NOT EXISTS demand_snapshots (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    region_id VARCHAR(36) NOT NULL,
    product_id VARCHAR(36) NULL,
    date DATE NOT NULL,
    base_demand DECIMAL(12,2) NOT NULL,
    weather_factor DECIMAL(4,3) NOT NULL DEFAULT 1.000,
    season_factor DECIMAL(4,3) NOT NULL DEFAULT 1.000,
    promo_factor DECIMAL(4,3) NOT NULL DEFAULT 1.000,
    competitor_factor DECIMAL(4,3) NOT NULL DEFAULT 1.000,
    adjusted_demand DECIMAL(12,2) NOT NULL,
    actual_sales DECIMAL(12,2) NULL,
    coverage_score DECIMAL(4,3) NOT NULL DEFAULT 0.000,
    gap_score DECIMAL(4,3) NOT NULL DEFAULT 0.000,
    opportunity_value DECIMAL(14,2) NOT NULL DEFAULT 0.00,
    data_quality_score DECIMAL(4,3) NOT NULL DEFAULT 1.000,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_demand_region_product_date (region_id, product_id, date),
    KEY idx_demand_region_date (region_id, date),
    KEY idx_demand_date (date),
    CONSTRAINT fk_demand_region FOREIGN KEY (region_id) REFERENCES geo_regions(id),
    CONSTRAINT fk_demand_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Demand estimation snapshots with factors';

CREATE TABLE IF NOT EXISTS gap_alerts (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    region_id VARCHAR(36) NOT NULL,
    product_id VARCHAR(36) NULL,
    gap_type ENUM('demand_gap','coverage_gap','supply_gap','market_share_gap') NOT NULL,
    severity ENUM('low','medium','high','critical') NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT NULL,
    expected_demand DECIMAL(12,2) NOT NULL,
    actual_value DECIMAL(12,2) NOT NULL,
    gap_pct DECIMAL(6,2) NOT NULL,
    opportunity_value DECIMAL(14,2) NOT NULL DEFAULT 0.00,
    is_resolved BOOLEAN NOT NULL DEFAULT FALSE,
    resolved_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_gap_region (region_id),
    KEY idx_gap_type_severity (gap_type, severity),
    KEY idx_gap_resolved (is_resolved),
    CONSTRAINT fk_gap_region FOREIGN KEY (region_id) REFERENCES geo_regions(id),
    CONSTRAINT fk_gap_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Detected demand and coverage gaps';

CREATE TABLE IF NOT EXISTS competitors (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    brand VARCHAR(100) NOT NULL,
    category ENUM('beverages','snacks','dairy','personal_care','home_care','staples','confectionery','frozen','bakery','other') NOT NULL,
    product_id VARCHAR(36) NULL COMMENT 'Our competing product',
    region_id VARCHAR(36) NULL,
    market_share_pct DECIMAL(6,3) NOT NULL DEFAULT 0.000,
    avg_price DECIMAL(10,2) NULL,
    distribution_score DECIMAL(4,3) NOT NULL DEFAULT 0.000,
    ecommerce_rating DECIMAL(3,2) NULL,
    ecommerce_reviews_count INT NOT NULL DEFAULT 0,
    quick_commerce_available BOOLEAN NOT NULL DEFAULT FALSE,
    stock_availability_pct DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    data_source ENUM('ecommerce','quick_commerce','field_survey','distributor','manual') NOT NULL DEFAULT 'manual',
    scraped_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_competitor_category (category),
    KEY idx_competitor_region (region_id),
    CONSTRAINT fk_competitor_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL,
    CONSTRAINT fk_competitor_region FOREIGN KEY (region_id) REFERENCES geo_regions(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Competitor intelligence data';

CREATE TABLE IF NOT EXISTS ai_insights (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    region_id VARCHAR(36) NOT NULL,
    product_id VARCHAR(36) NULL,
    insight_type ENUM('demand_gap','coverage_issue','competitor_threat','opportunity','supply_issue','seasonality','price_anomaly') NOT NULL,
    title VARCHAR(500) NOT NULL,
    summary TEXT NOT NULL,
    why_analysis TEXT NULL,
    action_recommended TEXT NULL,
    expected_impact_pct DECIMAL(6,2) NULL,
    confidence_score DECIMAL(4,3) NOT NULL DEFAULT 0.800,
    is_applied BOOLEAN NOT NULL DEFAULT FALSE,
    applied_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_insight_region (region_id),
    KEY idx_insight_type (insight_type),
    CONSTRAINT fk_insight_region FOREIGN KEY (region_id) REFERENCES geo_regions(id),
    CONSTRAINT fk_insight_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='AI-generated demand intelligence insights';

CREATE TABLE IF NOT EXISTS action_tasks (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    description TEXT NULL,
    region_id VARCHAR(36) NULL,
    product_id VARCHAR(36) NULL,
    insight_id VARCHAR(36) NULL,
    assignee_id VARCHAR(36) NULL,
    status ENUM('pending','in_progress','completed','cancelled') NOT NULL DEFAULT 'pending',
    priority ENUM('low','medium','high','critical') NOT NULL DEFAULT 'medium',
    due_date DATE NULL,
    completed_at TIMESTAMP NULL,
    result_notes TEXT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    KEY idx_task_region (region_id),
    KEY idx_task_assignee (assignee_id),
    KEY idx_task_status (status),
    CONSTRAINT fk_task_region FOREIGN KEY (region_id) REFERENCES geo_regions(id) ON DELETE SET NULL,
    CONSTRAINT fk_task_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL,
    CONSTRAINT fk_task_insight FOREIGN KEY (insight_id) REFERENCES ai_insights(id) ON DELETE SET NULL,
    CONSTRAINT fk_task_assignee FOREIGN KEY (assignee_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Action tasks generated from insights';

CREATE TABLE IF NOT EXISTS promotions (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    product_id VARCHAR(36) NOT NULL,
    region_id VARCHAR(36) NULL,
    name VARCHAR(255) NOT NULL,
    promotion_type ENUM('discount','bundle','visibility','scheme') NOT NULL,
    discount_pct DECIMAL(5,2) NULL,
    bundle_description TEXT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    expected_lift_pct DECIMAL(6,2) NOT NULL DEFAULT 0.00,
    actual_lift_pct DECIMAL(6,2) NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_promo_product (product_id),
    KEY idx_promo_region (region_id),
    KEY idx_promo_active (is_active),
    CONSTRAINT fk_promo_product FOREIGN KEY (product_id) REFERENCES products(id),
    CONSTRAINT fk_promo_region FOREIGN KEY (region_id) REFERENCES geo_regions(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Product promotions and campaigns';

CREATE TABLE IF NOT EXISTS weather_data (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    region_id VARCHAR(36) NOT NULL,
    date DATE NOT NULL,
    temperature_max DECIMAL(5,2) NULL,
    temperature_min DECIMAL(5,2) NULL,
    rainfall_mm DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    humidity_pct DECIMAL(5,2) NULL,
    weather_type ENUM('sunny','cloudy','rainy','stormy','cold','hot') NOT NULL DEFAULT 'sunny',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_weather_region_date (region_id, date),
    CONSTRAINT fk_weather_region FOREIGN KEY (region_id) REFERENCES geo_regions(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Regional weather data for demand adjustment';

CREATE TABLE IF NOT EXISTS audit_logs (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    user_id VARCHAR(36) NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100) NULL,
    resource_id VARCHAR(36) NULL,
    details JSON NULL,
    ip_address VARCHAR(45) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_audit_user (user_id),
    KEY idx_audit_resource (resource_type, resource_id),
    KEY idx_audit_created (created_at),
    CONSTRAINT fk_audit_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='System audit trail';

CREATE TABLE IF NOT EXISTS ingestion_jobs (
    id VARCHAR(36) NOT NULL PRIMARY KEY,
    job_type VARCHAR(100) NOT NULL,
    status ENUM('pending','running','success','failed','partial') NOT NULL DEFAULT 'pending',
    source VARCHAR(255) NULL,
    records_processed INT NOT NULL DEFAULT 0,
    records_failed INT NOT NULL DEFAULT 0,
    error_message TEXT NULL,
    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_ingestion_type (job_type),
    KEY idx_ingestion_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='Data ingestion job tracking';
