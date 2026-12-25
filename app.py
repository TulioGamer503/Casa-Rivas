import base64
import json
from pdf import crear_pdf
import mimetypes
import os
import urllib.error
import urllib.request
import secrets
import sqlite3
from basedatos import conectar, preparar
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, session, abort, send_from_directory, Response
from werkzeug.security import generate_password_hash, check_password_hash

BASE = Path(__file__).parent
DB = BASE / "ferreteria.db"
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # fotos de hasta 2 MB
FOTOS = BASE / "static" / "fotos"
FOTOS.mkdir(parents=True, exist_ok=True)

# Clave secreta para las sesiones: se crea sola la primera vez
CLAVE = BASE / "clave_secreta.txt"
if not CLAVE.exists():
    CLAVE.write_text(secrets.token_hex(32))
app.secret_key = CLAVE.read_text()
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

preparar()

def token():
    if "token" not in session:
        session["token"] = secrets.token_hex(16)
    return session["token"]

app.jinja_env.globals["token"] = token

# Rechaza formularios enviados desde otros sitios
@app.before_request
def revisar_token():
    if request.method == "POST" and request.form.get("token") != session.get("token", ""):
        abort(400)
    if request.method == "POST" and "token" not in session:
        abort(400)

def entrar(usuario_id, nombre):
    session.clear()
    session["usuario_id"] = usuario_id
    session["nombre"] = nombre

@app.route("/registro", methods=["GET", "POST"])
def registro():
    error = None
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()[:80]
        correo = request.form.get("correo", "").strip().lower()[:100]
        clave = request.form.get("clave", "")
        if not nombre or "@" not in correo or len(clave) < 8:
            error = "Complete los datos. La contraseña necesita 8 caracteres o más."
        else:
            try:
                with conectar() as con:
                    nuevo = con.execute(
                        "INSERT INTO usuarios (nombre,correo,clave) VALUES (?,?,?)",
                        (nombre, correo, generate_password_hash(clave, method="pbkdf2:sha256")))
                entrar(nuevo.lastrowid, nombre)
                return redirect(url_for("inicio"))
            except sqlite3.IntegrityError:
                error = "Ese correo ya está registrado. Inicie sesión."
    return render_template("cuenta.html", registro=True, error=error)

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        con = conectar()
        u = con.execute("SELECT * FROM usuarios WHERE correo = ?", (correo,)).fetchone()
        con.close()
        if u and check_password_hash(u["clave"], request.form.get("clave", "")):
            entrar(u["id"], u["nombre"])
            return redirect(url_for("inicio"))
        error = "Correo o contraseña incorrectos."
    return render_template("cuenta.html", registro=False, error=error)

@app.post("/salir")
def salir():
    session.clear()
    return redirect(url_for("inicio"))

@app.route("/")
def inicio():
    buscar = request.args.get("q", "").strip()
    categoria = request.args.get("categoria", "")
    sql = "SELECT * FROM productos LEFT JOIN fotos ON producto_id = id WHERE nombre LIKE ?"
    datos = [f"%{buscar}%"]
    if categoria:
        sql += " AND categoria = ?"
        datos.append(categoria)
    con = conectar()
    productos = con.execute(sql + " ORDER BY categoria, nombre", datos).fetchall()
    categorias = con.execute("SELECT DISTINCT categoria FROM productos ORDER BY 1").fetchall()
    con.close()
    return render_template("index.html", productos=productos, categorias=categorias,
                           q=buscar, actual=categoria, enviado="ok" in request.args)

# Envía la cotización por correo con Resend (HTTPS, funciona en Render gratis)
def enviar_correo(nombre, contacto, mensaje, pdf):
    clave = os.environ.get("RESEND_API_KEY", "").strip()
    destino = os.environ.get("CORREO_DESTINO", "").strip()
    if not clave or not destino:
        app.logger.warning("Correo sin enviar: falta RESEND_API_KEY o CORREO_DESTINO")
        return False
    datos = json.dumps({
        "from": "Casa Rivas <onboarding@resend.dev>",
        "to": [destino],
        "subject": "Nueva cotización",
        "attachments": [{"filename": "cotizacion.pdf", "content": base64.b64encode(pdf).decode()}],
        "text": f"Nombre: {nombre}\nContacto: {contacto}\n\n{mensaje}",
    }).encode()
    pedido = urllib.request.Request("https://api.resend.com/emails", data=datos, headers={
        "Authorization": f"Bearer {clave}", "Content-Type": "application/json",
        "User-Agent": "casa-rivas/1.0"})
    try:
        urllib.request.urlopen(pedido, timeout=10)
        app.logger.warning("Correo enviado")
        return True
    except urllib.error.HTTPError as e:
        app.logger.error("Resend respondió %s: %s", e.code, e.read().decode(errors="replace"))
    except OSError as e:
        app.logger.error("No se pudo enviar el correo: %s", e)

def leer_carrito():
    carrito = session.get("carrito", {})
    con = conectar()
    filas = []
    for pid, cantidad in carrito.items():
        p = con.execute("SELECT * FROM productos WHERE id = ?", (pid,)).fetchone()
        if p:
            filas.append(dict(p, cantidad=cantidad, subtotal=p["precio"] * cantidad))
    con.close()
    return filas

@app.route("/carrito")
def carrito():
    filas = leer_carrito()
    return render_template("carrito.html", filas=filas, total=sum(f["subtotal"] for f in filas),
                           enviado="ok" in request.args)

@app.post("/carrito/cambiar")
def cambiar_carrito():
    pid = request.form.get("id", "")
    try:
        cantidad = min(int(request.form.get("cantidad", 1)), 99)
    except ValueError:
        cantidad = 1
    nuevo = dict(session.get("carrito", {}))
    if request.form.get("sumar"):
        cantidad = min(max(cantidad, 1) + nuevo.get(pid, 0), 99)
    if cantidad < 1:
        nuevo.pop(pid, None)
    elif pid in nuevo or len(nuevo) < 30:
        nuevo[pid] = cantidad
    session["carrito"] = nuevo
    if request.headers.get("X-Requested-With") == "fetch":
        return {"total": sum(nuevo.values())}
    return redirect(url_for("carrito"))

    return False

@app.post("/contacto")
def contacto():
    campos = [request.form.get(c, "").strip()[:500] for c in ("nombre", "contacto", "mensaje")]
    pedido = request.form.get("pedido")
    if all(campos):
        if pedido:
            filas = leer_carrito()
            if not filas:
                return redirect(url_for("carrito"))
            lineas = [f"{f['cantidad']} x {f['nombre']} = ${f['subtotal']:.2f}" for f in filas]
            lineas.append(f"Total estimado: ${sum(f['subtotal'] for f in filas):.2f}")
            campos[2] += "\n\n" + "\n".join(lineas)
        with conectar() as con:
            con.execute("INSERT INTO mensajes (nombre,contacto,mensaje) VALUES (?,?,?)", campos)
        pdf = crear_pdf(*campos)
        enviado = enviar_correo(*campos, pdf)
        if request.headers.get("X-Requested-With") == "fetch":
            if pedido:
                session.pop("carrito", None)
            return {"pdf": base64.b64encode(pdf).decode(), "correo": enviado}
        if pedido:
            session.pop("carrito", None)
            return redirect(url_for("carrito", ok=1))
        return redirect(url_for("inicio", ok=1, _anchor="contacto"))
    return redirect(url_for("inicio", _anchor="contacto"))

def es_admin():
    con = conectar()
    # ADMIN_CORREO (variable de entorno) sirve donde no hay consola, como Render gratis
    fila = con.execute("SELECT 1 FROM admins WHERE usuario_id = ?",
                       (session.get("usuario_id"),)).fetchone()
    con.close()
    return fila is not None

app.jinja_env.globals["es_admin"] = es_admin

# Crea (o actualiza) el administrador con las variables ADMIN_CORREO y ADMIN_CLAVE
def crear_admin_inicial():
    correo = os.environ.get("ADMIN_CORREO", "").strip().lower()
    clave = os.environ.get("ADMIN_CLAVE", "")
    if not correo or len(clave) < 8:
        return
    cifrada = generate_password_hash(clave, method="pbkdf2:sha256")
    with conectar() as con:
        con.execute("INSERT OR IGNORE INTO usuarios (nombre,correo,clave) VALUES ('Administrador',?,?)",
                    (correo, cifrada))
        con.execute("UPDATE usuarios SET clave = ? WHERE correo = ?", (cifrada, correo))
        con.execute("INSERT OR IGNORE INTO admins SELECT id FROM usuarios WHERE correo = ?", (correo,))

crear_admin_inicial()

@app.route("/admin")
def admin():
    if not session.get("usuario_id"):
        return redirect(url_for("login"))
    if not es_admin():
        abort(403)
    con = conectar()
    productos = con.execute("SELECT * FROM productos LEFT JOIN fotos ON producto_id = id ORDER BY id DESC").fetchall()
    mensajes = con.execute("SELECT * FROM mensajes ORDER BY id DESC").fetchall()
    usuarios = con.execute("SELECT id, nombre, correo FROM usuarios ORDER BY id").fetchall()
    con.close()
    return render_template("admin.html", productos=productos, mensajes=mensajes, usuarios=usuarios,
                           error=request.args.get("error"))

@app.post("/admin/guardar")
def guardar():
    if not es_admin():
        abort(403)
    f = request.form
    try:
        nombre, categoria = f["nombre"].strip(), f["categoria"].strip()
        precio = float(f["precio"])
        if not nombre or not categoria or not 0 <= precio < 1000000:
            raise ValueError
        foto = request.files.get("foto")
        ext = Path(foto.filename).suffix.lower() if foto and foto.filename else ""
        if ext and ext not in (".jpg", ".jpeg", ".png", ".webp"):
            raise ValueError
        with conectar() as con:
            pid = f.get("id")
            if pid:
                con.execute("UPDATE productos SET nombre=?, categoria=?, precio=? WHERE id=?",
                            (nombre, categoria, precio, pid))
            else:
                pid = con.execute("INSERT INTO productos (nombre,categoria,precio) VALUES (?,?,?)",
                                  (nombre, categoria, precio)).lastrowid
            if ext:
                archivo = secrets.token_hex(8) + ext
                con.execute("INSERT INTO imagenes VALUES (?,?)", (archivo, foto.read()))
                con.execute("INSERT OR REPLACE INTO fotos VALUES (?,?)", (pid, archivo))
    except (ValueError, KeyError, sqlite3.IntegrityError):
        return redirect(url_for("admin", error=1))
    return redirect(url_for("admin"))

@app.post("/admin/borrar")
def borrar():
    if not es_admin():
        abort(403)
    with conectar() as con:
        con.execute("DELETE FROM productos WHERE id=?", (request.form["id"],))
        con.execute("DELETE FROM fotos WHERE producto_id=?", (request.form["id"],))
    return redirect(url_for("admin"))

@app.post("/admin/usuario")
def guardar_usuario():
    if not es_admin():
        abort(403)
    f = request.form
    uid = f.get("id", "")
    try:
        with conectar() as con:
            if f.get("accion") == "borrar":
                if uid != str(session["usuario_id"]):
                    con.execute("DELETE FROM usuarios WHERE id = ?", (uid,))
                    con.execute("DELETE FROM admins WHERE usuario_id = ?", (uid,))
                return redirect(url_for("admin", _anchor="usuarios"))
            nombre = f.get("nombre", "").strip()[:80]
            correo = f.get("correo", "").strip().lower()[:100]
            clave = f.get("clave", "")
            if not nombre or "@" not in correo or (clave and len(clave) < 8) or (not uid and not clave):
                raise ValueError
            if uid:
                con.execute("UPDATE usuarios SET nombre=?, correo=? WHERE id=?", (nombre, correo, uid))
            else:
                uid = con.execute("INSERT INTO usuarios (nombre,correo,clave) VALUES (?,?,'')",
                                  (nombre, correo)).lastrowid
            if clave:
                con.execute("UPDATE usuarios SET clave=? WHERE id=?",
                            (generate_password_hash(clave, method="pbkdf2:sha256"), uid))
    except sqlite3.IntegrityError:
        return redirect(url_for("admin", error="correo"))
    except ValueError:
        return redirect(url_for("admin", error="usuario"))
    return redirect(url_for("admin", _anchor="usuarios"))

# Las fotos subidas se guardan en la base de datos; las de ejemplo, en static/fotos
@app.route("/static/fotos/<nombre>")
def ver_foto(nombre):
    if (FOTOS / nombre).is_file():
        return send_from_directory(FOTOS, nombre)
    con = conectar()
    fila = con.execute("SELECT datos FROM imagenes WHERE archivo = ?", (nombre,)).fetchone()
    con.close()
    if not fila:
        abort(404)
    tipo = mimetypes.guess_type(nombre)[0] or "application/octet-stream"
    return Response(bytes(fila["datos"]), mimetype=tipo)

@app.route("/perfil", methods=["GET", "POST"])
def perfil():
    if not session.get("usuario_id"):
        return redirect(url_for("login"))
    con = conectar()
    u = con.execute("SELECT * FROM usuarios WHERE id = ?", (session["usuario_id"],)).fetchone()
    con.close()
    if not u:
        session.clear()
        return redirect(url_for("login"))
    error = None
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()[:80]
        correo = request.form.get("correo", "").strip().lower()[:100]
        nueva = request.form.get("nueva", "")
        if not check_password_hash(u["clave"], request.form.get("actual", "")):
            error = "La contraseña actual no es correcta."
        elif not nombre or "@" not in correo or (nueva and len(nueva) < 8):
            error = "Revise los datos. La contraseña nueva necesita 8 caracteres o más."
        else:
            clave = generate_password_hash(nueva, method="pbkdf2:sha256") if nueva else u["clave"]
            try:
                with conectar() as con:
                    con.execute("UPDATE usuarios SET nombre=?, correo=?, clave=? WHERE id=?",
                                (nombre, correo, clave, u["id"]))
                session["nombre"] = nombre
                return redirect(url_for("perfil", ok=1))
            except sqlite3.IntegrityError:
                error = "Ese correo ya está registrado. Use otro."
    return render_template("perfil.html", u=u, error=error, ok="ok" in request.args)

TEXTOS = {'titulo': ('Título de portada', 'Electrónica, audio y herramientas'), 'subtitulo': ('Texto de portada', 'Parlantes, relés, ventiladores, cables y herramientas.'), 'nosotros': ('Sobre nosotros', 'Somos una tienda de componentes electrónicos. Si no sabe qué pieza necesita, cuéntenos su proyecto y le ayudamos a elegirla.'), 'horario': ('Horario', 'Lunes a sábado de 7:00 a.m. a 6:00 p.m.'), 'direccion': ('Dirección', 'San Salvador, El Salvador')}

@app.context_processor
def textos_del_sitio():
    con = conectar()
    guardados = {f["nombre"]: f["valor"] for f in con.execute("SELECT * FROM ajustes").fetchall()}
    con.close()
    return {"sitio": {k: guardados.get(k, v[1]) for k, v in TEXTOS.items()}, "textos": TEXTOS}

@app.post("/admin/textos")
def guardar_textos():
    if not es_admin():
        abort(403)
    with conectar() as con:
        for clave in TEXTOS:
            valor = request.form.get(clave, "").strip()[:500]
            if valor:
                con.execute("INSERT OR REPLACE INTO ajustes VALUES (?,?)", (clave, valor))
    return redirect(url_for("admin", _anchor="textos"))

@app.post("/admin/mensaje/borrar")
def borrar_mensaje():
    if not es_admin():
        abort(403)
    with conectar() as con:
        con.execute("DELETE FROM mensajes WHERE id = ?", (request.form.get("id"),))
    return redirect(url_for("admin", _anchor="cotizaciones"))

if __name__ == "__main__":
    app.run()
