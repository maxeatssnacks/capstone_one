CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(100) NOT NULL,
    password VARCHAR(100) NOT NULL,
    image_url VARCHAR(250) DEFAULT ''
);

CREATE TABLE assets (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    ticker VARCHAR(100) NOT NULL,
    address VARCHAR(100),
    price FLOAT
);

CREATE TABLE users_assets (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    asset_id INTEGER NOT NULL,
    amount FLOAT,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (asset_id) REFERENCES assets(id)
);

INSERT INTO assets (id, name, ticker, address, price) VALUES
(1, 'Jeo Boden', 'BODEN', '3psH1Mj1f7yUfaD5gh6Zj7epE8hhrMkMETgv5TshQA4o', 1.0),
(2, 'dogwifhat', '$WIF', 'EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm', 1.0),
(3, 'Bitcoin', 'BTC', '3NZ9JMVBmGAqocybic2c7LQCJScmgsAZ6vQqTDzcqmJh', 1.0),
(4, 'Solana', 'SOL', '0xD31a59c85aE9D8edEFeC411D448f90841571b89c', 1.0),
(5, 'Ethereum', 'ETH', '7vfCXTUXx5WJV5JADk17DUJ4ksgau7utNKj4b963voxs', 1.0),
(6, 'USDC', 'USDC', 'A9mUU4qviSctJVPJdBJWkb28deg915LYJKrzQ19ji3FM', 1.0),
(7, 'Boomer', 'Boomer', '7jmaTFBooHkaSrBJDftu3LcK85KPtqWTCaFZCDxQV7ZW', 1.0);
