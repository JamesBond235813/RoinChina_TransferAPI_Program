-- 数据库初始化建表SQL，兼容抵押贷线索信息对接接口字段
CREATE TABLE upstreams (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(64) NOT NULL,
    api_url VARCHAR(255),
    api_key VARCHAR(255),
    public_key TEXT,
    contact_info VARCHAR(255),
    status VARCHAR(16) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE customers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(64) NOT NULL,
    contact_info VARCHAR(255),
    callback_url VARCHAR(255),
    secret_key TEXT,
    status VARCHAR(16) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE data_records (
    id INT PRIMARY KEY AUTO_INCREMENT,
    upstream_id INT,
    api_code VARCHAR(64),
    appid VARCHAR(64),
    version VARCHAR(16),
    timestamp VARCHAR(32),
    sign_type VARCHAR(32),
    sign TEXT,
    encrypt VARCHAR(8),
    secret_key TEXT,
    data TEXT,
    data_json JSON,
    name VARCHAR(64),
    mobile VARCHAR(32),
    plate_no VARCHAR(32),
    purchase_type VARCHAR(16),
    province VARCHAR(32),
    city VARCHAR(32),
    request_id VARCHAR(128),
    status VARCHAR(16) DEFAULT 'received',
    received_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    remark VARCHAR(255),
    FOREIGN KEY (upstream_id) REFERENCES upstreams(id)
);

CREATE TABLE distribute_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    data_id INT,
    customer_id INT,
    distribute_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(16),
    response TEXT,
    price FLOAT,
    remark VARCHAR(255),
    FOREIGN KEY (data_id) REFERENCES data_records(id),
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE pricing_rules (
    id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT,
    data_type VARCHAR(64),
    price FLOAT,
    effective_from DATETIME,
    effective_to DATETIME,
    status VARCHAR(16) DEFAULT 'active',
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE settlements (
    id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT,
    period_start DATETIME,
    period_end DATETIME,
    total_count INT,
    total_amount FLOAT,
    status VARCHAR(16) DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    settled_at DATETIME,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE duplicate_records (
    id INT PRIMARY KEY AUTO_INCREMENT,
    mobile VARCHAR(32) NOT NULL,
    name VARCHAR(64),
    plate_no VARCHAR(32),
    province VARCHAR(32),
    city VARCHAR(32),
    upstream_id INT,
    request_id VARCHAR(128),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    remark VARCHAR(255)
);
