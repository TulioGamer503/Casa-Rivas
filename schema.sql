CREATE TABLE IF NOT EXISTS productos (
  id INTEGER PRIMARY KEY, nombre TEXT UNIQUE NOT NULL,
  categoria TEXT NOT NULL, precio REAL NOT NULL);
CREATE TABLE IF NOT EXISTS mensajes (
  id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, contacto TEXT NOT NULL,
  mensaje TEXT NOT NULL, fecha TEXT DEFAULT CURRENT_TIMESTAMP);
WITH ejemplo(nombre,categoria,precio) AS (VALUES
 ('Martillo de uña 16 oz','Herramientas',7.50),
 ('Juego de 6 destornilladores','Herramientas',9.25),
 ('Taladro percutor 1/2"','Herramientas',54.90),
 ('Cemento gris 42.5 kg','Construcción',9.10),
 ('Varilla de hierro 3/8"','Construcción',4.75),
 ('Pintura látex blanca 1 gal','Pintura',16.50),
 ('Brocha de 3"','Pintura',2.25),
 ('Tubo PVC 1/2" x 6 m','Plomería',3.80),
 ('Llave de chorro','Plomería',4.40),
 ('Foco LED 9 W','Electricidad',1.60),
 ('Cable THHN #12 (metro)','Electricidad',0.65))
INSERT INTO productos (nombre,categoria,precio)
SELECT * FROM ejemplo WHERE NOT EXISTS (SELECT 1 FROM productos);
CREATE TABLE IF NOT EXISTS usuarios (
  id INTEGER PRIMARY KEY, nombre TEXT NOT NULL,
  correo TEXT UNIQUE NOT NULL, clave TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS admins (usuario_id INTEGER PRIMARY KEY);
CREATE TABLE IF NOT EXISTS fotos (producto_id INTEGER PRIMARY KEY, archivo TEXT NOT NULL);
