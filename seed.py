"""
Ejecuta este script una vez para llenar la base de datos con productos
de ejemplo. En local:  python seed.py
En Heroku:             heroku run python seed.py
"""

from app import app, db, Producto

productos_ejemplo = [
    Producto(nombre='Martillo 16 oz', descripcion='Mango de fibra de vidrio', precio=8.50, stock=25),
    Producto(nombre='Taladro eléctrico 1/2"', descripcion='650W, incluye maletín', precio=45.00, stock=10),
    Producto(nombre='Cinta métrica 5m', descripcion='Carcasa de goma antideslizante', precio=4.25, stock=40),
    Producto(nombre='Caja de tornillos (100u)', descripcion='Tornillo autorroscante 1"', precio=3.00, stock=100),
    Producto(nombre='Brocha 3"', descripcion='Cerdas naturales', precio=2.75, stock=60),
    Producto(nombre='Candado de seguridad', descripcion='45mm, incluye 3 llaves', precio=6.90, stock=15),
]

with app.app_context():
    db.create_all()
    for p in productos_ejemplo:
        existe = Producto.query.filter_by(nombre=p.nombre).first()
        if not existe:
            db.session.add(p)
    db.session.commit()
    print('Productos de ejemplo agregados correctamente.')
