
CREATE DATABASE IF NOT EXISTS biblioteca_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_spanish_ci;

USE biblioteca_db;

CREATE TABLE IF NOT EXISTS cuentas (
    id_cuenta    INT          NOT NULL AUTO_INCREMENT,
    username     VARCHAR(50)  NOT NULL UNIQUE,
    password     VARCHAR(255) NOT NULL,
    rol          ENUM('admin', 'bibliotecario', 'lector') NOT NULL DEFAULT 'lector',
    id_usuario   INT,
    activo       BOOLEAN      DEFAULT 1,
    fecha_reg    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    ultimo_login DATETIME,

    PRIMARY KEY (id_cuenta),
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE SET NULL
);

INSERT INTO cuentas (username, password, rol, id_usuario) VALUES
('admin',        SHA2('admin123',   256), 'admin',         NULL),
('bibliotecario',SHA2('biblio123',  256), 'bibliotecario', NULL),
('lector01',     SHA2('lector123',  256), 'lector',        1),
('lector02',     SHA2('lector456',  256), 'lector',        2);

CREATE TABLE IF NOT EXISTS libros (
    id_libro     INT          NOT NULL AUTO_INCREMENT,
    isbn         VARCHAR(20)  NOT NULL UNIQUE,
    titulo       VARCHAR(200) NOT NULL,
    autor        VARCHAR(150) NOT NULL,
    editorial    VARCHAR(100),
    anio_pub     INT,
    num_paginas  INT,
    stock_total  INT          NOT NULL DEFAULT 1,
    stock_disp   INT          NOT NULL DEFAULT 1,
    fecha_reg    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    activo       BOOLEAN      DEFAULT 1,

    PRIMARY KEY (id_libro),
    CONSTRAINT chk_stock CHECK (stock_disp >= 0 AND stock_disp <= stock_total),
    CONSTRAINT chk_anio  CHECK (anio_pub > 1400 AND anio_pub <= 2100),
    CONSTRAINT chk_pages CHECK (num_paginas > 0)
);
CREATE TABLE IF NOT EXISTS categorias (
    id_categoria  INT          NOT NULL AUTO_INCREMENT,
    nombre        VARCHAR(80)  NOT NULL UNIQUE,
    descripcion   VARCHAR(255),
    activo        BOOLEAN      DEFAULT 1,

    PRIMARY KEY (id_categoria)
);

CREATE TABLE IF NOT EXISTS libro_categoria (
    id_libro      INT NOT NULL,
    id_categoria  INT NOT NULL,

    PRIMARY KEY (id_libro, id_categoria),
    FOREIGN KEY (id_libro)     REFERENCES libros(id_libro)         ON DELETE CASCADE,
    FOREIGN KEY (id_categoria) REFERENCES categorias(id_categoria) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario   INT          NOT NULL AUTO_INCREMENT,
    dni          VARCHAR(20)  NOT NULL UNIQUE,
    nombres      VARCHAR(100) NOT NULL,
    apellidos    VARCHAR(100) NOT NULL,
    correo       VARCHAR(150) UNIQUE,
    telefono     VARCHAR(20),
    direccion    VARCHAR(255),
    fecha_nac    DATE,
    fecha_reg    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    activo       BOOLEAN      DEFAULT 1,

    PRIMARY KEY (id_usuario),
    CONSTRAINT chk_dni CHECK (LENGTH(dni) >= 8)
);

CREATE TABLE IF NOT EXISTS prestamos (
    id_prestamo   INT      NOT NULL AUTO_INCREMENT,
    id_usuario    INT      NOT NULL,
    id_libro      INT      NOT NULL,
    fecha_prestamo DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_limite  DATE     NOT NULL,
    fecha_devol   DATETIME,
    estado        ENUM('activo', 'devuelto', 'vencido') NOT NULL DEFAULT 'activo',
    observaciones VARCHAR(255),

    PRIMARY KEY (id_prestamo),
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE RESTRICT,
    FOREIGN KEY (id_libro)   REFERENCES libros(id_libro)     ON DELETE RESTRICT,

    CONSTRAINT chk_fecha CHECK (fecha_limite > fecha_prestamo)
);

CREATE TABLE IF NOT EXISTS multas (
    id_multa      INT          NOT NULL AUTO_INCREMENT,
    id_prestamo   INT          NOT NULL UNIQUE,
    id_usuario    INT          NOT NULL,
    monto         DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    fecha_gen     DATETIME     DEFAULT CURRENT_TIMESTAMP,
    fecha_pago    DATETIME,
    pagada        BOOLEAN      DEFAULT 0,
    observaciones VARCHAR(255),

    PRIMARY KEY (id_multa),
    FOREIGN KEY (id_prestamo) REFERENCES prestamos(id_prestamo) ON DELETE RESTRICT,
    FOREIGN KEY (id_usuario)  REFERENCES usuarios(id_usuario)   ON DELETE RESTRICT,

    CONSTRAINT chk_monto CHECK (monto >= 0)
);

INSERT INTO categorias (nombre, descripcion) VALUES
('Ciencia',       'Libros de ciencias naturales y exactas'),
('Historia',      'Libros de historia universal y local'),
('Literatura',    'Novelas, cuentos y poesía'),
('Tecnología',    'Programación, sistemas e ingeniería'),
('Filosofía',     'Pensamiento crítico y filosofía clásica'),
('Matemáticas',   'Álgebra, cálculo y estadística');

INSERT INTO libros (isbn, titulo, autor, editorial, anio_pub, num_paginas, stock_total, stock_disp) VALUES
('978-0-13-468599-1', 'Clean Code',                  'Robert C. Martin',  'Prentice Hall', 2008, 431, 3, 3),
('978-0-13-110362-7', 'The C Programming Language',  'Brian Kernighan',   'Prentice Hall', 1988, 272, 2, 2),
('978-0-20-163361-5', 'The Pragmatic Programmer',    'Andrew Hunt',       'Addison-Wesley',1999, 352, 2, 2),
('978-0-74-327381-5', 'Harry Potter y la piedra',    'J.K. Rowling',      'Salamandra',    1997, 309, 4, 4),
('978-8-49-700638-0', 'Cien años de soledad',        'Gabriel García',    'Sudamericana',  1967, 471, 3, 3),
('978-0-52-165719-2', 'Breve historia del tiempo',   'Stephen Hawking',   'Bantam Books',  1988, 212, 2, 2),
('978-8-43-760461-7', 'El nombre de la rosa',        'Umberto Eco',       'Lumen',         1980, 548, 2, 2),
('978-0-06-112008-4', 'To Kill a Mockingbird',       'Harper Lee',        'Harper Perennial',1960,281, 1, 1);

INSERT INTO libro_categoria (id_libro, id_categoria) VALUES
(1, 4),
(2, 4),
(3, 4),
(4, 3),
(5, 3),
(6, 1),
(7, 3),
(8, 3);

INSERT INTO usuarios (dni, nombres, apellidos, correo, telefono, direccion, fecha_nac) VALUES
('12345678', 'Carlos',    'Mamani Quispe',   'carlos.mamani@gmail.com',  '951234567', 'Av. El Sol 123, Puno',    '2000-03-15'),
('23456789', 'María',     'Flores Huanca',   'maria.flores@gmail.com',   '952345678', 'Jr. Lima 456, Puno',      '1998-07-22'),
('34567890', 'Juan',      'Quispe Apaza',    'juan.quispe@gmail.com',    '953456789', 'Calle Puno 789, Juliaca', '2001-11-08'),
('45678901', 'Ana',       'Condori Mamani',  'ana.condori@gmail.com',    '954567890', 'Av. Floral 321, Puno',    '1999-05-30'),
('56789012', 'Luis',      'Apaza Turpo',     'luis.apaza@gmail.com',     '955678901', 'Jr. Arequipa 654, Puno',  '2002-01-17'),
('67890123', 'Rosa',      'Turpo Calcina',   'rosa.turpo@gmail.com',     '956789012', 'Av. Simón 987, Puno',     '1997-09-04'),
('78901234', 'Pedro',     'Calcina Ramos',   'pedro.calcina@gmail.com',  '957890123', 'Calle Moquegua 111, Puno','2003-06-25'),
('89012345', 'Lucía',     'Ramos Villanueva','lucia.ramos@gmail.com',    '958901234', 'Jr. Tacna 222, Puno',     '2000-12-11');

INSERT INTO prestamos (id_usuario, id_libro, fecha_prestamo, fecha_limite, fecha_devol, estado) VALUES
(1, 1, '2025-05-01 09:00:00', '2025-05-15', '2025-05-14 10:00:00', 'devuelto'),
(2, 3, '2025-05-10 10:30:00', '2025-05-24', NULL,                  'vencido'),
(3, 5, '2025-05-20 11:00:00', '2025-06-03', NULL,                  'activo'),
(4, 2, '2025-05-22 09:30:00', '2025-06-05', NULL,                  'activo'),
(5, 6, '2025-04-15 08:00:00', '2025-04-29', '2025-04-28 16:00:00', 'devuelto'),
(6, 4, '2025-05-01 14:00:00', '2025-05-15', NULL,                  'vencido'),
(7, 7, '2025-06-01 10:00:00', '2025-06-15', NULL,                  'activo'),
(8, 8, '2025-06-02 11:30:00', '2025-06-16', NULL,                  'activo');

INSERT INTO multas (id_prestamo, id_usuario, monto, pagada) VALUES
(2, 2, 5.50, 0),
(6, 6, 8.00, 0);