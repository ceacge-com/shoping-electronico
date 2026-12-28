import sqlite3, os
from flask import Flask, request, redirect, session, send_from_directory
from datetime import datetime
from werkzeug.utils import secure_filename
app = Flask(__name__)
app.secret_key = "shoping-secreto"
DB = "tienda.db"
UPLOAD = "static/uploads"
os.makedirs(UPLOAD, exist_ok=True)
def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c
def init():
    c = db()
    c.execute("CREATE TABLE IF NOT EXISTS almacen(id INTEGER PRIMARY KEY AUTOINCREMENT, objeto TEXT, cantidad INTEGER, precio REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS pedidos(id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, telefono TEXT, dip TEXT, barrio TEXT, referencia TEXT, objetivo TEXT, fecha_quiere TEXT, forma_pago TEXT, metodo_pago TEXT, estado TEXT DEFAULT 'Nuevo', fecha TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS ventas(id INTEGER PRIMARY KEY AUTOINCREMENT, producto TEXT, cantidad INTEGER, precio REAL, total REAL, fecha TEXT, cliente TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS deudas(id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, barrio TEXT, telefono TEXT, dip TEXT, metodo_pago TEXT, debe REAL, pagado REAL, fecha TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY AUTOINCREMENT, titulo TEXT, texto TEXT, video TEXT, tipo TEXT, fecha TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS config(id INTEGER PRIMARY KEY, admin_user TEXT, admin_pass TEXT, whatsapp TEXT)")
    r = c.execute("SELECT * FROM config WHERE id=1").fetchone()
    if not r:
        c.execute("INSERT INTO config VALUES(1,'BOKUM','12345','+240 555 305 670')")
    if r and r['admin_user'] == 'BIKUM':
        c.execute("UPDATE config SET admin_user='BOKUM' WHERE id=1")
    c.commit()
    c.close()
init()
def get_config():
    c = db()
    r = c.execute("SELECT * FROM config WHERE id=1").fetchone()
    c.close()
    return r
def render(content):
    cfg = get_config()
    html = "<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Shoping Electronico</title><style>body{font-family:Arial;margin:0;background:#f4f4f4}header{background:#111;color:#fff;padding:15px;text-align:center}nav{background:#222;padding:10px;text-align:center}nav a{color:#fff;margin:5px;text-decoration:none;font-weight:bold}.wrap{max-width:900px;margin:auto;padding:15px}.card{background:#fff;padding:15px;border-radius:10px;margin-bottom:15px}input,select,textarea{width:100%;padding:10px;margin:5px 0;border:1px solid #ccc;border-radius:8px;box-sizing:border-box}button,.btn{background:#ffcc00;border:0;padding:12px 18px;border-radius:8px;font-weight:bold;cursor:pointer;color:#111;text-decoration:none;display:inline-block}table{width:100%;border-collapse:collapse}th,td{border:1px solid #ddd;padding:8px;text-align:left}th{background:#111;color:#fff}.error{background:#ffe0e0;padding:12px;border-radius:8px;color:#900;margin-bottom:10px}.ok{background:#e0ffe0;padding:12px;border-radius:8px;color:#060;margin-bottom:10px}img,video{max-width:100%;border-radius:10px}</style></head><body>"
    html += "<header><h1>SHOPING ELECTRONICO</h1><div>BATA, NKOLOMBONG - CRUCE LA FINA</div><div>WhatsApp: " + cfg['whatsapp'] + "</div></header>"
    html += "<nav><a href='/'>Inicio</a> <a href='/pedido'>Hacer Pedido</a> <a href='/admin'>Admin</a></nav><div class='wrap'>"
    html += content
    html += "</div></body></html>"
    return html
@app.route("/uploads/<path:filename>")
def uploaded(filename):
    return send_from_directory(UPLOAD, filename)
@app.route("/")
def index():
    c = db()
    posts = c.execute("SELECT * FROM posts ORDER BY id DESC").fetchall()
    almacen = c.execute("SELECT * FROM almacen").fetchall()
    c.close()
    h = "<div class='card'><h2>Anuncios y Videos</h2>"
    if not posts:
        h += "<p>Todavia no hay anuncios.</p>"
    for p in posts:
        h += "<div style='border:1px solid #eee;padding:10px;margin:10px 0'><b>" + p['titulo'] + "</b> - " + p['tipo'] + "<p>" + (p['texto'] or "") + "</p>"
        v = p['video'] or ""
        if v.startswith("/uploads/"):
            if v.lower().endswith((".mp4",".mov",".webm")):
                h += "<video controls src='" + v + "'></video>"
            else:
                h += "<img src='" + v + "'>"
        elif v.startswith("http"):
            h += "<a class='btn' href='" + v + "' target='_blank'>Ver Video</a>"
        h += "</div>"
    h += "</div><div class='card'><h2>Productos</h2><table><tr><th>Producto</th><th>Precio</th><th>Cantidad</th></tr>"
    for a in almacen:
        h += "<tr><td>" + a['objeto'] + "</td><td>" + str(a['precio']) + " FCFA</td><td>" + str(a['cantidad']) + "</td></tr>"
    if not almacen:
        h += "<tr><td colspan=3>Pronto publicaremos productos.</td></tr>"
    h += "</table><br><a class='btn' href='/pedido'>Hacer Pedido Ahora</a></div>"
    h += "<div class='card'><h3>Direccion</h3><p><b>BATA, NKOLOMBONG - CRUCE LA FINA</b></p></div>"
    return render(h)
@app.route("/pedido", methods=["GET","POST"])
def pedido():
    if request.method == "POST":
        c = db()
        c.execute("INSERT INTO pedidos(nombre,telefono,dip,barrio,referencia,objetivo,fecha_quiere,forma_pago,metodo_pago,fecha) VALUES(?,?,?,?,?,?,?,?,?,?)", (request.form.get("nombre"), request.form.get("telefono"), request.form.get("dip"), request.form.get("barrio"), request.form.get("referencia"), request.form.get("objetivo"), request.form.get("fecha_quiere"), request.form.get("forma_pago"), request.form.get("metodo_pago"), datetime.now().strftime("%Y-%m-%d %H:%M")))
        c.commit()
        c.close()
        return render("<div class='card'><h2>Pedido recibido!</h2><p>Gracias " + request.form.get("nombre") + ". Te contactaremos por WhatsApp.</p><a class='btn' href='/'>Volver</a></div>")
    f = "<div class='card'><h2>Hacer Pedido - Sin Contrasena</h2><form method='POST'>"
    f += "Nombre completo * <input name='nombre' required>"
    f += "Telefono * <input name='telefono' required>"
    f += "DIP <input name='dip'>"
    f += "Barrio * <input name='barrio' required>"
    f += "Referencias del barrio <input name='referencia'>"
    f += "Que necesita? <textarea name='objetivo' required></textarea>"
    f += "Para que fecha lo quiere? <input type='date' name='fecha_quiere'>"
    f += "Forma de pago <select name='forma_pago'><option>Adelanto de 50%</option><option>Pago completo</option><option>Pago a plazos / Deuda</option><option>Al recoger</option></select>"
    f += "Metodo de pago <select name='metodo_pago'><option>Muni Dinero</option><option>Ecobank Movil</option><option>Efectivo</option><option>Transferencia</option></select>"
    f += "<button>Enviar Pedido</button></form></div>"
    return render(f)
@app.route("/admin", methods=["GET","POST"])
def admin_login():
    cfg = get_config()
    if request.method == "POST":
        if request.form.get("user") == cfg['admin_user'] and request.form.get("pass") == cfg['admin_pass']:
            session["admin"] = True
            return redirect("/panel")
        return render("<div class='card'><h2>Usuario o contrasena incorrecta</h2><a class='btn' href='/admin'>Intentar otra vez</a></div>")
    return render("<div class='card'><h2>Entrar Admin</h2><form method='POST'>Usuario <input name='user' placeholder='BOKUM'>Contrasena <input type='password' name='pass' placeholder='12345'><button>Entrar</button></form></div>")
@app.route("/panel")
def panel():
    if "admin" not in session:
        return redirect("/admin")
    c = db()
    total_alm = c.execute("SELECT SUM(cantidad*precio) as t FROM almacen").fetchone()['t'] or 0
    hoy = datetime.now().strftime("%Y-%m-%d")
    ventas_hoy = c.execute("SELECT SUM(total) as t FROM ventas WHERE fecha LIKE ?", (hoy+"%",)).fetchone()['t'] or 0
    deudas = c.execute("SELECT SUM(debe-pagado) as t FROM deudas").fetchone()['t'] or 0
    pedidos_n = c.execute("SELECT COUNT(*) as n FROM pedidos WHERE estado='Nuevo'").fetchone()['n']
    c.close()
    h = "<div class='card'><h2>Bienvenido BOKUM - Panel Admin</h2>"
    h += "<p>Total Estock: " + str(total_alm) + " FCFA | Ventas hoy: " + str(ventas_hoy) + " | Deudas: " + str(deudas) + " | Pedidos nuevos: " + str(pedidos_n) + "</p>"
    h += "<a class='btn' href='/almacen'>a) ALMACEN</a> <a class='btn' href='/diario'>b) LIBRO DIARIO</a> <a class='btn' href='/deudas'>c) DEUDAS</a><br><br>"
    h += "<a class='btn' href='/mensajes'>d) MENSAJERIA</a> <a class='btn' href='/publicar'>e) PUBLICAR</a> <a class='btn' href='/ajustes'>AJUSTES</a><br><br><a href='/logout'>Cerrar sesion</a></div>"
    return render(h)
@app.route("/almacen", methods=["GET","POST"])
def almacen():
    if "admin" not in session:
        return redirect("/admin")
    c = db()
    if request.method == "POST":
        c.execute("INSERT INTO almacen(objeto,cantidad,precio) VALUES(?,?,?)", (request.form.get("objeto"), int(request.form.get("cantidad") or 0), float(request.form.get("precio") or 0)))
        c.commit()
    rows = c.execute("SELECT * FROM almacen ORDER BY id DESC").fetchall()
    c.close()
    h = "<div class='card'><h2>a) ALMACEN</h2><form method='POST'>Objeto <input name='objeto' required> Cantidad <input type='number' name='cantidad' required> Precio unitario <input type='number' name='precio' required><button>Anadir</button></form><table><tr><th>Objeto</th><th>Cantidad</th><th>Precio unitario</th><th>Total Estock</th><th></th></tr>"
    tot = 0
    for r in rows:
        t = r['cantidad']*r['precio']
        tot += t
        h += "<tr><td>" + r['objeto'] + "</td><td>" + str(r['cantidad']) + "</td><td>" + str(r['precio']) + "</td><td>" + str(t) + "</td><td><a href='/borrar-almacen/" + str(r['id']) + "'>Borrar</a></td></tr>"
    h += "</table><p><b>Total Estock en Almacen: " + str(tot) + " FCFA</b></p><a class='btn' href='/panel'>Volver</a></div>"
    return render(h)
@app.route("/borrar-almacen/<int:id>")
def borrar_alm(id):
    if "admin" not in session:
        return redirect("/admin")
    c = db()
    c.execute("DELETE FROM almacen WHERE id=?", (id,))
    c.commit()
    c.close()
    return redirect("/almacen")
@app.route("/diario", methods=["GET","POST"])
def diario():
    if "admin" not in session:
        return redirect("/admin")
    msg = ""
    c = db()
    if request.method == "POST":
        prod = (request.form.get("producto") or "").strip()
        cant = int(request.form.get("cantidad") or 0)
        prec = float(request.form.get("precio") or 0)
        stock = c.execute("SELECT * FROM almacen WHERE LOWER(objeto)=LOWER(?)", (prod,)).fetchone()
        if not stock:
            msg = "<div class='error'>No se pudo vender: '" + prod + "' NO esta en Almacen.</div>"
        elif stock['cantidad'] < cant:
            msg = "<div class='error'>No hay suficiente estock. Solo quedan " + str(stock['cantidad']) + " de '" + prod + "'.</div>"
        else:
            c.execute("INSERT INTO ventas(producto,cantidad,precio,total,fecha,cliente) VALUES(?,?,?,?,?,?)", (prod, cant, prec, cant*prec, datetime.now().strftime("%Y-%m-%d %H:%M"), request.form.get("cliente")))
            c.execute("UPDATE almacen SET cantidad=cantidad-? WHERE id=?", (cant, stock['id']))
            c.commit()
            msg = "<div class='ok'>Venta registrada! Se resto " + str(cant) + " en Almacen. Quedan " + str(stock['cantidad']-cant) + " de '" + prod + "'.</div>"
    rows = c.execute("SELECT * FROM ventas ORDER BY id DESC").fetchall()
    prods = c.execute("SELECT objeto FROM almacen ORDER BY objeto").fetchall()
    c.close()
    h = "<div class='card'><h2>b) LIBRO DIARIO</h2>" + msg + "<form method='POST'>Producto <select name='producto' required><option value=''>-- Elige del Almacen --</option>"
    for p in prods:
        h += "<option>" + p['objeto'] + "</option>"
    h += "</select> Cantidad <input type='number' name='cantidad' required> Precio <input type='number' name='precio' required> Cliente <input name='cliente'><button>Registrar Venta</button></form><table><tr><th>Fecha</th><th>Producto</th><th>Cant</th><th>Precio</th><th>Total</th><th>Cliente</th></tr>"
    tot = 0
    for r in rows:
        tot += r['total']
        h += "<tr><td>" + r['fecha'] + "</td><td>" + r['producto'] + "</td><td>" + str(r['cantidad']) + "</td><td>" + str(r['precio']) + "</td><td>" + str(r['total']) + "</td><td>" + (r['cliente'] or "") + "</td></tr>"
    h += "</table><p><b>Total ventas: " + str(tot) + "</b></p><a class='btn' href='/panel'>Volver</a></div>"
    return render(h)
@app.route("/deudas", methods=["GET","POST"])
def deudas():
    if "admin" not in session:
        return redirect("/admin")
    c = db()
    if request.method == "POST":
        c.execute("INSERT INTO deudas(nombre,barrio,telefono,dip,metodo_pago,debe,pagado,fecha) VALUES(?,?,?,?,?,?,?,?)", (request.form.get("nombre"), request.form.get("barrio"), request.form.get("telefono"), request.form.get("dip"), request.form.get("metodo_pago"), float(request.form.get("debe") or 0), float(request.form.get("pagado") or 0), datetime.now().strftime("%Y-%m-%d")))
        c.commit()
    rows = c.execute("SELECT * FROM deudas ORDER BY id DESC").fetchall()
    c.close()
    h = "<div class='card'><h2>c) DEUDAS</h2><form method='POST'>Nombre <input name='nombre' required> Barrio <input name='barrio'> Telefono <input name='telefono'> DIP <input name='dip'> Metodo <select name='metodo_pago'><option>Muni Dinero</option><option>Ecobank Movil</option><option>Efectivo</option></select> Cuanto debe <input type='number' name='debe' required> Ya pago <input type='number' name='pagado' value='0'><button>Anadir Deuda</button></form><table><tr><th>Nombre</th><th>Barrio</th><th>Telefono</th><th>DIP</th><th>Metodo</th><th>Debe</th><th>Pagado</th><th>Falta</th></tr>"
    for r in rows:
        h += "<tr><td>" + r['nombre'] + "</td><td>" + (r['barrio'] or "") + "</td><td>" + (r['telefono'] or "") + "</td><td>" + (r['dip'] or "") + "</td><td>" + r['metodo_pago'] + "</td><td>" + str(r['debe']) + "</td><td>" + str(r['pagado']) + "</td><td><b>" + str(r['debe']-r['pagado']) + "</b></td></tr>"
    h += "</table><a class='btn' href='/panel'>Volver</a></div>"
    return render(h)
@app.route("/mensajes")
def mensajes():
    if "admin" not in session:
        return redirect("/admin")
    c = db()
    rows = c.execute("SELECT * FROM pedidos ORDER BY id DESC").fetchall()
    c.close()
    h = "<div class='card'><h2>d) MENSAJERIA</h2>"
    if not rows:
        h += "<p>No hay mensajes todavia.</p>"
    for r in rows:
        h += "<div style='border:1px solid #ddd;padding:12px;margin:10px 0'><b>" + r['nombre'] + "</b> - " + r['telefono'] + " - " + r['fecha'] + "<br>DIP: " + (r['dip'] or "") + " | Barrio: " + r['barrio'] + " | Ref: " + (r['referencia'] or "") + "<br><b>Quiere:</b> " + r['objetivo'] + "<br>Fecha quiere: " + (r['fecha_quiere'] or "") + " | Forma: " + r['forma_pago'] + " | Metodo: " + r['metodo_pago'] + "<br><a class='btn' href='https://wa.me/240555305670' target='_blank'>Responder por WhatsApp</a></div>"
    h += "<a class='btn' href='/panel'>Volver</a></div>"
    return render(h)
@app.route("/publicar", methods=["GET","POST"])
def publicar():
    if "admin" not in session:
        return redirect("/admin")
    c = db()
    if request.method == "POST":
        titulo = request.form.get("titulo")
        texto = request.form.get("texto")
        tipo = request.form.get("tipo")
        video = request.form.get("video") or ""
        f = request.files.get("archivo")
        if f and f.filename != "":
            nombre = datetime.now().strftime("%Y%m%d%H%M%S_") + secure_filename(f.filename)
            ruta = os.path.join(UPLOAD, nombre)
            f.save(ruta)
            video = "/uploads/" + nombre
        c.execute("INSERT INTO posts(titulo,texto,video,tipo,fecha) VALUES(?,?,?,?,?)", (titulo, texto, video, tipo, datetime.now().strftime("%Y-%m-%d")))
        c.commit()
    rows = c.execute("SELECT * FROM posts ORDER BY id DESC").fetchall()
    c.close()
    h = "<div class='card'><h2>e) PUBLICAR - Subir Foto o Video</h2><form method='POST' enctype='multipart/form-data'>Titulo <input name='titulo' required> Tipo <select name='tipo'><option>Oferta</option><option>Video Publicidad</option><option>Anuncio</option></select> Texto <textarea name='texto'></textarea>"
    h += "Subir foto o video desde tu movil * <input type='file' name='archivo' accept='image/*,video/*'>"
    h += "O si prefieres, pegar enlace de YouTube / TikTok (opcional) <input name='video' placeholder='https://...'><button>Publicar para el Publico</button></form><p><small>Si subes archivo, no hace falta poner enlace. El publico lo vera directo.</small></p>"
    for r in rows:
        h += "<div><b>" + r['titulo'] + "</b> - " + r['tipo'] + " <a href='/borrar-post/" + str(r['id']) + "'>Borrar</a></div>"
    h += "<a class='btn' href='/panel'>Volver</a></div>"
    return render(h)
@app.route("/borrar-post/<int:id>")
def borrar_post(id):
    if "admin" not in session:
        return redirect("/admin")
    c = db()
    c.execute("DELETE FROM posts WHERE id=?", (id,))
    c.commit()
    c.close()
    return redirect("/publicar")
@app.route("/ajustes", methods=["GET","POST"])
def ajustes():
    if "admin" not in session:
        return redirect("/admin")
    cfg = get_config()
    if request.method == "POST":
        c = db()
        c.execute("UPDATE config SET admin_user=?, admin_pass=?, whatsapp=? WHERE id=1", (request.form.get("user"), request.form.get("pass"), request.form.get("whatsapp")))
        c.commit()
        c.close()
        return redirect("/panel")
    h = "<div class='card'><h2>AJUSTES</h2><form method='POST'>Usuario Admin <input name='user' value='" + cfg['admin_user'] + "'>Contrasena <input name='pass' value='" + cfg['admin_pass'] + "'>WhatsApp <input name='whatsapp' value='" + cfg['whatsapp'] + "'><button>Guardar Cambios</button></form><a class='btn' href='/panel'>Volver</a></div>"
    return render(h)
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
