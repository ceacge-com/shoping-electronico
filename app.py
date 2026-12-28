
import sqlite3, os
from flask import Flask, request, redirect, session, render_template_string, url_for
from datetime import datetime

app = Flask(__name__)
app.secret_key = "shoping-electronico-secreto"
DB = "tienda.db"
ADMIN_USER_DEF = "BIKUM"
ADMIN_PASS_DEF = "12345"
WHATSAPP_DEF = "+240 555 305 670"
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
        c.execute("INSERT INTO config VALUES(1,?,?,?)", (ADMIN_USER_DEF, ADMIN_PASS_DEF, WHATSAPP_DEF))
    c.commit(); c.close()
init()

def get_config():
    c = db(); r = c.execute("SELECT * FROM config WHERE id=1").fetchone(); c.close(); return r

def login_required():
    return "admin" in session

BASE = """
<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shoping Electronico - Bata</title>
<style>
body{font-family:Arial;margin:0;background:#f4f4f4;color:#222}
header{background:#111;color:#fff;padding:15px;text-align:center}
header h1{margin:0} .tag{background:#ffcc00;color:#111;padding:4px 10px;border-radius:20px;font-weight:bold}
nav{background:#222;padding:10px;text-align:center} nav a{color:#fff;margin:5px;text-decoration:none;font-weight:bold}
.wrap{max-width:900px;margin:auto;padding:15px}
.card{background:#fff;padding:15px;border-radius:10px;margin-bottom:15px;box-shadow:0 2px 5px #0001}
input,select,textarea{width:100%;padding:10px;margin:5px 0;border:1px solid #ccc;border-radius:8px;box-sizing:border-box}
button,.btn{background:#ffcc00;border:0;padding:12px 18px;border-radius:8px;font-weight:bold;cursor:pointer;color:#111;text-decoration:none;display:inline-block}
table{width:100%;border-collapse:collapse} th,td{border:1px solid #ddd;padding:8px;text-align:left} th{background:#111;color:#fff}
.badge{background:#e8ffe8;padding:3px 8px;border-radius:10px}
</style></head><body>
<header><h1>🛒 SHOPING ELECTRONICO</h1><div>BATA, NKOLOMBONG - CRUCE LA FINA</div><br><span class="tag">WhatsApp: {{cfg['whatsapp']}}</span></header>
<nav><a href="/">🏠 Inicio / Público</a> <a href="/pedido">📝 Hacer Pedido</a> <a href="/admin">🔐 Admin</a></nav>
<div class="wrap">{{content|safe}}</div>
<footer style="text-align:center;padding:20px;color:#777">Shoping Electronico - Bata, Nkolombong - Cruce La Fina - WhatsApp {{cfg['whatsapp']}}</footer>
</body></html>
def render(content):
    return render_template_string(BASE, content=content, cfg=get_config())
@app.route("/")
def index():
    c = db(); posts = c.execute("SELECT * FROM posts ORDER BY id DESC").fetchall()
    almacen = c.execute("SELECT * FROM almacen").fetchall(); c.close()
    h = "<div class='card'><h2>📢 Anuncios y Videos de la Tienda</h2>"
    if not posts: h += "<p>Todavía no hay anuncios. Vuelve pronto.</p>"
    for p in posts:
        h += f"<div style='border:1px solid #eee;padding:10px;margin:10px 0;border-radius:10px'><b>{p['titulo']}</b> <small>({p['tipo']} - {p['fecha']})</small><p>{p['texto']}</p>"
        if p['video']:
            h += f"<a class='btn' href='{p['video']}' target='_blank'>▶ Ver Video</a>"
        h += "</div>"
    h += "</div>"
    h += "<div class='card'><h2>🛍️ Productos en Tienda</h2><table><tr><th>Producto</th><th>Precio</th><th>Disponible</th></tr>"
    for a in almacen:
        h += f"<tr><td>{a['objeto']}</td><td>{a['precio']:,.0f} FCFA</td><td>{a['cantidad']}</td></tr>"
    if not almacen: h += "<tr><td colspan=3>Pronto publicaremos productos.</td></tr>"
    h += "</table><br><a class='btn' href='/pedido'>📝 Hacer Pedido Ahora</a></div>"
    h += "<div class='card'><h3>📍 Dirección</h3><p><b>BATA, NKOLOMBONG - CRUCE LA FINA</b><br>WhatsApp: "+get_config()['whatsapp']+"</p></div>"
    return render(h)
@app.route("/pedido", methods=["GET","POST"])
def pedido():
    cfg = get_config()
    if request.method == "POST":
        c = db()
        c.execute("INSERT INTO pedidos(nombre,telefono,dip,barrio,referencia,objetivo,fecha_quiere,forma_pago,metodo_pago,fecha) VALUES(?,?,?,?,?,?,?,?,?,?)",
        (request.form.get("nombre"), request.form.get("telefono"), request.form.get("dip"), request.form.get("barrio"), request.form.get("referencia"), request.form.get("objetivo"), request.form.get("fecha_quiere"), request.form.get("forma_pago"), request.form.get("metodo_pago"), datetime.now().strftime("%Y-%m-%d %H:%M")))
        c.commit(); c.close()
        return render("<div class='card'><h2>✅ ¡Pedido recibido!</h2><p>Gracias <b>"+request.form.get("nombre")+"</b>. Te vamos a contactar por WhatsApp al "+request.form.get("telefono")+"</p><a class='btn' href='/'>Volver a Inicio</a></div>")
    return render("""
    <div class='card'><h2>📝 Hacer Pedido - Sin Contraseña</h2>
    <form method="POST">
    Nombre completo * <input name="nombre" required>
    Teléfono de contacto * <input name="telefono" required placeholder="+240 ...">
    DIP <input name="dip">
    Barrio donde vive * <input name="barrio" required placeholder="Ej: Nkolombong">
    Referencias del barrio <input name="referencia" placeholder="Ej: Al lado de La Fina">
    ¿Qué objetivo necesita? / ¿Qué quiere comprar? * <textarea name="objetivo" required placeholder="Ej: Televisor 32 pulgadas, nevera..."></textarea>
    ¿Para qué fecha lo quiere? <input type="date" name="fecha_quiere">
    Forma de pago <select name="forma_pago"><option>Adelanto de 50%</option><option>Pago completo</option><option>Pago a plazos / Deuda</option><option>Al recoger</option></select>
    Método de pago <select name="metodo_pago"><option>Muni Dinero</option><option>Ecobank Móvil</option><option>Efectivo</option><option>Transferencia</option><option>Otro</option></select>
    <button>📩 Enviar Pedido</button>
    </form><p><small>Tu pedido llega directo al Admin en Mensajería.</small></p></div>
@app.route("/admin", methods=["GET","POST"])
def admin_login():
    cfg = get_config()
    if request.method == "POST":
        if request.form.get("user") == cfg['admin_user'] and request.form.get("pass") == cfg['admin_pass']:
            session["admin"] = True; return redirect("/panel")
        return render("<div class='card'><h2>❌ Usuario o contraseña incorrecta</h2><a class='btn' href='/admin'>Intentar otra vez</a></div>")
    return render("""
    <div class='card'><h2>🔐 Entrar Admin</h2>
    <form method="POST">Nombre de usuario <input name="user" placeholder="BIKUM">
    Contraseña <input type="password" name="pass" placeholder="12345">
    <button>Entrar</button></form></div>
@app.route("/panel")
def panel():
    if not login_required(): return redirect("/admin")
    c = db()
    total_alm = c.execute("SELECT SUM(cantidad*precio) as t FROM almacen").fetchone()['t'] or 0
    hoy = datetime.now().strftime("%Y-%m-%d")
    ventas_hoy = c.execute("SELECT SUM(total) as t FROM ventas WHERE fecha LIKE ?", (hoy+"%",)).fetchone()['t'] or 0
    deudas = c.execute("SELECT SUM(debe-pagado) as t FROM deudas").fetchone()['t'] or 0
    pedidos_n = c.execute("SELECT COUNT(*) as n FROM pedidos WHERE estado='Nuevo'").fetchone()['n']
    c.close()
    return render(f"""
    <div class='card'><h2>👋 Bienvenido, BIKUM - Panel Admin</h2>
    <p>Total en Almacén: <b>{total_alm:,.0f} FCFA</b> | Ventas hoy: <b>{ventas_hoy:,.0f} FCFA</b> | Deudas pendientes: <b>{deudas:,.0f} FCFA</b> | Pedidos nuevos: <b>{pedidos_n}</b></p>
    <a class='btn' href='/almacen'>a) 📦 ALMACÉN</a> <a class='btn' href='/diario'>b) 📖 LIBRO DIARIO</a> <a class='btn' href='/deudas'>c) 💳 DEUDAS</a><br><br>
    <a class='btn' href='/mensajes'>d) 💬 MENSAJERÍA</a> <a class='btn' href='/publicar'>e) 📢 PUBLICAR</a> <a class='btn' href='/ajustes'>⚙️ AJUSTES - Cambiar contraseña y WhatsApp</a><br><br>
    <a href='/logout'>Cerrar sesión</a></div>
@app.route("/almacen", methods=["GET","POST"])
def almacen():
    if not login_required(): return redirect("/admin")
    c = db()
    if request.method == "POST":
        c.execute("INSERT INTO almacen(objeto,cantidad,precio) VALUES(?,?,?)", (request.form.get("objeto"), int(request.form.get("cantidad") or 0), float(request.form.get("precio") or 0))); c.commit()
    rows = c.execute("SELECT * FROM almacen ORDER BY id DESC").fetchall(); c.close()
    h = "<div class='card'><h2>a) 📦 ALMACÉN</h2><form method='POST'>Objeto <input name='objeto' required> Cantidad <input type='number' name='cantidad' required> Precio unitario (FCFA) <input type='number' name='precio' required><button>Añadir al Almacén</button></form><table><tr><th>Objeto</th><th>Cantidad</th><th>Precio Unit.</th><th>Total en Almacén</th><th></th></tr>"
    tot=0
    for r in rows:
        t=r['cantidad']*r['precio']; tot+=t
        h+=f"<tr><td>{r['objeto']}</td><td>{r['cantidad']}</td><td>{r['precio']:,.0f}</td><td>{t:,.0f}</td><td><a href='/borrar-almacen/{r['id']}'>Borrar</a></td></tr>"
    h+=f"</table><p><b>Total Almacén: {tot:,.0f} FCFA</b></p><a class='btn' href='/panel'>← Volver</a></div>"
    return render(h)
@app.route("/borrar-almacen/<int:id>")
def borrar_alm(id):
    if not login_required(): return redirect("/admin")
    c=db(); c.execute("DELETE FROM almacen WHERE id=?", (id,)); c.commit(); c.close(); return redirect("/almacen")
@app.route("/diario", methods=["GET","POST"])
def diario():
    if not login_required(): return redirect("/admin")
    c=db()
    if request.method=="POST":
        cant=int(request.form.get("cantidad") or 0); prec=float(request.form.get("precio") or 0)
        c.execute("INSERT INTO ventas(producto,cantidad,precio,total,fecha,cliente) VALUES(?,?,?,?,?,?)", (request.form.get("producto"), cant, prec, cant*prec, datetime.now().strftime("%Y-%m-%d %H:%M"), request.form.get("cliente"))); c.commit()
    rows=c.execute("SELECT * FROM ventas ORDER BY id DESC").fetchall(); c.close()
    h="<div class='card'><h2>b) 📖 LIBRO DIARIO - Ventas</h2><form method='POST'>Producto vendido <input name='producto' required> Cantidad <input type='number' name='cantidad' required> Precio <input type='number' name='precio' required> Cliente <input name='cliente'><button>Registrar Venta</button></form><table><tr><th>Fecha</th><th>Producto</th><th>Cant.</th><th>Precio</th><th>Total</th><th>Cliente</th></tr>"
    tot=0
    for r in rows: tot+=r['total']; h+=f"<tr><td>{r['fecha']}</td><td>{r['producto']}</td><td>{r['cantidad']}</td><td>{r['precio']:,.0f}</td><td>{r['total']:,.0f}</td><td>{r['cliente']}</td></tr>"
    h+=f"</table><p><b>Total ventas: {tot:,.0f} FCFA</b></p><a class='btn' href='/panel'>← Volver</a></div>"
    return render(h)
@app.route("/deudas", methods=["GET","POST"])
def deudas():
    if not login_required(): return redirect("/admin")
    c=db()
    if request.method=="POST":
        c.execute("INSERT INTO deudas(nombre,barrio,telefono,dip,metodo_pago,debe,pagado,fecha) VALUES(?,?,?,?,?,?,?,?)", (request.form.get("nombre"), request.form.get("barrio"), request.form.get("telefono"), request.form.get("dip"), request.form.get("metodo_pago"), float(request.form.get("debe") or 0), float(request.form.get("pagado") or 0), datetime.now().strftime("%Y-%m-%d"))); c.commit()
    rows=c.execute("SELECT * FROM deudas ORDER BY id DESC").fetchall(); c.close()
    h="<div class='card'><h2>c) 💳 DEUDAS</h2><form method='POST'>Nombre completo <input name='nombre' required> Barrio <input name='barrio'> Teléfono <input name='telefono'> DIP <input name='dip'> Método de pago <select name='metodo_pago'><option>Muni Dinero</option><option>Ecobank Móvil</option><option>Efectivo</option></select> Cuánto debe (FCFA) <input type='number' name='debe' required> Cuánto ya pagó <input type='number' name='pagado' value='0'><button>Añadir Deuda</button></form><table><tr><th>Nombre</th><th>Barrio</th><th>Teléfono</th><th>DIP</th><th>Método</th><th>Debe</th><th>Pagado</th><th>Falta</th></tr>"
    for r in rows: h+=f"<tr><td>{r['nombre']}</td><td>{r['barrio']}</td><td>{r['telefono']}</td><td>{r['dip']}</td><td>{r['metodo_pago']}</td><td>{r['debe']:,.0f}</td><td>{r['pagado']:,.0f}</td><td><b>{r['debe']-r['pagado']:,.0f}</b></td></tr>"
    h+="</table><a class='btn' href='/panel'>← Volver</a></div>"
    return render(h)
@app.route("/mensajes")
def mensajes():
    if not login_required(): return redirect("/admin")
    c=db(); rows=c.execute("SELECT * FROM pedidos ORDER BY id DESC").fetchall(); c.close()
    h="<div class='card'><h2>d) 💬 MENSAJERÍA - Pedidos de Clientes</h2>"
    if not rows: h+="<p>No hay mensajes todavía.</p>"
    for r in rows:
        h+=f"<div style='border:1px solid #ddd;padding:12px;margin:10px 0;border-radius:10px'><b>{r['nombre']}</b> - {r['telefono']} - {r['fecha']}<br>DIP: {r['dip']} | Barrio: {r['barrio']} | Ref: {r['referencia']}<br><b>Quiere:</b> {r['objetivo']}<br>Fecha quiere: {r['fecha_quiere']} | Forma: {r['forma_pago']} | Método: {r['metodo_pago']}<br><a class='btn' href='https://wa.me/240555305670?text=Hola {r['nombre']}, soy Shoping Electronico' target='_blank'>Responder por WhatsApp</a></div>"
    h+="<a class='btn' href='/panel'>← Volver</a></div>"
    return render(h)
@app.route("/publicar", methods=["GET","POST"])
def publicar():
    if not login_required(): return redirect("/admin")
    c=db()
    if request.method=="POST":
        c.execute("INSERT INTO posts(titulo,texto,video,tipo,fecha) VALUES(?,?,?,?,?)", (request.form.get("titulo"), request.form.get("texto"), request.form.get("video"), request.form.get("tipo"), datetime.now().strftime("%Y-%m-%d"))); c.commit()
    rows=c.execute("SELECT * FROM posts ORDER BY id DESC").fetchall(); c.close()
    h="<div class='card'><h2>e) 📢 PUBLICAR - Videos y Ofertas</h2><form method='POST'>Título <input name='titulo' required> Tipo <select name='tipo'><option>Oferta</option><option>Video Publicidad</option><option>Anuncio</option></select> Texto <textarea name='texto'></textarea> Enlace del Video (YouTube / TikTok / Facebook) <input name='video' placeholder='https://...'><button>Publicar para el Público</button></form>"
    for r in rows: h+=f"<div><b>{r['titulo']}</b> - {r['tipo']} <a href='/borrar-post/{r['id']}'>Borrar</a></div>"
    h+="<a class='btn' href='/panel'>← Volver</a></div>"
    return render(h)
@app.route("/borrar-post/<int:id>")
def borrar_post(id):
    if not login_required(): return redirect("/admin")
    c=db(); c.execute("DELETE FROM posts WHERE id=?", (id,)); c.commit(); c.close(); return redirect("/publicar")
@app.route("/ajustes", methods=["GET","POST"])
def ajustes():
    if not login_required(): return redirect("/admin")
    cfg=get_config()
    if request.method=="POST":
        c=db(); c.execute("UPDATE config SET admin_user=?, admin_pass=?, whatsapp=? WHERE id=1", (request.form.get("user"), request.form.get("pass"), request.form.get("whatsapp"))); c.commit(); c.close(); return redirect("/panel")
    return render(f"""
    <div class='card'><h2>⚙️ AJUSTES - Cambiar Contraseña y WhatsApp</h2>
    <form method="POST">Nombre de usuario Admin <input name="user" value="{cfg['admin_user']}">
    Contraseña nueva <input name="pass" value="{cfg['admin_pass']}">
    WhatsApp de la tienda <input name="whatsapp" value="{cfg['whatsapp']}">
    <button>Guardar Cambios</button></form>
    <p><small>Si cambias esto, la próxima vez entras con la nueva contraseña.</small></p>
    <a class='btn' href='/panel'>← Volver</a></div>
@app.route("/logout")
def logout():
    session.clear(); return redirect("/")
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
