-- ============================================================================
-- 1. CREACIÓN DE USUARIO ADMINISTRADOR PARA LA BASE DE DATOS
-- ============================================================================
-- Ejecuta este bloque primero como usuario 'root' en MySQL.
-- Asegúrate de que el usuario y contraseña coincidan con tu archivo .env

CREATE USER IF NOT EXISTS 'admin_biblioteca'@'localhost' IDENTIFIED BY 'CAMBIAR_ESTA_CLAVE';

GRANT ALL PRIVILEGES ON biblioteca_inacap.* TO 'admin_biblioteca'@'localhost';

FLUSH PRIVILEGES;
