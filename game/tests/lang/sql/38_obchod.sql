-- Typický úkol: inventář a objednávky
CREATE TABLE product (id INTEGER PRIMARY KEY, name TEXT NOT NULL, price REAL NOT NULL, stock INTEGER NOT NULL CHECK (stock >= 0));
CREATE TABLE orders (id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES product (id), qty INTEGER NOT NULL DEFAULT 1, who TEXT);
CREATE TRIGGER sell AFTER INSERT ON orders BEGIN UPDATE product SET stock = stock - NEW.qty WHERE id = NEW.product_id; END;
INSERT INTO product (name, price, stock) VALUES ('lektvar', 2.5, 10), ('svitek', 7, 3), ('hůlka', 49.99, 1);
INSERT INTO orders (product_id, qty, who) VALUES (1, 4, 'Ada'), (2, 1, 'Bor'), (1, 2, 'Bor'), (3, 1, 'Ada');
SELECT name, stock FROM product;
SELECT who, sum(qty * price) AS celkem FROM orders JOIN product ON product.id = product_id GROUP BY who ORDER BY celkem DESC;
SELECT name FROM product WHERE id NOT IN (SELECT product_id FROM orders WHERE who = 'Ada');
SELECT p.name, coalesce(sum(o.qty), 0) FROM product p LEFT JOIN orders o ON o.product_id = p.id AND o.who = 'Bor' GROUP BY p.id;
UPDATE product SET price = round(price * 1.1, 2) WHERE stock = 0;
SELECT name, price FROM product ORDER BY price DESC;
SELECT who, name, qty, sum(qty) OVER (PARTITION BY who ORDER BY o.id) FROM orders o JOIN product p ON p.id = o.product_id ORDER BY o.id;
