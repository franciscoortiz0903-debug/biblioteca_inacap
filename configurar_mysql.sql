-- ALTERNATIVA MANUAL: el iniciador (iniciar.bat) ya hace esto solo.
-- WampServer -> phpMyAdmin (http://localhost/phpmyadmin) -> pestaña SQL, conectado como root.
-- Reemplaza CAMBIAR_ESTA_CLAVE por una contraseña fuerte y usa la MISMA en DB_PASSWORD del archivo .env.
CREATE DATABASE IF NOT EXISTS biblioteca CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'biblioteca_app'@'localhost' IDENTIFIED BY 'CAMBIAR_ESTA_CLAVE';
CREATE USER IF NOT EXISTS 'biblioteca_app'@'127.0.0.1' IDENTIFIED BY 'CAMBIAR_ESTA_CLAVE';

GRANT ALL PRIVILEGES ON biblioteca.* TO 'biblioteca_app'@'localhost';
GRANT ALL PRIVILEGES ON biblioteca.* TO 'biblioteca_app'@'127.0.0.1';

-- Permite que pytest cree y borre la base temporal test_biblioteca.
GRANT ALL PRIVILEGES ON `test\_biblioteca`.* TO 'biblioteca_app'@'localhost';
GRANT ALL PRIVILEGES ON `test\_biblioteca`.* TO 'biblioteca_app'@'127.0.0.1';
