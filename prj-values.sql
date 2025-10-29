PRAGMA foreign_keys = ON;

-- Users
INSERT INTO users(uid, pwd, role) VALUES
  (1, 'password1', 'customer'),
  (2, 'password2', 'customer'),
  (3, 'password3', 'sales'),
  (4, 'pw4', 'customer');

-- Customers (cid references users.uid)
INSERT INTO customers(cid, name, email) VALUES
  (1, 'Erik','erik@example.com'),
  (2, 'Emily', 'emily@example.com'),
  (4, 'Ethan', 'ethan@example.com');

-- Products
INSERT INTO products(pid, name, category, price, stock_count, descr) VALUES
  (101, 'Laptop', 'Electronics', 1200.00, 10, 'High performance laptop'),
  (102, 'Headphones', 'Electronics', 150.00, 50, 'Noise-cancelling headphones'),
  (103, 'Coffee Maker', 'Home Appliances', 80.00, 20, '12-cup programmable coffee maker'),
  (104, 'Toothpaste', 'Hygiene', 5.00, 6, 'Whitening toothpaste'),
  (105, 'Deoderant', 'Hygiene', 3.50, 31, 'Deoderant that masks that smell with tiger power'),
  (106, 'Toilet Paper', 'Hygiene', 20.99, 100, '12 pack of toilet paper'),
  (107, 'Laptop2', 'Electronics', 1200.00, 10, 'High performance laptop2'),
  (108, 'Laptop3', 'Electronics', 1200.00, 10, 'High performance laptop3'),
  (109, 'Laptop4', 'Electronics', 1200.00, 10, 'High performance laptop4'),
  (110, 'Laptop5', 'Electronics', 1200.00, 10, 'SLOW performance laptop5'),
  (111, 'Laptop6', 'Electronics', 1200.00, 10, 'SLOW performance laptop'),
  (112, 'Laptop7', 'Electronics', 1200.00, 10, 'SLOW performance laptop');


-- Sessions
INSERT INTO sessions(cid, sessionNo, start_time, end_time) VALUES
  (1, 1, '2025-09-01 09:00:00', '2025-09-01 10:15:00'),
  (2, 1, '2025-09-05 14:00:00', '2025-09-05 15:30:00'),
  (4, 1, '2025-10-28 14:00:00', '2025-10-28 14:00:00');

-- Viewed products
INSERT INTO viewedProduct(cid, sessionNo, ts, pid) VALUES
  (1, 1, '2025-09-01 09:10:00', 101),
  (1, 1, '2025-09-01 09:20:00', 102),
  (2, 1, '2025-09-05 14:10:00', 103);

-- Searches
INSERT INTO search(cid, sessionNo, ts, query) VALUES
  (1, 1, '2025-09-01 09:30:00', 'best noise cancelling headphones'),
  (2, 1, '2025-09-05 14:25:00', 'coffee maker under 100');

-- Cart (qty present in your schema)
INSERT INTO cart(cid, sessionNo, pid, qty) VALUES
  (1, 1, 102, 2),   -- Erik adds 2x Headphones
  (2, 1, 103, 1);   -- Emily adds 1x Coffee Maker

-- Orders (FK (cid,sessionNo) -> sessions)
INSERT INTO orders(ono, cid, sessionNo, odate, shipping_address) VALUES
  (9001, 1, 1, '2025-09-01', '123 Main St, Edmonton'),
  (9002, 2, 1, '2025-09-05', '456 Pine Ave, Calgary');
  
-- Orderlines
INSERT INTO orderlines(ono, lineNo, pid, qty, uprice) VALUES
  (9001, 1, 101, 1, 1200.00),  -- Erik: Laptop
  (9001, 2, 102, 2,  150.00),  -- Erik: 2 Headphones
  (9002, 1, 103, 1,   80.00);  -- Emily: Coffee Maker

-- Data for testing view past orders
INSERT INTO orders(ono, cid, sessionNo, odate, shipping_address) VALUES
  (9003, 4, 1, '2025-10-28', '123 onetwothree St, Edmonton'),
  (9004, 4, 1, '2025-10-28', '123 onetwothree St, Edmonton'),
  (9005, 4, 1, '2025-10-28', '123 onetwothree St, Edmonton'),
  (9006, 4, 1, '2025-10-28', '123 onetwothree St, Edmonton'),
  (9007, 4, 1, '2025-10-28', '123 onetwothree St, Edmonton'),
  (9008, 4, 1, '2025-10-28', '123 onetwothree St, Edmonton');

INSERT INTO orderlines(ono, lineNo, pid, qty, uprice) VALUES
  (9003, 1, 101, 2, 20.00),
  (9003, 2, 102, 1, 25.00),
  (9003, 3, 103, 2, 44.00),
  (9003, 4, 104, 2, 50.00),
  (9003, 5, 105, 2, 11.00),
  (9003, 6, 106, 4, 13.00),
  (9003, 7, 107, 2, 12.00),
  (9003, 8, 108, 1, 11.00),
  (9004, 1, 101, 2, 20.00),
  (9005, 1, 101, 2, 20.00),
  (9006, 1, 101, 2, 20.00),
  (9007, 1, 101, 2, 20.00),
  (9008, 1, 101, 2, 20.00);
  (9003, 1, 1, '2025-10-19', '123 Main St, Edmonton'),
  (9004, 2, 1, '2025-10-21', '456 Pine Ave, Calgary'),
  (9005, 1, 1, '2025-10-22', '123 Main St, Edmonton'),
  (9006, 2, 1, '2025-10-24', '456 Pine Ave, Calgary');

-- Orderlines
-- discount is a *rate*: 0.10 means 10% off that line.
INSERT INTO orderlines(ono, lineNo, pid, qty, uprice, discount) VALUES
  -- 9003 (Erik) 2025-10-19
  (9003, 1, 102, 1, 150.00, 0.00),   -- Headphones
  (9003, 2, 104, 2,   5.00,  0.10),  -- Toothpaste, 10% off each

  -- 9004 (Emily) 2025-10-21
  (9004, 1, 103, 1,  80.00, 0.00),   -- Coffee Maker
  (9004, 2, 106, 1,  20.99, 0.00),   -- Toilet Paper

  -- 9005 (Erik) 2025-10-22
  (9005, 1, 101, 1, 1200.00, 0.05),  -- Laptop, 5% off
  (9005, 2, 112, 1, 1200.00, 0.15),  -- Laptop7, 15% off

  -- 9006 (Emily) 2025-10-24
  (9006, 1, 105, 3,   3.50,  0.00),  -- Deodorant x3
  (9006, 2, 102, 2, 150.00, 0.10);   -- Headphones x2, 10% off
