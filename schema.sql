CREATE TABLE IF NOT EXISTS productos (
  id INTEGER PRIMARY KEY, nombre TEXT UNIQUE NOT NULL,
  categoria TEXT NOT NULL, precio REAL NOT NULL);
CREATE TABLE IF NOT EXISTS mensajes (
  id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, contacto TEXT NOT NULL,
  mensaje TEXT NOT NULL, fecha TEXT DEFAULT CURRENT_TIMESTAMP);
WITH ejemplo(nombre,categoria,precio) AS (VALUES
 ('Socket base 5 pines con cables para relay 40 A EA-25','Relés',2.25),
 ('Ventilador 120 VAC metálico 120x120x38 mm VN-583','Ventiladores',9.50),
 ('Parlante SNEO15/alt20300 15" 8 ohm bobina 2"','Parlantes',48.00),
 ('Parlante Studio Z NSCE-1550 15" 500 W 8 ohm','Parlantes',62.00),
 ('Kit PK-1500PS para amplificador 1500 W AWG8 azul','Cables y kits',24.00),
 ('Tenaza TO-244 para electricista 6"','Herramientas',4.50),
 ('Tenaza 22609/22674 de 8" para electricista','Herramientas',6.25))
INSERT INTO productos (nombre,categoria,precio)
SELECT * FROM ejemplo WHERE NOT EXISTS (SELECT 1 FROM productos);
CREATE TABLE IF NOT EXISTS usuarios (
  id INTEGER PRIMARY KEY, nombre TEXT NOT NULL,
  correo TEXT UNIQUE NOT NULL, clave TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS admins (usuario_id INTEGER PRIMARY KEY);
CREATE TABLE IF NOT EXISTS fotos (producto_id INTEGER PRIMARY KEY, archivo TEXT NOT NULL);
INSERT OR IGNORE INTO fotos SELECT id,'cat1.jpg' FROM productos WHERE nombre LIKE 'Socket base%';
INSERT OR IGNORE INTO fotos SELECT id,'cat2.jpg' FROM productos WHERE nombre LIKE 'Ventilador 120%';
INSERT OR IGNORE INTO fotos SELECT id,'cat3.jpg' FROM productos WHERE nombre LIKE 'Parlante SNEO%';
INSERT OR IGNORE INTO fotos SELECT id,'cat4.jpg' FROM productos WHERE nombre LIKE 'Parlante Studio%';
INSERT OR IGNORE INTO fotos SELECT id,'cat5.jpg' FROM productos WHERE nombre LIKE 'Kit PK-1500PS%';
INSERT OR IGNORE INTO fotos SELECT id,'cat6.jpg' FROM productos WHERE nombre LIKE 'Tenaza TO-244%';
CREATE TABLE IF NOT EXISTS imagenes (archivo TEXT PRIMARY KEY, datos BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS ajustes (nombre TEXT PRIMARY KEY, valor TEXT NOT NULL);
