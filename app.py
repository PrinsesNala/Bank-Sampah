import os
from dotenv import load_dotenv
from decimal import Decimal, InvalidOperation
from datetime import date
from functools import wraps
from flask import Flask, request, redirect, url_for, session, flash, render_template, abort
import mysql.connector
from mysql.connector import Error
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "ganti-secret-key-bank-sampah")
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "manajemen_bank_sampah"),
}

def db():
    return mysql.connector.connect(**DB_CONFIG)

def q(sql, params=(), one=False, commit=False):
    con = db()
    cur = con.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        data = cur.fetchone() if one else cur.fetchall()
        if commit: con.commit()
        return data
    finally:
        cur.close()
        con.close()

def execute(sql, params=()):
    con=db(); cur=con.cursor()
    try:
        cur.execute(sql, params); con.commit()
        return cur.lastrowid
    finally:
        cur.close(); con.close()

def current():
    return session.get("user")

def is_administrator(job_title):
    return str(job_title or "").strip().casefold() == "administrator"

def is_super_admin(user=None):
    user = user or current()
    return bool(user and user.get("role") == "admin")

def role_required(*roles):
    def deco(fn):
        @wraps(fn)
        def wrapped(*a, **kw):
            if not current(): return redirect(url_for("login"))
            if not is_super_admin() and current()["role"] not in roles:
                abort(403)
            return fn(*a, **kw)
        return wrapped
    return deco

def rupiah(n):
    try: return "Rp " + f"{float(n or 0):,.0f}".replace(",", ".")
    except: return "Rp 0"
app.jinja_env.filters["rp"] = rupiah


def menus_for(role):
    return {
      "nasabah":[("Dasbor","dashboard"),("Riwayat setoran","my_deposits"),("Harga sampah","prices"),("Saldo & penarikan","wallet"),("Profil saya","profile")],
      "petugas":[("Dasbor","dashboard"),("Input setoran","add_deposit"),("Daftar setoran","deposits"),("Penarikan saldo","withdrawals"),("Data nasabah","customers"),("Harga sampah","prices")],
      "pengepul":[("Dasbor","dashboard"),("Daftar harga","my_prices"),("Profil","profile")],
      "admin":[("Dasbor","dashboard"),("Input setoran","add_deposit"),("Setoran sampah","deposits"),("Penarikan saldo","withdrawals"),("Data nasabah","customers"),("Saldo nasabah","wallet"),("Data petugas","staff"),("Data pengepul","collectors"),("Jenis sampah","categories"),("Harga sampah","prices"),("Profil","profile")]
    }[role]

def page(title, body, **ctx):
    # Setiap halaman isi dirender dari file HTML di folder templates/.
    ctx.setdefault("user", current())
    content = render_template(body, **ctx)
    return render_template("base.html", title=title, user=current(),
                           menus=menus_for(current()["role"]) if current() else [],
                           content=content)

def choice_rows(source):
    sources = {
        "nasabah": ("SELECT id_nasabah AS id, nama_nasabah AS label FROM nasabah ORDER BY nama_nasabah", ()),
        "nasabah_users": ("SELECT id_user AS id, CONCAT(nama_user, ' (', username, ')') AS label FROM user WHERE role='nasabah' ORDER BY nama_user", ()),
        "petugas": ("""SELECT p.id_petugas AS id, CONCAT(p.nama_petugas, ' (', u.username, ')') AS label
            FROM petugas p JOIN user u USING(id_user) ORDER BY p.nama_petugas""", ()),
        "petugas_users": ("SELECT id_user AS id, CONCAT(nama_user, ' (', username, ')') AS label FROM user WHERE role='petugas' ORDER BY nama_user", ()),
        "pengepul": ("""SELECT p.id_pengepul AS id, CONCAT(p.nama_pengepul, ' (', u.username, ')') AS label
            FROM pengepul p JOIN user u USING(id_user) ORDER BY p.nama_pengepul""", ()),
        "pengepul_users": ("SELECT id_user AS id, CONCAT(nama_user, ' (', username, ')') AS label FROM user WHERE role='pengepul' ORDER BY nama_user", ()),
        "jenis": ("SELECT id_jenis AS id, nama_jenis AS label FROM jenis_sampah ORDER BY nama_jenis", ()),
        "setoran": ("""SELECT s.id_setoran AS id, CONCAT('#',s.id_setoran,' — ',n.nama_nasabah,' — ',DATE_FORMAT(s.tanggal_setor,'%Y-%m-%d')) AS label
            FROM setoran_sampah s JOIN nasabah n USING(id_nasabah) ORDER BY s.id_setoran DESC""", ()),
        "harga": ("""SELECT h.id_harga AS id, CONCAT(j.nama_jenis,' — ',p.nama_pengepul,' — Rp ',h.harga_per_kg,'/kg') AS label
            FROM harga_sampah h JOIN jenis_sampah j USING(id_jenis) JOIN pengepul p USING(id_pengepul)
            ORDER BY j.nama_jenis,p.nama_pengepul""", ()),
    }
    if source in ("role", "status_akun", "status_transaksi"):
        options = {
            "role": ("nasabah", "petugas", "pengepul"),
            "status_akun": ("menunggu", "disetujui", "ditolak"),
            "status_transaksi": ("menunggu", "disetujui", "ditolak"),
        }[source]
        return [{"id": option, "label": option.title()} for option in options]
    query, params = sources[source]
    return q(query, params)

def field(name, label, kind="text", required=True, choices=None):
    return {"name": name, "label": label, "kind": kind, "required": required, "choices": choices}

MODULES = {
    "accounts": {
        "title": "Akun pengguna", "endpoint": "accounts",
        "records": [{
            "key": "user", "title": "Akun pengguna", "table": "user", "pk": "id_user",
            "fields": [
                field("nama_user", "Nama lengkap"),
                field("username", "Nama pengguna"),
                field("password", "Kata sandi", "password"),
                field("role", "Peran", "select", choices="role"),
                field("status_akun", "Status akun", "select", choices="status_akun"),
            ],
            "columns": [("_id", "ID"), ("nama_user", "Nama"), ("username", "Nama pengguna"), ("role", "Peran"), ("status_akun", "Status")],
            "list_sql": "SELECT id_user AS _id,nama_user,username,role,status_akun FROM user ORDER BY id_user DESC",
        }],
    },
    "customers": {
        "title": "Data nasabah", "endpoint": "customers",
        "records": [{
            "key": "nasabah", "title": "Profil nasabah", "table": "nasabah", "pk": "id_nasabah",
            "fields": [
                field("id_user", "Akun nasabah", "select", choices="nasabah_users"),
                field("nama_nasabah", "Nama nasabah"),
                field("no_hp", "Nomor telepon"),
                field("alamat", "Alamat", "textarea"),
                field("tanggal_daftar", "Tanggal daftar", "date"),
            ],
            "columns": [("_id", "ID"), ("nama_nasabah", "Nama"), ("username", "Nama pengguna"), ("no_hp", "Telepon"), ("alamat", "Alamat"), ("tanggal_daftar", "Tanggal daftar")],
            "list_sql": """SELECT n.id_nasabah AS _id,n.nama_nasabah,u.username,n.no_hp,n.alamat,n.tanggal_daftar
                FROM nasabah n JOIN user u USING(id_user) ORDER BY n.nama_nasabah""",
        }, {
            "key": "saldo", "title": "Saldo nasabah", "table": "saldo_nasabah", "pk": "id_saldo",
            "fields": [field("id_nasabah", "Nasabah", "select", choices="nasabah"), field("saldo", "Saldo (Rp)", "decimal")],
            "columns": [("_id", "ID"), ("nama_nasabah", "Nasabah"), ("saldo", "Saldo")],
            "list_sql": """SELECT s.id_saldo AS _id,n.nama_nasabah,s.saldo
                FROM saldo_nasabah s JOIN nasabah n USING(id_nasabah) ORDER BY n.nama_nasabah""",
        }],
    },
    "staff": {
        "title": "Data petugas", "endpoint": "staff",
        "records": [{
            "key": "petugas", "title": "Petugas", "table": "petugas", "pk": "id_petugas",
            "fields": [
                field("id_user", "Akun petugas", "select", choices="petugas_users"),
                field("nama_petugas", "Nama petugas"),
                field("no_hp", "Nomor telepon"),
                field("jabatan", "Jabatan"),
            ],
            "columns": [("_id", "ID"), ("nama_petugas", "Nama"), ("username", "Nama pengguna"), ("no_hp", "Telepon"), ("jabatan", "Jabatan"), ("status_akun", "Status akun")],
            "list_sql": """SELECT p.id_petugas AS _id,p.nama_petugas,u.username,p.no_hp,p.jabatan,u.status_akun
                FROM petugas p JOIN user u USING(id_user) ORDER BY p.nama_petugas""",
        }],
    },
    "collectors": {
        "title": "Data pengepul", "endpoint": "collectors",
        "records": [{
            "key": "pengepul", "title": "Pengepul", "table": "pengepul", "pk": "id_pengepul",
            "fields": [
                field("id_user", "Akun pengepul", "select", choices="pengepul_users"),
                field("nama_pengepul", "Nama pengepul"),
                field("no_hp", "Nomor telepon"),
                field("alamat", "Alamat", "textarea"),
            ],
            "columns": [("_id", "ID"), ("nama_pengepul", "Nama"), ("username", "Nama pengguna"), ("no_hp", "Telepon"), ("alamat", "Alamat"), ("status_akun", "Status akun")],
            "list_sql": """SELECT p.id_pengepul AS _id,p.nama_pengepul,u.username,p.no_hp,p.alamat,u.status_akun
                FROM pengepul p JOIN user u USING(id_user) ORDER BY p.nama_pengepul""",
        }],
    },
    "categories": {
        "title": "Jenis sampah", "endpoint": "categories",
        "records": [{
            "key": "jenis", "title": "Jenis sampah", "table": "jenis_sampah", "pk": "id_jenis",
            "fields": [field("nama_jenis", "Nama kategori"), field("keterangan", "Keterangan", "textarea")],
            "columns": [("_id", "ID"), ("nama_jenis", "Nama kategori"), ("keterangan", "Keterangan")],
            "list_sql": "SELECT id_jenis AS _id,nama_jenis,keterangan FROM jenis_sampah ORDER BY nama_jenis",
        }],
    },
    "prices": {
        "title": "Harga sampah", "endpoint": "prices",
        "records": [{
            "key": "harga", "title": "Harga beli pengepul", "table": "harga_sampah", "pk": "id_harga",
            "fields": [
                field("id_jenis", "Kategori sampah", "select", choices="jenis"),
                field("id_pengepul", "Pengepul", "select", choices="pengepul"),
                field("harga_per_kg", "Harga per kilogram (Rp)", "decimal"),
            ],
            "columns": [("_id", "ID"), ("nama_jenis", "Kategori"), ("nama_pengepul", "Pengepul"), ("harga_per_kg", "Harga / kg"), ("tanggal_update", "Diperbarui")],
            "list_sql": """SELECT h.id_harga AS _id,j.nama_jenis,p.nama_pengepul,h.harga_per_kg,h.tanggal_update
                FROM harga_sampah h JOIN jenis_sampah j USING(id_jenis) JOIN pengepul p USING(id_pengepul)
                ORDER BY j.nama_jenis,p.nama_pengepul""",
        }],
    },
    "deposits": {
        "title": "Setoran sampah", "endpoint": "deposits",
        "records": [{
            "key": "setoran", "title": "Transaksi setoran", "table": "setoran_sampah", "pk": "id_setoran",
            "fields": [
                field("id_nasabah", "Nasabah", "select", choices="nasabah"),
                field("id_petugas", "Petugas pemroses (opsional)", "select_optional", required=False, choices="petugas"),
                field("id_pengepul", "Pengepul tujuan", "select", choices="pengepul"),
                field("total_berat", "Total berat (kg)", "decimal"),
                field("total_harga", "Total harga (Rp)", "decimal"),
                field("status_setoran", "Status", "select", choices="status_transaksi"),
            ],
            "columns": [("_id", "ID"), ("nama_nasabah", "Nasabah"), ("nama_pengepul", "Pengepul"), ("nama_petugas", "Petugas"), ("tanggal_setor", "Tanggal"), ("total_berat", "Berat (kg)"), ("total_harga", "Nilai"), ("status_setoran", "Status")],
            "list_sql": """SELECT s.id_setoran AS _id,n.nama_nasabah,p.nama_pengepul,COALESCE(t.nama_petugas,'—') AS nama_petugas,
                s.tanggal_setor,s.total_berat,s.total_harga,s.status_setoran
                FROM setoran_sampah s JOIN nasabah n USING(id_nasabah) JOIN pengepul p USING(id_pengepul)
                LEFT JOIN petugas t USING(id_petugas) ORDER BY s.tanggal_setor DESC""",
        }, {
            "key": "detail", "title": "Rincian setoran", "table": "detail_setoran", "pk": "id_detail",
            "fields": [
                field("id_setoran", "Transaksi setoran", "select", choices="setoran"),
                field("id_harga", "Kategori dan harga pengepul", "select", choices="harga"),
                field("jumlah", "Berat (kg)", "decimal"),
            ],
            "columns": [("_id", "ID"), ("setoran_label", "Transaksi"), ("nama_jenis", "Kategori"), ("nama_pengepul", "Pengepul"), ("jumlah", "Berat (kg)"), ("harga_per_kg", "Harga / kg"), ("subtotal", "Subtotal")],
            "list_sql": """SELECT d.id_detail AS _id,
                CONCAT('#',s.id_setoran,' — ',n.nama_nasabah,' — ',DATE_FORMAT(s.tanggal_setor,'%Y-%m-%d')) AS setoran_label,
                j.nama_jenis,p.nama_pengepul,d.jumlah,d.harga_per_kg,d.subtotal
                FROM detail_setoran d JOIN jenis_sampah j USING(id_jenis)
                JOIN harga_sampah h USING(id_harga) JOIN pengepul p USING(id_pengepul)
                JOIN setoran_sampah s USING(id_setoran) JOIN nasabah n USING(id_nasabah)
                ORDER BY d.id_detail DESC""",
        }],
    },
    "withdrawals": {
        "title": "Penarikan saldo", "endpoint": "withdrawals",
        "records": [{
            "key": "penarikan", "title": "Permintaan penarikan", "table": "penarikkan_saldo", "pk": "id_penarikkan",
            "fields": [
                field("id_nasabah", "Nasabah", "select", choices="nasabah"),
                field("id_petugas", "Petugas pemroses (opsional)", "select_optional", required=False, choices="petugas"),
                field("jumlah_penarikkan", "Jumlah penarikan (Rp)", "decimal"),
                field("status_penarikkan", "Status", "select", choices="status_transaksi"),
            ],
            "columns": [("_id", "ID"), ("nama_nasabah", "Nasabah"), ("nama_petugas", "Petugas"), ("saldo", "Saldo saat ini"), ("jumlah_penarikkan", "Jumlah"), ("tanggal_penarikkan", "Tanggal"), ("status_penarikkan", "Status")],
            "list_sql": """SELECT w.id_penarikkan AS _id,n.nama_nasabah,COALESCE(p.nama_petugas,'—') AS nama_petugas,
                COALESCE(s.saldo,0) AS saldo,w.jumlah_penarikkan,w.tanggal_penarikkan,w.status_penarikkan
                FROM penarikkan_saldo w JOIN nasabah n USING(id_nasabah)
                LEFT JOIN petugas p USING(id_petugas) LEFT JOIN saldo_nasabah s USING(id_nasabah)
                ORDER BY w.tanggal_penarikkan DESC""",
        }],
    },
}

def module_record(module, key):
    return next((record for record in MODULES[module]["records"] if record["key"] == key), None)

def module_page(module, title=None):
    config = MODULES[module]
    page_title = title or config["title"]
    sections = []
    selected_key = request.args.get("edit")
    selected_id = request.args.get("id")
    for record in config["records"]:
        rows = q(record["list_sql"])
        editing = None
        if is_super_admin() and selected_key == record["key"] and selected_id:
            editing = q(
                f"SELECT * FROM `{record['table']}` WHERE `{record['pk']}`=%s",
                (selected_id,), one=True,
            )
            if editing and record["key"] == "user":
                editing["password"] = ""
        fields = []
        for definition in record["fields"]:
            item = dict(definition)
            if item["choices"]:
                item["options"] = choice_rows(item["choices"])
            fields.append(item)
        sections.append({**record, "rows": rows, "editing": editing, "fields": fields})
    return page(
        page_title, "module_crud.html", module_title=page_title,
        module_endpoint=config["endpoint"], sections=sections, is_admin=is_super_admin(),
    )

def validate_module_form(record, form, editing=False):
    values = {}
    for item in record["fields"]:
        name, kind = item["name"], item["kind"]
        raw = form.get(name, "").strip()
        if kind == "password" and not raw and editing:
            continue
        if not raw:
            if item["required"] and not (kind == "password" and editing):
                raise ValueError(f"{item['label']} wajib diisi.")
            if kind == "select_optional":
                values[name] = None
            continue
        if kind in ("select", "select_optional"):
            choices = choice_rows(item["choices"])
            if raw not in {str(option["id"]) for option in choices}:
                raise ValueError(f"Pilihan {item['label'].lower()} tidak valid.")
            values[name] = int(raw) if raw.isdigit() else raw
        elif kind == "decimal":
            try:
                value = Decimal(raw)
            except InvalidOperation:
                raise ValueError(f"{item['label']} harus berupa angka yang valid.")
            if not value.is_finite() or value < 0:
                raise ValueError(f"{item['label']} tidak boleh negatif.")
            if name in ("jumlah", "jumlah_penarikkan", "total_berat") and value <= 0:
                raise ValueError(f"{item['label']} harus lebih besar dari nol.")
            values[name] = value
        elif kind == "date":
            try:
                values[name] = date.fromisoformat(raw)
            except ValueError:
                raise ValueError(f"{item['label']} tidak valid.")
        elif kind == "password":
            values[name] = generate_password_hash(raw)
        else:
            values[name] = raw
    if record["key"] == "user":
        if len(values.get("username", "")) > 50:
            raise ValueError("Nama pengguna maksimal 50 karakter.")
        if editing and str(request.form.get("record_id")) == str(current()["id"]):
            if values.get("role", "petugas") != "petugas" or values.get("status_akun", "disetujui") != "disetujui":
                raise ValueError("Peran dan status akun administrator yang sedang digunakan tidak boleh diubah.")
    if record["key"] == "petugas" and editing:
        if str(request.form.get("record_id")) == str(current().get("profile_id")):
            if values.get("jabatan", "").strip().casefold() != "administrator":
                raise ValueError("Jabatan administrator yang sedang digunakan tidak boleh diubah.")
    if record["key"] == "detail":
        price = q("""SELECT h.id_jenis,h.harga_per_kg FROM harga_sampah h
            WHERE h.id_harga=%s""", (values["id_harga"],), one=True)
        if not price:
            raise ValueError("Harga pengepul yang dipilih tidak lagi tersedia.")
        values["id_jenis"] = price["id_jenis"]
        values["harga_per_kg"] = price["harga_per_kg"]
        values["subtotal"] = values["jumlah"] * Decimal(str(price["harga_per_kg"]))
    return values

def module_submit(module):
    if not is_super_admin():
        abort(403)
    record = module_record(module, request.form.get("record_type", ""))
    if not record:
        abort(404)
    operation = request.form.get("operation")
    record_id = request.form.get("record_id", "")
    try:
        if operation == "delete":
            if not record_id.isdigit():
                raise ValueError("Data yang dipilih tidak valid.")
            if record["key"] == "user" and record_id == str(current()["id"]):
                raise ValueError("Akun administrator yang sedang digunakan tidak boleh dihapus.")
            if record["key"] == "petugas" and record_id == str(current().get("profile_id")):
                raise ValueError("Profil administrator yang sedang digunakan tidak boleh dihapus.")
            if not q(
                f"SELECT `{record['pk']}` FROM `{record['table']}` WHERE `{record['pk']}`=%s",
                (record_id,), one=True,
            ):
                raise ValueError("Data yang dipilih tidak ditemukan.")
            execute(f"DELETE FROM `{record['table']}` WHERE `{record['pk']}`=%s", (record_id,))
        elif operation in ("create", "update"):
            editing = operation == "update"
            if editing and not record_id.isdigit():
                raise ValueError("Data yang dipilih tidak valid.")
            if editing and not q(
                f"SELECT `{record['pk']}` FROM `{record['table']}` WHERE `{record['pk']}`=%s",
                (record_id,), one=True,
            ):
                raise ValueError("Data yang akan diubah tidak ditemukan.")
            values = validate_module_form(record, request.form, editing=editing)
            if record["key"] == "detail":
                columns = ["id_setoran", "id_jenis", "id_harga", "jumlah", "harga_per_kg", "subtotal"]
                values = {name: values[name] for name in columns}
            if not values:
                raise ValueError("Tidak ada perubahan untuk disimpan.")
            if editing:
                assignments = ",".join(f"`{name}`=%s" for name in values)
                execute(
                    f"UPDATE `{record['table']}` SET {assignments} WHERE `{record['pk']}`=%s",
                    tuple(values.values()) + (record_id,),
                )
            else:
                columns = list(values)
                execute(
                    f"INSERT INTO `{record['table']}` ({','.join(f'`{name}`' for name in columns)}) "
                    f"VALUES ({','.join(['%s'] * len(columns))})",
                    tuple(values[name] for name in columns),
                )
        else:
            abort(400)
        flash("Data berhasil dihapus." if operation == "delete" else
              "Data berhasil diperbarui." if operation == "update" else "Data berhasil ditambahkan.")
    except ValueError as error:
        flash(str(error), "error")
    except Error as error:
        if error.errno in (1451, 1452):
            flash("Data tidak dapat disimpan atau dihapus karena masih terhubung dengan data lain.", "error")
        elif error.errno == 1062:
            flash("Data duplikat. Periksa nilai yang harus unik.", "error")
        else:
            app.logger.exception("Database error during %s CRUD in %s", operation, module)
            flash("Perubahan gagal disimpan karena terjadi kesalahan database.", "error")
    return redirect(url_for(MODULES[module]["endpoint"]))

@app.route("/", methods=["GET"])
def index(): return redirect(url_for("dashboard") if current() else url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        username=request.form.get("username","").strip()
        password=request.form.get("password","")
        u=q("SELECT * FROM user WHERE username=%s",(username,),one=True)
        if not u or not check_password_hash(u["password"],password):
            flash("Nama pengguna atau kata sandi salah.")
        elif u["status_akun"]!="disetujui":
            flash("Akun belum disetujui atau telah ditolak.")
        else:
            role=u["role"]
            if role=="petugas":
                p=q("SELECT * FROM petugas WHERE id_user=%s",(u["id_user"],),one=True)
                role="admin" if p and is_administrator(p["jabatan"]) else "petugas"
                nama=p["nama_petugas"] if p else u["nama_user"]
            elif role=="nasabah":
                p=q("SELECT * FROM nasabah WHERE id_user=%s",(u["id_user"],),one=True); nama=p["nama_nasabah"] if p else u["nama_user"]
            else:
                p=q("SELECT * FROM pengepul WHERE id_user=%s",(u["id_user"],),one=True); nama=p["nama_pengepul"] if p else u["nama_user"]
            session["user"]={"id":u["id_user"],"username":u["username"],"role":role,"nama":nama,"profile_id":(p or {}).get({"nasabah":"id_nasabah","pengepul":"id_pengepul","petugas":"id_petugas"}.get(u["role"],"id_petugas"))}
            return redirect(url_for("dashboard"))
    body = "login_1.html"
    return render_template("base.html", title="Masuk", user=None, menus=[], content=render_template(body))

@app.route("/logout")
def logout(): session.clear(); return redirect(url_for("login"))

@app.route("/dashboard")
@role_required("nasabah","petugas","pengepul","admin")
def dashboard():
    r=current()["role"]
    if r=="nasabah":
        nid=current()["profile_id"]
        saldo=q("SELECT saldo FROM saldo_nasabah WHERE id_nasabah=%s",(nid,),one=True)
        stats=q("SELECT COUNT(*) n,COALESCE(SUM(total_berat),0) kg,COALESCE(SUM(total_harga),0) val FROM setoran_sampah WHERE id_nasabah=%s AND status_setoran='disetujui'",(nid,),one=True)
        recent=q("SELECT * FROM setoran_sampah WHERE id_nasabah=%s ORDER BY tanggal_setor DESC LIMIT 5",(nid,))
        body = "dashboard_1.html"
        return page("Dasbor",body,user=current(),saldo=saldo,stats=stats,recent=recent)
    if r in ("admin","petugas"):
        stats=q("""SELECT (SELECT COUNT(*) FROM nasabah) nasabah,(SELECT COUNT(*) FROM setoran_sampah WHERE status_setoran='menunggu') pending,(SELECT COALESCE(SUM(total_berat),0) FROM setoran_sampah WHERE MONTH(tanggal_setor)=MONTH(CURRENT_DATE()) AND YEAR(tanggal_setor)=YEAR(CURRENT_DATE())) kg,(SELECT COUNT(*) FROM penarikkan_saldo WHERE status_penarikkan='menunggu') tarik""",one=True)
        recent=q("""SELECT s.*,n.nama_nasabah,p.nama_pengepul FROM setoran_sampah s JOIN nasabah n USING(id_nasabah) JOIN pengepul p USING(id_pengepul) ORDER BY tanggal_setor DESC LIMIT 6""")
        body = "dashboard_2.html"
        return page("Dasbor",body,user=current(),stats=stats,recent=recent)
    pid=current()["profile_id"]
    prices=q("SELECT j.nama_jenis,h.harga_per_kg FROM harga_sampah h JOIN jenis_sampah j USING(id_jenis) WHERE h.id_pengepul=%s ORDER BY j.nama_jenis",(pid,))
    body = "dashboard_3.html"
    return page("Dasbor",body,user=current(),prices=prices)

def table_deposits(rows):
    if not rows:return '<div class="empty">Belum ada transaksi.</div>'
    out='<table><tr><th>ID</th><th>NASABAH</th><th>TANGGAL</th><th>BERAT</th><th>NILAI</th><th>STATUS</th></tr>'
    for x in rows:
        out+=f'<tr><td>#{x["id_setoran"]}</td><td>{x.get("nama_nasabah","-")}</td><td>{x["tanggal_setor"]}</td><td>{x["total_berat"]} kg</td><td>{rupiah(x["total_harga"])}</td><td><span class="pill {x["status_setoran"]}">{x["status_setoran"]}</span></td></tr>'
    return out+'</table>'

# Daftarkan helper sebagai global Jinja agar tersedia di semua template.
app.jinja_env.globals["table_deposits"] = table_deposits

@app.route("/setoran", methods=["GET", "POST"])
@role_required("petugas","admin")
def deposits():
    if request.method == "POST":
        return module_submit("deposits")
    return module_page("deposits")

@app.route("/setoran/tambah",methods=["GET","POST"])
@role_required("petugas","admin")
def add_deposit():
    customers=q("SELECT id_nasabah,nama_nasabah FROM nasabah ORDER BY nama_nasabah")
    collectors=q("SELECT id_pengepul,nama_pengepul FROM pengepul ORDER BY nama_pengepul")
    cats=q("SELECT * FROM jenis_sampah ORDER BY nama_jenis")
    if request.method=="POST":
        try:
            nid=int(request.form.get("nasabah", ""))
            cid=int(request.form.get("pengepul", ""))
        except ValueError:
            flash("Pilih nasabah dan pengepul yang valid.", "error")
            return redirect(url_for("add_deposit"))
        if nid not in {x["id_nasabah"] for x in customers} or cid not in {x["id_pengepul"] for x in collectors}:
            flash("Nasabah atau pengepul yang dipilih tidak tersedia.", "error")
            return redirect(url_for("add_deposit"))
        ids=request.form.getlist("jenis[]"); weights=request.form.getlist("berat[]")
        if len(ids) != len(weights):
            flash("Rincian kategori dan berat tidak cocok.", "error")
            return redirect(url_for("add_deposit"))
        category_ids={x["id_jenis"] for x in cats}
        lines=[]; total=Decimal("0"); kg=Decimal("0")
        for jid,w in zip(ids,weights):
            if not w: continue
            try:
                jid=int(jid)
                weight=Decimal(w)
            except (ValueError, InvalidOperation):
                flash("Kategori atau berat setoran tidak valid.", "error")
                return redirect(url_for("add_deposit"))
            if jid not in category_ids or not weight.is_finite() or weight <= 0:
                flash("Pilih kategori yang tersedia dan masukkan berat lebih dari nol.", "error")
                return redirect(url_for("add_deposit"))
            h=q("SELECT * FROM harga_sampah WHERE id_jenis=%s AND id_pengepul=%s",(jid,cid),one=True)
            if not h:
                flash("Harga untuk kategori yang dipilih belum tersedia.", "error")
                return redirect(url_for("add_deposit"))
            sub=weight*Decimal(str(h["harga_per_kg"])); total+=sub; kg+=weight
            lines.append((jid,h["id_harga"],weight,h["harga_per_kg"],sub))
        if not lines:
            flash("Tambahkan minimal satu jenis sampah dengan berat valid.", "error")
            return redirect(url_for("add_deposit"))
        con=db(); cur=con.cursor()
        try:
            cur.execute("INSERT INTO setoran_sampah(id_nasabah,id_petugas,id_pengepul,total_berat,total_harga,status_setoran) VALUES(%s,%s,%s,%s,%s,'menunggu')",(nid,current()["profile_id"],cid,kg,total))
            sid=cur.lastrowid
            for line in lines: cur.execute("INSERT INTO detail_setoran(id_setoran,id_jenis,id_harga,jumlah,harga_per_kg,subtotal) VALUES(%s,%s,%s,%s,%s,%s)",(sid,*line))
            con.commit()
        finally: cur.close(); con.close()
        flash("Setoran berhasil dicatat dan menunggu pemeriksaan."); return redirect(url_for("deposits"))
    body = "add_deposit_1.html"
    return page("Input setoran",body,customers=customers,collectors=collectors,cats=cats)

@app.route("/setoran/<int:sid>/<action>",methods=["POST"])
@role_required("petugas","admin")
def deposit_action(sid,action):
    if action not in ("disetujui","ditolak"): abort(404)
    con=db(); cur=con.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM setoran_sampah WHERE id_setoran=%s FOR UPDATE",(sid,)); s=cur.fetchone()
        if not s: abort(404)
        if s["status_setoran"]!="menunggu": flash("Setoran sudah diproses."); return redirect(url_for("deposits"))
        cur.execute("UPDATE setoran_sampah SET status_setoran=%s,id_petugas=%s WHERE id_setoran=%s",(action,current()["profile_id"],sid))
        if action=="disetujui":
            cur.execute("INSERT INTO saldo_nasabah(id_nasabah,saldo) VALUES(%s,%s) ON DUPLICATE KEY UPDATE saldo=saldo+VALUES(saldo)",(s["id_nasabah"],s["total_harga"]))
        con.commit()
    finally: cur.close(); con.close()
    flash("Status setoran diperbarui."); return redirect(url_for("deposits"))

@app.route("/harga", methods=["GET", "POST"])
@role_required("nasabah","petugas","admin")
def prices():
    if request.method == "POST":
        return module_submit("prices")
    if is_super_admin():
        return module_page("prices")
    rows=q("""SELECT p.id_pengepul,p.nama_pengepul,j.nama_jenis,h.harga_per_kg,h.tanggal_update
        FROM harga_sampah h JOIN pengepul p USING(id_pengepul)
        JOIN jenis_sampah j USING(id_jenis) ORDER BY p.nama_pengepul,j.nama_jenis""")
    return page("Harga sampah", "prices_1.html", rows=rows)

@app.route("/harga-saya",methods=["GET","POST"])
@role_required("pengepul")
def my_prices():
    if is_super_admin():
        return module_page("prices")
    cats=q("SELECT * FROM jenis_sampah ORDER BY nama_jenis"); pid=current()["profile_id"]
    if request.method=="POST":
        try:
            jid=int(request.form.get("jenis", ""))
            price=Decimal(request.form.get("harga", ""))
        except (ValueError, InvalidOperation):
            flash("Harga dan kategori tidak valid.", "error")
            return redirect(url_for("my_prices"))
        if jid not in {category["id_jenis"] for category in cats}:
            flash("Kategori sampah yang dipilih tidak tersedia.", "error")
            return redirect(url_for("my_prices"))
        if not price.is_finite() or price < 0:
            flash("Harga harus berupa angka nol atau lebih.", "error")
            return redirect(url_for("my_prices"))
        execute("INSERT INTO harga_sampah(id_jenis,id_pengepul,harga_per_kg) VALUES(%s,%s,%s) ON DUPLICATE KEY UPDATE harga_per_kg=VALUES(harga_per_kg),tanggal_update=CURRENT_TIMESTAMP",(jid,pid,price))
        flash("Harga berhasil disimpan."); return redirect(url_for("my_prices"))
    rows=q("SELECT h.*,j.nama_jenis FROM harga_sampah h JOIN jenis_sampah j USING(id_jenis) WHERE id_pengepul=%s ORDER BY j.nama_jenis",(pid,))
    body = "my_prices_1.html"
    return page("Daftar harga",body,cats=cats,rows=rows)

@app.route("/saldo",methods=["GET","POST"])
@role_required("nasabah")
def wallet():
    if is_super_admin():
        return module_page("customers", "Nasabah dan saldo")
    nid=current()["profile_id"]
    if request.method=="POST":
        try: amount=Decimal(request.form.get("jumlah", ""))
        except InvalidOperation: amount=Decimal(0)
        bal=q("SELECT saldo FROM saldo_nasabah WHERE id_nasabah=%s",(nid,),one=True)
        if not amount.is_finite() or amount<=0 or not bal or amount>Decimal(str(bal["saldo"])):
            flash("Jumlah penarikan tidak valid atau melebihi saldo.")
        else:
            execute("INSERT INTO penarikkan_saldo(id_nasabah,jumlah_penarikkan,status_penarikkan) VALUES(%s,%s,'menunggu')",(nid,amount))
            flash("Pengajuan penarikan berhasil dikirim.")
        return redirect(url_for("wallet"))
    bal=q("SELECT saldo FROM saldo_nasabah WHERE id_nasabah=%s",(nid,),one=True)
    rows=q("SELECT * FROM penarikkan_saldo WHERE id_nasabah=%s ORDER BY tanggal_penarikkan DESC",(nid,))
    body = "wallet_1.html"
    return page("Saldo & penarikan",body,bal=bal,rows=rows)

@app.route("/penarikan", methods=["GET", "POST"])
@role_required("petugas","admin")
def withdrawals():
    if request.method == "POST":
        return module_submit("withdrawals")
    return module_page("withdrawals")

@app.route("/penarikan/<int:wid>/<action>",methods=["POST"])
@role_required("petugas","admin")
def withdraw_action(wid,action):
    if action not in ("disetujui","ditolak"): abort(404)
    con=db(); cur=con.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM penarikkan_saldo WHERE id_penarikkan=%s FOR UPDATE",(wid,)); w=cur.fetchone()
        if not w or w["status_penarikkan"]!="menunggu": flash("Pengajuan tidak ditemukan atau sudah diproses.")
        else:
            cur.execute("SELECT saldo FROM saldo_nasabah WHERE id_nasabah=%s FOR UPDATE",(w["id_nasabah"],)); b=cur.fetchone()
            if action=="disetujui" and (not b or Decimal(str(b["saldo"]))<Decimal(str(w["jumlah_penarikkan"]))):
                flash("Saldo tidak mencukupi; penarikan tidak dapat disetujui.")
            else:
                cur.execute("UPDATE penarikkan_saldo SET status_penarikkan=%s,id_petugas=%s WHERE id_penarikkan=%s",(action,current()["profile_id"],wid))
                if action=="disetujui": cur.execute("UPDATE saldo_nasabah SET saldo=saldo-%s WHERE id_nasabah=%s",(w["jumlah_penarikkan"],w["id_nasabah"]))
                flash("Pengajuan penarikan diproses.")
        con.commit()
    finally: cur.close(); con.close()
    return redirect(url_for("withdrawals"))

@app.route("/nasabah", methods=["GET", "POST"])
@role_required("petugas","admin")
def customers():
    if request.method == "POST":
        return module_submit("customers")
    return module_page("customers")

@app.route("/akun", methods=["GET", "POST"])
@role_required("admin")
def accounts():
    if request.method == "POST":
        return module_submit("accounts")
    return module_page("accounts")

@app.route("/jenis", methods=["GET", "POST"])
@role_required("admin")
def categories():
    if request.method == "POST":
        return module_submit("categories")
    return module_page("categories")

@app.route("/petugas", methods=["GET", "POST"])
@role_required("admin")
def staff():
    if request.method == "POST":
        return module_submit("staff")
    return module_page("staff")

@app.route("/pengepul", methods=["GET", "POST"])
@role_required("admin")
def collectors():
    if request.method == "POST":
        return module_submit("collectors")
    return module_page("collectors")

@app.route("/profil")
@role_required("nasabah","pengepul","petugas","admin")
def profile():
    u=current()
    if u["role"]=="nasabah":
        x=q("SELECT n.*,u.username,u.status_akun FROM nasabah n JOIN user u USING(id_user) WHERE n.id_nasabah=%s",(u["profile_id"],),one=True)
        body = "profile_1.html"
    elif u["role"]=="pengepul":
        x=q("SELECT p.*,u.username,u.status_akun FROM pengepul p JOIN user u USING(id_user) WHERE p.id_pengepul=%s",(u["profile_id"],),one=True)
        body = "profile_2.html"
    else:
        x=q("SELECT p.*,u.username,u.status_akun FROM petugas p JOIN user u USING(id_user) WHERE p.id_petugas=%s",(u["profile_id"],),one=True)
        body = "profile_3.html"
    return page("Profil saya",body,x=x,user=u)

@app.route("/setoran-saya")
@role_required("nasabah")
def my_deposits():
    if is_super_admin():
        return module_page("deposits")
    rows=q("SELECT * FROM setoran_sampah WHERE id_nasabah=%s ORDER BY tanggal_setor DESC",(current()["profile_id"],))
    body = "my_deposits_1.html"
    return page("Riwayat setoran",body,rows=rows)

@app.errorhandler(403)
def forbidden(e): return "Akses ditolak. Anda tidak memiliki izin membuka halaman ini.",403

@app.errorhandler(500)
def server_error(e): return "Terjadi kesalahan server. Periksa konfigurasi database dan terminal Flask.",500

if __name__=="__main__":
    app.run(host="127.0.0.1",port=int(os.getenv("PORT","5000")),debug=True)
