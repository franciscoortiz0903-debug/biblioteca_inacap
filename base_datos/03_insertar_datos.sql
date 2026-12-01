-- ============================================================================
-- 3. INSERCIÓN DE DATOS INICIALES DE PRUEBA
-- ============================================================================
-- Ejecuta este archivo después de crear la base de datos y las tablas.

USE biblioteca_inacap;

-- Insertar Categorías
INSERT INTO categorias (nombre, descripcion) VALUES
('Ciberseguridad', 'Libros sobre seguridad informática, redes, pentesting y criptografía'),
('Programación', 'Desarrollo de software, Python, bases de datos y algoritmos'),
('Redes y Telecomunicaciones', 'Infraestructura de red, routing, switching y protocolos');

-- Insertar Usuarios de ejemplo
INSERT INTO usuarios (rut, nombre, apellido, email, rol, activo) VALUES
('11.111.111-1', 'Administrador', 'Sistema', 'admin@inacapmail.cl', 'admin', TRUE),
('12.345.678-9', 'Camila', 'Soto', 'camila.soto@inacap.cl', 'bibliotecario', TRUE),
('21.456.789-0', 'Jeremias', 'Reyes', 'jeremias.reyes@inacapmail.cl', 'estudiante', TRUE);

-- Insertar Libros de ejemplo
INSERT INTO libros (isbn, titulo, autor, editorial, anio_publicacion, stock_total, stock_disponible, categoria_id) VALUES
('978-0134685991', 'Effective Python', 'Brett Slatkin', 'Addison-Wesley', 2019, 5, 5, 2),
('978-1593275648', 'The Web Application Hacker''s Handbook', 'Dafydd Stuttard', 'Wiley', 2011, 3, 2, 1),
('978-0133594140', 'Computer Networking: A Top-Down Approach', 'James Kurose', 'Pearson', 2020, 4, 4, 3);

-- Insertar un Préstamo de prueba
INSERT INTO prestamos (usuario_id, libro_id, fecha_devolucion_esperada, estado) VALUES
(3, 2, DATE_ADD(CURDATE(), INTERVAL 7 DAY), 'activo');
