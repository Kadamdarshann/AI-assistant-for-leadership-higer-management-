INSERT INTO customer (
    customer_id,
    customer_name,
    mobile_number,
    email,
    invoice_number,
    order_id,
    order_date
) VALUES
    (1, 'Aarav Mehta', '9876543210', 'aarav.mehta@example.com', 'INV-2026-0001', 'ORD-2026-0001', '2026-01-15'),
    (2, 'Priya Sharma', '9876501234', 'priya.sharma@example.com', 'INV-2026-0002', 'ORD-2026-0002', '2026-02-03'),
    (3, 'Rohan Iyer', '9876512345', 'rohan.iyer@example.com', 'INV-2026-0003', 'ORD-2026-0003', '2026-03-19'),
    (4, 'Neha Kapoor', '9876523456', 'neha.kapoor@example.com', 'INV-2026-0004', 'ORD-2026-0004', '2026-04-05'),
    (5, 'Vikram Rao', '9876534567', 'vikram.rao@example.com', 'INV-2026-0005', 'ORD-2026-0005', '2026-04-22'),
    (6, 'Ananya Das', '9876545678', 'ananya.das@example.com', 'INV-2026-0006', 'ORD-2026-0006', '2026-05-11'),
    (7, 'Karan Malhotra', '9876556789', 'karan.malhotra@example.com', 'INV-2026-0007', 'ORD-2026-0007', '2026-05-28'),
    (8, 'Meera Nair', '9876567890', 'meera.nair@example.com', 'INV-2026-0008', 'ORD-2026-0008', '2026-06-09'),
    (9, 'Siddharth Jain', '9876578901', 'siddharth.jain@example.com', 'INV-2026-0009', 'ORD-2026-0009', '2026-06-17'),
    (10, 'Isha Verma', '9876589012', 'isha.verma@example.com', 'INV-2026-0010', 'ORD-2026-0010', '2026-06-25');

INSERT INTO sales (
    sale_id,
    customer_id,
    product_id,
    product_name,
    product_category,
    quantity,
    unit_price,
    total_price,
    sale_date
) VALUES
    (1, 1, 'PIZ-001', 'Margherita Pizza', 'Pizza', 2, 249.00, 498.00, '2026-01-15'),
    (2, 1, 'DRK-001', 'Pepsi 500ml', 'Drinks', 2, 60.00, 120.00, '2026-01-15'),
    (3, 2, 'PIZ-002', 'Farmhouse Pizza', 'Pizza', 1, 459.00, 459.00, '2026-02-03'),
    (4, 2, 'GBR-001', 'Garlic Breadsticks', 'Garlic Bread', 1, 149.00, 149.00, '2026-02-03'),
    (5, 3, 'PIZ-003', 'Chicken Dominator', 'Pizza', 2, 599.00, 1198.00, '2026-03-19'),
    (6, 3, 'DST-001', 'Choco Lava Cake', 'Desserts', 1, 109.00, 109.00, '2026-03-19'),
    (7, 4, 'CMB-001', 'Meal for Two Combo', 'Combos', 1, 899.00, 899.00, '2026-04-05'),
    (8, 4, 'DRK-001', 'Pepsi 500ml', 'Drinks', 2, 60.00, 120.00, '2026-04-05'),
    (9, 5, 'PIZ-002', 'Farmhouse Pizza', 'Pizza', 2, 459.00, 918.00, '2026-04-22'),
    (10, 5, 'DST-001', 'Choco Lava Cake', 'Desserts', 2, 109.00, 218.00, '2026-04-22'),
    (11, 6, 'PIZ-001', 'Margherita Pizza', 'Pizza', 1, 249.00, 249.00, '2026-05-11'),
    (12, 6, 'GBR-001', 'Garlic Breadsticks', 'Garlic Bread', 2, 149.00, 298.00, '2026-05-11'),
    (13, 7, 'PIZ-003', 'Chicken Dominator', 'Pizza', 1, 599.00, 599.00, '2026-05-28'),
    (14, 7, 'DRK-002', 'Iced Tea', 'Drinks', 1, 90.00, 90.00, '2026-05-28'),
    (15, 8, 'CMB-001', 'Meal for Two Combo', 'Combos', 2, 899.00, 1798.00, '2026-06-09'),
    (16, 8, 'DST-002', 'Butterscotch Mousse Cake', 'Desserts', 1, 129.00, 129.00, '2026-06-09'),
    (17, 9, 'PIZ-004', 'Veggie Paradise Pizza', 'Pizza', 1, 399.00, 399.00, '2026-06-17'),
    (18, 9, 'DRK-002', 'Iced Tea', 'Drinks', 2, 90.00, 180.00, '2026-06-17'),
    (19, 10, 'GBR-002', 'Stuffed Garlic Bread', 'Garlic Bread', 1, 169.00, 169.00, '2026-06-25'),
    (20, 10, 'DST-001', 'Choco Lava Cake', 'Desserts', 1, 109.00, 109.00, '2026-06-25');

INSERT INTO feedback (
    feedback_id,
    customer_id,
    order_id,
    product_id,
    rating,
    comment,
    feedback_date
) VALUES
    (1, 2, 'ORD-2026-0002', 'PIZ-002', 5, 'Fresh toppings, cheese pull and crust was amazing!', '2026-02-04'),
    (2, 5, 'ORD-2026-0005', 'PIZ-002', 5, 'Favorite pizza every weekend, perfectly baked.', '2026-04-23'),
    (3, 4, 'ORD-2026-0004', 'CMB-001', 5, 'Super value for two and hot delivery.', '2026-04-06'),
    (4, 8, 'ORD-2026-0008', 'CMB-001', 5, 'Great combo deal, kids loved it.', '2026-06-10'),
    (5, 3, 'ORD-2026-0003', 'PIZ-003', 4, 'Loaded with chicken, crust slightly thick.', '2026-03-20'),
    (6, 7, 'ORD-2026-0007', 'PIZ-003', 5, 'Best non-veg pizza on the menu.', '2026-05-29'),
    (7, 3, 'ORD-2026-0003', 'DST-001', 5, 'Molten chocolate center was warm and rich.', '2026-03-20'),
    (8, 10, 'ORD-2026-0010', 'DST-001', 5, 'Delicious sweet ending to the meal.', '2026-06-26'),
    (9, 8, 'ORD-2026-0008', 'DST-002', 2, 'Too sugary sweet and mousse texture was uneven.', '2026-06-10'),
    (10, 1, 'ORD-2026-0001', 'PIZ-001', 4, 'Classic taste, arrived in under 25 minutes.', '2026-01-16');


