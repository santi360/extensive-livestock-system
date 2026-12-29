-- Esquema reconstruido a partir de las consultas de app.py, api2.py y las plantillas.
-- No es el volcado original: si tienes tu .sql, compara los tipos y usa el tuyo.
CREATE DATABASE IF NOT EXISTS sitio CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE sitio;

-- El orden de las columnas importa: app.py usa SELECT * y lee por posición.
CREATE TABLE IF NOT EXISTS usuarios (
  nombre VARCHAR(100) NOT NULL,
  apellidos VARCHAR(100) NOT NULL,
  correo VARCHAR(190) NOT NULL PRIMARY KEY,
  `contraseña` VARCHAR(255) NOT NULL,
  codigo_verificacion VARCHAR(64),
  verificado TINYINT(1) NOT NULL DEFAULT 0,
  rol VARCHAR(30) NOT NULL
);

CREATE TABLE IF NOT EXISTS tokens_recuperacion (
  id INT AUTO_INCREMENT PRIMARY KEY,
  correo VARCHAR(190) NOT NULL,
  token VARCHAR(64) NOT NULL,
  expiracion DATETIME NOT NULL
);

CREATE TABLE IF NOT EXISTS datos_vacas2 (
  Id_etiqueta VARCHAR(50) NOT NULL PRIMARY KEY,
  Latitud DOUBLE NOT NULL,
  Longitud DOUBLE NOT NULL,
  Temperatura DOUBLE NOT NULL
);

CREATE TABLE IF NOT EXISTS historial_movimientos_vacas (
  Id_etiqueta VARCHAR(50) NOT NULL,
  Latitud DOUBLE NOT NULL,
  Longitud DOUBLE NOT NULL,
  Temperatura DOUBLE NOT NULL,
  Fecha DATETIME NOT NULL
);

CREATE TABLE IF NOT EXISTS alarma (
  nombre_alerta VARCHAR(150) NOT NULL,
  etiqueta VARCHAR(50) NOT NULL,
  fecha_hora DATETIME NOT NULL,
  desactivar TINYINT(1) NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS alerta (
  id_contacto INT AUTO_INCREMENT PRIMARY KEY,
  Nombre VARCHAR(100),
  Correo VARCHAR(190),
  `Teléfono` VARCHAR(30),
  WhatsApp VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS alerta_regla (
  id_regla INT AUTO_INCREMENT PRIMARY KEY,
  `Nombre de la regla` VARCHAR(100),
  Tipo_de_alerta VARCHAR(30),
  Contacto VARCHAR(190)
);

-- Solo `ID Etiqueta` aparece en el código; los otros nombres salen de la tabla de etiquetas.html.
CREATE TABLE IF NOT EXISTS historyceres (
  `ID Etiqueta` VARCHAR(50) NOT NULL,
  `Fecha De Envio` DATETIME,
  Latitud DOUBLE,
  Longitud DOUBLE,
  `Precisión` DOUBLE,
  Temperatura DOUBLE,
  `Acelerómetro` DOUBLE,
  `Categoría` VARCHAR(50),
  Distancia DOUBLE,
  `Velocidad Promedio` DOUBLE
);

CREATE TABLE IF NOT EXISTS datosa (
  `ID Etiqueta` VARCHAR(50) NOT NULL,
  Raza VARCHAR(50),
  `Fecha De Nacimiento` DATE,
  `Peso Actual` DOUBLE,
  `Tipo Alimentación` VARCHAR(100),
  `producción de leche` DOUBLE,
  Consumo DOUBLE,
  Sexo VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS `conexión_etiqueta` (
  `ID Etiqueta` VARCHAR(50) NOT NULL,
  `Tipo de Sensor` VARCHAR(50),
  `Nombre De Sensor` VARCHAR(100),
  `URL Sensor` VARCHAR(255),
  RFID VARCHAR(100)
);
