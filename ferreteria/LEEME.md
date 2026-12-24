# Ferretería El Tornillo (Python, Flask, SQLite, HTML, CSS)

## Probar en su computadora (VSCode)
    pip install -r requirements.txt
    python app.py
Abra http://127.0.0.1:5000

## Opción gratis: PythonAnywhere
1. Cree una cuenta gratuita (Beginner).
2. En Files suba ferreteria.zip. Abra una consola Bash: `unzip ferreteria.zip`
3. Pestaña Web > Add a new web app > Manual configuration > Python 3.
4. Abra el archivo WSGI, borre todo y escriba (cambie SUUSUARIO):

        import sys
        sys.path.insert(0, "/home/SUUSUARIO/ferreteria")
        from app import app as application

5. Pulse Reload. Su enlace: https://SUUSUARIO.pythonanywhere.com
La cuenta gratis vence cada mes: entre y renueve la web app.

## Linode (Ubuntu, de pago)
Copie el zip con `scp ferreteria.zip root@IP:/root/` y en el servidor:

    apt update && apt install -y python3-venv unzip
    mkdir -p /opt && unzip /root/ferreteria.zip -d /opt && cd /opt/ferreteria
    python3 -m venv venv && venv/bin/pip install -r requirements.txt
    cat > /etc/systemd/system/ferreteria.service <<FIN
    [Unit]
    After=network.target
    [Service]
    WorkingDirectory=/opt/ferreteria
    ExecStart=/opt/ferreteria/venv/bin/gunicorn -b 0.0.0.0:80 app:app
    Restart=always
    [Install]
    WantedBy=multi-user.target
    FIN
    systemctl enable --now ferreteria

Su enlace: http://IP

## Ver los mensajes recibidos (SQL)
    python3 -c "import sqlite3;print(sqlite3.connect('ferreteria.db').execute('SELECT * FROM mensajes').fetchall())"
