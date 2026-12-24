# Uso: python crear_admin.py correo@ejemplo.com  (regístrese primero en la página)
import sys
from app import conectar

if len(sys.argv) != 2:
    sys.exit("Escriba: python crear_admin.py su@correo.com")
with conectar() as con:
    u = con.execute("SELECT id FROM usuarios WHERE correo = ?", (sys.argv[1].lower(),)).fetchone()
    if not u:
        sys.exit("Ese correo no está registrado.")
    con.execute("INSERT OR IGNORE INTO admins VALUES (?)", (u["id"],))
print("Listo, ya es administrador.")
