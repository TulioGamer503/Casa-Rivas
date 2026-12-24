# Ferretería El Tornillo — App Flask

App básica con **index**, **login** y **registro**, usando Flask, Flask-SQLAlchemy
y Flask-Login. Lista para correr en local y desplegar en Heroku.

## 1. Correr en local

```bash
python -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate
pip install -r requirements.txt

python app.py                   # crea ferreteria.db (SQLite) y arranca el servidor
python seed.py                  # (opcional) agrega productos de ejemplo
```

Abre http://127.0.0.1:5000

## 2. Subir a GitHub

```bash
git init
git add .
git commit -m "App ferretería: index, login, registro"
git branch -M main
git remote add origin <URL_DE_TU_REPO>
git push -u origin main
```

## 3. Desplegar en Heroku

```bash
heroku login
heroku create nombre-de-tu-app

# Base de datos Postgres gratuita/mínima
heroku addons:create heroku-postgresql:mini

git push heroku main

# Crear tablas y (opcional) productos de ejemplo
heroku run python -c "from app import crear_tablas; crear_tablas()"
heroku run python seed.py

heroku open
```

## Estructura del proyecto

```
app.py              -> rutas: /, /login, /registro, /logout
seed.py             -> productos de ejemplo
requirements.txt    -> dependencias
Procfile            -> comando que usa Heroku (gunicorn)
runtime.txt         -> versión de Python
templates/          -> HTML (base, index, login, registro)
static/style.css    -> estilos extra
```

## Notas

- La contraseña se guarda con hash (`werkzeug.security`), nunca en texto plano.
- En Heroku, la variable `DATABASE_URL` se detecta automáticamente y se usa Postgres
  en vez de SQLite.
- Cambia `SECRET_KEY` por una variable de entorno real en producción:
  `heroku config:set SECRET_KEY=algo-largo-y-aleatorio`
