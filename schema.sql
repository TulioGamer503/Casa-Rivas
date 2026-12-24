CREATE TABLE IF NOT EXISTS productos (
  id INTEGER PRIMARY KEY, nombre TEXT UNIQUE NOT NULL,
  categoria TEXT NOT NULL, precio REAL NOT NULL);
CREATE TABLE IF NOT EXISTS mensajes (
  id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, contacto TEXT NOT NULL,
  mensaje TEXT NOT NULL, fecha TEXT DEFAULT CURRENT_TIMESTAMP);
WITH ejemplo(nombre,categoria,precio) AS (VALUES
 ('Socket base 5 pines con cables para relay 40 A','Relés',2.25),
 ('Relay automotriz 12 V 40 A 5 pines','Relés',1.75),
 ('Ventilador metálico 120 VAC 120x120x38 mm VN-583','Ventiladores',9.50),
 ('Ventilador 12 VDC 80x80 mm','Ventiladores',3.50),
 ('Parlante 15" SNEO15 8 ohm bobina 2"','Parlantes',48.00),
 ('Parlante Studio Z NSCE-1550 15" 500 W 8 ohm','Parlantes',62.00),
 ('Kit PK-1500PS para amplificador 1500 W AWG8 azul','Cables y kits',24.00),
 ('Cable para parlante calibre 16 (metro)','Cables y kits',0.75),
 ('Tenaza TO-244 para electricista 6"','Herramientas',4.50),
 ('Tenaza para electricista 8"','Herramientas',6.25),
 ('Cautín de 40 W','Herramientas',6.50))
INSERT INTO productos (nombre,categoria,precio)
SELECT * FROM ejemplo WHERE NOT EXISTS (SELECT 1 FROM productos);
CREATE TABLE IF NOT EXISTS usuarios (
  id INTEGER PRIMARY KEY, nombre TEXT NOT NULL,
  correo TEXT UNIQUE NOT NULL, clave TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS admins (usuario_id INTEGER PRIMARY KEY);
CREATE TABLE IF NOT EXISTS fotos (producto_id INTEGER PRIMARY KEY, archivo TEXT NOT NULL);
