import re
from flask import Flask, request, jsonify
from flask_cors import CORS
import pyodbc
import hashlib
from datetime import datetime

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, allow_headers=["Content-Type", "Role", "Email"], supports_credentials=True)

# Conectare la MS SQL Server Express
conn = pyodbc.connect(
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=Narcis-Dan2021\\SQLEXPRESS;"
    "Database=Firma de curierat;"
    "Trusted_Connection=yes;"
)
cursor = conn.cursor()

def is_admin(request):
    return request.headers.get("Role") == "ADMIN"

def is_operator(request):
    return request.headers.get("Role") != "ADMIN"

# Functie pentru hash parola
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@app.before_request
def debug_headers():
    print("HEADERS PRIMITE:", dict(request.headers))

# TEST - Verifică conexiunea la bază
@app.route('/health', methods=['GET'])
def health():
    try:
        cursor.execute("SELECT COUNT(*) FROM Utilizator")
        count = cursor.fetchone()[0]
        return jsonify({"status": "ok", "users_count": count})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# LOGIN
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = hash_password(data.get('password'))

    cursor.execute("""
        SELECT email, rol
        FROM Utilizator
        WHERE email = ? AND parola = ?
    """, (email, password))

    user = cursor.fetchone()

    if user:
        return jsonify({
            "message": "Autentificare reușită!",
            "success": True,
            "rol": user[1]   # ADMIN sau OPERATOR
        })
    else:
        return jsonify({"message": "Email sau parolă incorectă!", "success": False})

# REGISTER
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password_raw = data.get('password')  # parola nehash-uită
    data_creare = datetime.now()

    # Verificare nume_utilizator - cel puțin o literă
    if not re.search(r'[A-Za-z]', username):
        return jsonify({"message": "Numele utilizator trebuie să conțină cel puțin o literă!"})

    # Verificare email - format *@*.com
    if not re.match(r"[^@]+@[^@]+\.com$", email):
        return jsonify({"message": "Email invalid! Trebuie să fie de tip *@*.com"})

    # Verificare parola
    if len(password_raw) < 8 \
       or not re.search(r'[A-Z]', password_raw) \
       or not re.search(r'[a-z]', password_raw) \
       or not re.search(r'[0-9]', password_raw):
        return jsonify({"message": "Parola trebuie să aibă minim 8 caractere, o literă mare, o literă mică și o cifră!"})

    # Hash parola
    password = hash_password(password_raw)

    # Verifică dacă email-ul există deja
    cursor.execute("SELECT * FROM Utilizator WHERE email=?", (email,))
    if cursor.fetchone():
        return jsonify({"message": "Email deja înregistrat!"})
    
    # Inserare în baza de date
    cursor.execute(
        "INSERT INTO Utilizator (email, nume_utilizator, parola, data_creare, rol) VALUES (?, ?, ?, ?, ?)",
        (email, username, password, data_creare, "OPERATOR")
    )
    conn.commit()

    # Return cu success True
    return jsonify({
        "message": "Cont creat cu succes!",
        "success": True,       
        "email": email,        
        "rol": "OPERATOR"      # rolul implicit la înregistrare
    })

#------------------------- ADMIN -------------------------
# ADMIN - Obține detalii utilizator după email
@app.route('/admin/me', methods=['GET'])
def admin_me():
    email = request.headers.get("Email")
    print("Header Email primit:", email)  # DEBUG

    if not email:
        return jsonify({"success": False, "error": "Email header missing"}), 400

    cursor.execute("SELECT nume_utilizator, rol FROM Utilizator WHERE email=?", (email,))
    row = cursor.fetchone()

    print("Row din DB:", row)  # DEBUG

    if not row:
        return jsonify({"success": False, "error": "Utilizator inexistent"}), 404

    if row[1] != "ADMIN":
        return jsonify({"success": False, "error": "Acces interzis"}), 403

    return jsonify({
        "success": True,
        "nume_utilizator": row[0],
        "rol": row[1]
    })

# ADMIN - Obține toți curierii
@app.route('/admin/curieri', methods=['GET'])
def get_curieri():
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    cursor = conn.cursor()  

    cursor.execute("""
        SELECT 
            c.id_curier, c.nume, c.prenume, c.cnp, c.telefon,
            c.data_nasterii, c.data_angajarii, c.zona_activitate,
            a.judet, a.oras, a.cod_postal, a.strada, a.numar,
            d.nume
        FROM Curier c
        JOIN Adresa a ON c.id_adresa = a.id_adresa
        JOIN Depozit d ON c.id_depozit = d.id_depozit
    """)

    rows = cursor.fetchall()
    cursor.close()          

    curieri = [{
        "id": r[0],
        "nume": r[1],
        "prenume": r[2],
        "cnp": r[3],
        "telefon": r[4],
        "data_nasterii": r[5],
        "data_angajarii": r[6],
        "zona": r[7],
        "judet": r[8],
        "oras": r[9],
        "cod_postal": r[10],
        "strada": r[11],
        "numar": r[12],
        "depozit": r[13]
    } for r in rows]

    return jsonify({"success": True, "curieri": curieri})

# ADMIN - Adaugă curier
@app.route('/admin/curieri', methods=['POST'])
def add_curier():
    if not is_admin(request):
        return jsonify({"success": False, "error": "Acces interzis"}), 403

    try:
        d = request.json
        print("DATE PRIMITE:", d)

        # Validări de bază
        if not re.fullmatch(r'\d{13}', d.get('cnp','')):
            return jsonify({"success": False, "error": "CNP invalid"}), 400
        if not re.fullmatch(r'\d{10}', d.get('telefon','')):
            return jsonify({"success": False, "error": "Telefon invalid"}), 400
        if d.get('data_nasterii','') >= d.get('data_angajarii',''):
            return jsonify({"success": False, "error": "Data angajării trebuie după data nașterii"}), 400

        # Verificare depozit după nume
        nume_depozit = d.get('nume_depozit')
        cursor.execute("SELECT id_depozit FROM Depozit WHERE nume = ?", (nume_depozit,))
        row = cursor.fetchone()
        if not row:
            return jsonify({"success": False, "error": f"Depozitul '{nume_depozit}' nu există!"}), 400
        id_depozit = row[0]

        # Toate câmpurile adresei trebuie să fie completate
        if not all([d.get('judet'), d.get('oras'), d.get('cod_postal'), d.get('strada'), d.get('numar')]):
            return jsonify({"success": False, "error": "Toate câmpurile adresei trebuie completate!"}), 400

        # Caută adresa
        cursor.execute("""
            SELECT id_adresa FROM Adresa
            WHERE judet=? AND oras=? AND cod_postal=? AND strada=? AND numar=?
        """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))
        row = cursor.fetchone()

        if row:
            id_adresa = row[0]  # adresa există deja
        else:
            # adresa nu există → inserare nouă
            cursor.execute("""
                INSERT INTO Adresa (judet, oras, cod_postal, strada, numar)
                VALUES (?, ?, ?, ?, ?)
            """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))
            
            cursor.execute("""
                SELECT id_adresa FROM Adresa
                WHERE judet=? AND oras=? AND cod_postal=? AND strada=? AND numar=?
            """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))
            id_adresa = cursor.fetchone()[0]

            if not id_adresa:
                raise Exception("Nu s-a putut obține ID-ul adresei")

        # Inserează curierul
        cursor.execute("""
            INSERT INTO Curier
            (nume, prenume, cnp, telefon, data_nasterii, data_angajarii, zona_activitate, id_adresa, id_depozit)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            d['nume'], d['prenume'], d['cnp'], d['telefon'],
            d['data_nasterii'], d['data_angajarii'],
            d['zona_activitate'], id_adresa, id_depozit
        ))

        conn.commit()
        return jsonify({"success": True, "message": "Curier și adresa adăugate cu succes!"})

    except Exception as e:
        print("EROARE:", e)
        return jsonify({"success": False, "error": str(e)}), 500

# ADMIN - Modifică curier
@app.route('/admin/curieri/find', methods=['GET'])
def find_curier():
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    nume = request.args.get('nume')
    prenume = request.args.get('prenume')

    cursor.execute("""
    SELECT 
    c.id_curier, c.nume, c.prenume, c.cnp, c.telefon,
    c.data_nasterii, c.data_angajarii, c.zona_activitate,
    a.judet, a.oras, a.cod_postal, a.strada, a.numar,
    d.nume
    FROM Curier c
    JOIN Adresa a ON c.id_adresa = a.id_adresa
    JOIN Depozit d ON c.id_depozit = d.id_depozit
    WHERE c.nume=? AND c.prenume=?
    """, (nume, prenume))

    row = cursor.fetchone()

    if not row:
        return jsonify({"success": False, "error": "Curier inexistent"})

    curier = {
    "id_curier": row[0],
    "nume": row[1],
    "prenume": row[2],
    "cnp": row[3],
    "telefon": row[4],
    "data_nasterii": row[5],
    "data_angajarii": row[6],
    "zona_activitate": row[7],
    "adresa": {
        "judet": row[8],
        "oras": row[9],
        "cod_postal": row[10],
        "strada": row[11],
        "numar": row[12]
    },
    "depozit": row[13]
    }

    return jsonify({"success": True, "curier": curier})

@app.route('/admin/curieri/<int:id>', methods=['PUT'])
def update_curier(id):
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    try:
        d = request.json

        # Validări
        if not re.fullmatch(r'\d{13}', d.get('cnp','')):
            return jsonify({"success": False, "error": "CNP invalid"}), 400
        if not re.fullmatch(r'\d{10}', d.get('telefon','')):
            return jsonify({"success": False, "error": "Telefon invalid"}), 400
        if d.get('data_nasterii','') >= d.get('data_angajarii',''):
            return jsonify({"success": False, "error": "Data angajării trebuie după data nașterii"}), 400

        # Verificare depozit
        nume_depozit = d.get('nume_depozit')
        cursor.execute("SELECT id_depozit FROM Depozit WHERE nume = ?", (nume_depozit,))
        row = cursor.fetchone()
        if not row:
            return jsonify({"success": False, "error": f"Depozitul '{nume_depozit}' nu există!"}), 400
        id_depozit = row[0]

        # Verificare/creare adresă
        cursor.execute("""
            SELECT id_adresa FROM Adresa
            WHERE judet=? AND oras=? AND cod_postal=? AND strada=? AND numar=?
        """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))
        row = cursor.fetchone()
        if row:
            id_adresa = row[0]
        else:
            cursor.execute("""
                INSERT INTO Adresa (judet, oras, cod_postal, strada, numar)
                VALUES (?, ?, ?, ?, ?)
            """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))
            cursor.execute("""
                SELECT id_adresa FROM Adresa
                WHERE judet=? AND oras=? AND cod_postal=? AND strada=? AND numar=?
            """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))
            id_adresa = cursor.fetchone()[0]
            if not id_adresa:
                raise Exception("Nu s-a putut obține ID-ul adresei")

        # Update Curier
        cursor.execute("""
            UPDATE Curier
            SET nume=?, prenume=?, cnp=?, telefon=?, data_nasterii=?, data_angajarii=?,
                zona_activitate=?, id_adresa=?, id_depozit=?
            WHERE id_curier=?
        """, (d['nume'], d['prenume'], d['cnp'], d['telefon'],
              d['data_nasterii'], d['data_angajarii'], d['zona_activitate'],
              id_adresa, id_depozit, id))

        conn.commit()
        return jsonify({"success": True})

    except Exception as e:
        print("EROARE UPDATE CURIER:", e)
        return jsonify({"success": False, "error": str(e)}), 500

# ADMIN - Șterge curier
@app.route('/admin/curieri/redirect_delete', methods=['POST'])
def redirect_delete_curier():
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    data = request.json
    nume_de_sters = data.get("nume_de_sters")
    prenume_de_sters = data.get("prenume_de_sters")
    nume_redir = data.get("nume_redir")
    prenume_redir = data.get("prenume_redir")

    try:
        # Obținem id-ul curierului de șters
        cursor.execute("SELECT id_curier FROM Curier WHERE nume=? AND prenume=?", (nume_de_sters, prenume_de_sters))
        row = cursor.fetchone()
        if not row:
            return jsonify({"success": False, "error": "Curier de șters inexistent"}), 400
        curier_de_sters = row[0]

        # Verificăm dacă are comenzi
        cursor.execute("SELECT COUNT(*) FROM Comanda WHERE id_curier=?", (curier_de_sters,))
        comenzi_count = cursor.fetchone()[0]

        if comenzi_count > 0:
            # Dacă are comenzi, trebuie să existe un curier pentru redirecționare
            if not nume_redir or not prenume_redir:
                return jsonify({"success": False, "error": "Curierul are comenzi! Trebuie specificat curierul pentru redirecționare"}), 400
            
            # Obținem id-ul curierului pentru redirecționare
            cursor.execute("SELECT id_curier FROM Curier WHERE nume=? AND prenume=?", (nume_redir, prenume_redir))
            row = cursor.fetchone()
            if not row:
                return jsonify({"success": False, "error": "Curier pentru redirecționare inexistent"}), 400
            curier_redir = row[0]

            # Redirecționăm comenzile
            cursor.execute("UPDATE Comanda SET id_curier=? WHERE id_curier=?", (curier_redir, curier_de_sters))

        # Ștergem înregistrările din Orar pentru curierul șters
        cursor.execute("DELETE FROM Orar WHERE id_curier=?", (curier_de_sters,))

        # Ștergem curierul
        cursor.execute("DELETE FROM Curier WHERE id_curier=?", (curier_de_sters,))
        conn.commit()

        return jsonify({"success": True, "message": "Curier șters cu succes!"})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ADMIN - Obține toate depozitele
@app.route('/admin/depozite', methods=['GET'])
def get_depozite():
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    cursor = conn.cursor() 

    cursor.execute("""
        SELECT
            d.id_depozit,
            d.nume,
            d.capacitate,
            d.[status],
            a.judet,
            a.oras,
            a.cod_postal,
            a.strada,
            a.numar
        FROM Depozit d
        JOIN Adresa a ON d.id_adresa = a.id_adresa
    """)

    rows = cursor.fetchall()
    cursor.close()         

    depozite = [{
        "id": r[0],
        "nume": r[1],
        "capacitate": r[2],
        "status": r[3],
        "judet": r[4],
        "oras": r[5],
        "cod_postal": r[6],
        "strada": r[7],
        "numar": r[8]
    } for r in rows]

    return jsonify({"success": True, "depozite": depozite})

# ADMIN - Adaugă depozit
@app.route('/admin/depozite', methods=['POST'])
def add_depozit():
    if not is_admin(request):
        return jsonify({"success": False, "error": "Acces interzis"}), 403

    try:
        d = request.json
        print("DATE PRIMITE:", d)

        # Validări de bază
        if not d.get('nume'):
            return jsonify({"success": False, "error": "Numele depozitului este obligatoriu"}), 400

        if not isinstance(d.get('capacitate'), int) or d['capacitate'] <= 0:
            return jsonify({"success": False, "error": "Capacitate invalidă"}), 400

        if d.get('status') not in ["DESCHIS", "IN RENOVARE", "INCHIS"]:
            return jsonify({"success": False, "error": "Status invalid"}), 400

        # Adresă completă
        if not all([d.get('judet'), d.get('oras'), d.get('cod_postal'), d.get('strada'), d.get('numar')]):
            return jsonify({"success": False, "error": "Toate câmpurile adresei sunt obligatorii"}), 400

        # Verifică / creează adresa
        cursor.execute("""
            SELECT id_adresa FROM Adresa
            WHERE judet=? AND oras=? AND cod_postal=? AND strada=? AND numar=?
        """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))
        row = cursor.fetchone()

        if row:
            id_adresa = row[0]
        else:
            cursor.execute("""
                INSERT INTO Adresa (judet, oras, cod_postal, strada, numar)
                VALUES (?, ?, ?, ?, ?)
            """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))

            cursor.execute("""
                SELECT id_adresa FROM Adresa
                WHERE judet=? AND oras=? AND cod_postal=? AND strada=? AND numar=?
            """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))
            id_adresa = cursor.fetchone()[0]

        # Inserează depozitul
        cursor.execute("""
            INSERT INTO Depozit (nume, capacitate, status, id_adresa)
            VALUES (?, ?, ?, ?)
        """, (
            d['nume'],
            d['capacitate'],
            d['status'],
            id_adresa
        ))

        conn.commit()
        return jsonify({"success": True, "message": "Depozit adăugat cu succes!"})

    except Exception as e:
        print("EROARE:", e)
        return jsonify({"success": False, "error": str(e)}), 500

# ADMIN - Modifică depozit
@app.route('/admin/depozite/find', methods=['GET'])
def find_depozit():
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    nume = request.args.get('nume')
    if not nume:
        return jsonify({"success": False, "error": "Numele depozitului este necesar"}), 400

    cursor.execute("""
        SELECT 
            d.id_depozit, d.nume, d.capacitate, d.status,
            a.judet, a.oras, a.cod_postal, a.strada, a.numar
        FROM Depozit d
        JOIN Adresa a ON d.id_adresa = a.id_adresa
        WHERE d.nume=?
    """, (nume,))
    
    row = cursor.fetchone()
    if not row:
        return jsonify({"success": False, "error": "Depozit inexistent"})

    depozit = {
        "id_depozit": row[0],
        "nume": row[1],
        "capacitate": row[2],
        "status": row[3],
        "adresa": {
            "judet": row[4],
            "oras": row[5],
            "cod_postal": row[6],
            "strada": row[7],
            "numar": row[8]
        }
    }

    return jsonify({"success": True, "depozit": depozit})

@app.route('/admin/depozite/<int:id>', methods=['PUT'])
def update_depozit(id):
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    try:
        d = request.json

        # Validări minime
        if not d.get("nume") or not d.get("capacitate") or not d.get("status"):
            return jsonify({"success": False, "error": "Câmpuri lipsă"}), 400

        # Verificare/creare adresă
        cursor.execute("""
            SELECT id_adresa FROM Adresa
            WHERE judet=? AND oras=? AND cod_postal=? AND strada=? AND numar=?
        """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))
        row = cursor.fetchone()
        if row:
            id_adresa = row[0]
        else:
            cursor.execute("""
                INSERT INTO Adresa (judet, oras, cod_postal, strada, numar)
                VALUES (?, ?, ?, ?, ?)
            """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))
            cursor.execute("""
                SELECT id_adresa FROM Adresa
                WHERE judet=? AND oras=? AND cod_postal=? AND strada=? AND numar=?
            """, (d['judet'], d['oras'], d['cod_postal'], d['strada'], d['numar']))
            id_adresa = cursor.fetchone()[0]
            if not id_adresa:
                raise Exception("Nu s-a putut obține ID-ul adresei")

        # Update depozit
        cursor.execute("""
            UPDATE Depozit
            SET nume=?, capacitate=?, status=?, id_adresa=?
            WHERE id_depozit=?
        """, (d['nume'], d['capacitate'], d['status'], id_adresa, id))

        conn.commit()
        return jsonify({"success": True})

    except Exception as e:
        print("EROARE UPDATE DEPOZIT:", e)
        return jsonify({"success": False, "error": str(e)}), 500

# ADMIN - Șterge depozit
@app.route('/admin/depozite/redirect_delete', methods=['POST'])
def redirect_delete_depozit():
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    data = request.json
    nume_de_sters = data.get("nume_de_sters")
    nume_redir = data.get("nume_redir")  

    try:
        # Obținem id-ul depozitului de șters
        cursor.execute("SELECT id_depozit FROM Depozit WHERE nume=?", (nume_de_sters,))
        row = cursor.fetchone()
        if not row:
            return jsonify({"success": False, "error": "Depozit de șters inexistent"}), 400
        dep_de_sters = row[0]

        # Verificăm câți curieri sunt la depozit
        cursor.execute("SELECT COUNT(*) FROM Curier WHERE id_depozit=?", (dep_de_sters,))
        curieri_count = cursor.fetchone()[0]

        if curieri_count > 0:
            # Dacă sunt curieri, trebuie depozit țintă
            if not nume_redir:
                return jsonify({"success": False, "error": "Depozitul are curieri! Trebuie specificat depozit țintă"}), 400

            cursor.execute("SELECT id_depozit FROM Depozit WHERE nume=?", (nume_redir,))
            row = cursor.fetchone()
            if not row:
                return jsonify({"success": False, "error": "Depozit țintă inexistent"}), 400
            dep_redir = row[0]

            # Mutăm curierii la depozitul țintă
            cursor.execute("UPDATE Curier SET id_depozit=? WHERE id_depozit=?", (dep_redir, dep_de_sters))

        # Ștergem tranziturile care conțineau depozitul șters
        cursor.execute("DELETE FROM Tranzit WHERE id_depozit=?", (dep_de_sters,))

        # Ștergem depozitul
        cursor.execute("DELETE FROM Depozit WHERE id_depozit=?", (dep_de_sters,))

        conn.commit()
        return jsonify({"success": True, "message": "Depozit șters, curieri redirecționați și tranzit curățat"})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ADMIN - Obține toate mașinile
@app.route('/admin/masini', methods=['GET'])
def get_masini():
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id_masina,
            marca,
            capacitate,
            an_fabricatie,
            numar_inmatriculare
        FROM Masina
    """)

    rows = cursor.fetchall()
    cursor.close()

    masini = []
    for r in rows:
        masini.append({
            "id_masina": r[0],
            "marca": r[1],
            "capacitate": r[2],
            "an_fabricatie": r[3],
            "numar_inmatriculare": r[4]
        })

    return jsonify({"success": True, "masini": masini})

# ADMIN - Adaugă mașină
@app.route('/admin/masini', methods=['POST'])
def add_masina():
    if not is_admin(request):
        return jsonify({"success": False, "error": "Acces interzis"}), 403

    try:
        d = request.json
        print("DATE PRIMITE:", d)

        # Validări
        if not d.get('marca'):
            return jsonify({"success": False, "error": "Marca este obligatorie"}), 400

        if not isinstance(d.get('capacitate'), int) or d['capacitate'] <= 0:
            return jsonify({"success": False, "error": "Capacitate invalidă"}), 400

        if not isinstance(d.get('an_fabricatie'), int) or d['an_fabricatie'] < 1886:
            return jsonify({"success": False, "error": "An fabricație invalid"}), 400

        if not d.get('numar_inmatriculare'):
            return jsonify({"success": False, "error": "Nr. înmatriculare este obligatoriu"}), 400

        # Verifică dacă mașina există deja după nr. înmatriculare
        cursor.execute("""
            SELECT id_masina FROM Masina
            WHERE numar_inmatriculare=?
        """, (d['numar_inmatriculare'],))
        row = cursor.fetchone()

        if row:
            return jsonify({"success": False, "error": "Mașina cu acest nr. înmatriculare există deja"}), 400

        # Inserează mașina
        cursor.execute("""
            INSERT INTO Masina (marca, capacitate, an_fabricatie, numar_inmatriculare)
            VALUES (?, ?, ?, ?)
        """, (
            d['marca'],
            d['capacitate'],
            d['an_fabricatie'],
            d['numar_inmatriculare']
        ))

        conn.commit()
        return jsonify({"success": True, "message": "Mașina adăugată cu succes!"})

    except Exception as e:
        print("EROARE:", e)
        return jsonify({"success": False, "error": str(e)}), 500

# ADMIN - Modifică mașină
@app.route('/admin/masini/find', methods=['GET'])
def find_masina():
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    nr = request.args.get('nr')
    if not nr:
        return jsonify({"success": False, "error": "Numărul de înmatriculare este necesar"}), 400

    cursor.execute("""
        SELECT id_masina, marca, capacitate, an_fabricatie, numar_inmatriculare
        FROM Masina
        WHERE numar_inmatriculare=?
    """, (nr,))

    row = cursor.fetchone()
    if not row:
        return jsonify({"success": False, "error": "Mașina inexistentă"}), 404

    masina = {
        "id_masina": row[0],
        "marca": row[1],
        "capacitate": row[2],
        "an_fabricatie": row[3],
        "numar_inmatriculare": row[4]
    }

    return jsonify({"success": True, "masina": masina})

@app.route('/admin/masini/<int:id>', methods=['PUT'])
def update_masina(id):
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    try:
        d = request.json

        # Validări minime
        if not d.get("marca") or not d.get("capacitate") or not d.get("an_fabricatie") or not d.get("numar_inmatriculare"):
            return jsonify({"success": False, "error": "Câmpuri lipsă"}), 400

        # Verifică dacă există deja altă mașină cu același nr
        cursor.execute("""
            SELECT id_masina FROM Masina
            WHERE numar_inmatriculare=? AND id_masina<>?
        """, (d['numar_inmatriculare'], id))
        if cursor.fetchone():
            return jsonify({"success": False, "error": "Altă mașină cu acest număr există deja"}), 400
        
        # Update masina
        cursor.execute("""
            UPDATE Masina
            SET marca=?, capacitate=?, an_fabricatie=?, numar_inmatriculare=?
            WHERE id_masina=?
        """, (
            d['marca'],
            d['capacitate'],
            d['an_fabricatie'],
            d['numar_inmatriculare'],
            id
        ))

        conn.commit()
        return jsonify({"success": True})

    except Exception as e:
        print("EROARE UPDATE MASINA:", e)
        return jsonify({"success": False, "error": str(e)}), 500

# ADMIN - Șterge mașină cu redirecționare în Orar
@app.route('/admin/masini/redirect_delete', methods=['POST'])
def redirect_delete_masina():
    if not is_admin(request):
        return jsonify({"error": "Acces interzis"}), 403

    data = request.json
    nr_de_sters = data.get("nr_de_sters")     
    nr_redir = data.get("nr_redir")          

    try:
        # Obținem id-ul mașinii de șters
        cursor.execute("SELECT id_masina FROM Masina WHERE numar_inmatriculare=?", (nr_de_sters,))
        row = cursor.fetchone()
        if not row:
            return jsonify({"success": False, "error": "Mașina de șters inexistentă"}), 400
        id_de_sters = row[0]

        # Verificăm câte intrări are în Orar
        cursor.execute("SELECT COUNT(*) FROM Orar WHERE id_masina=?", (id_de_sters,))
        orar_count = cursor.fetchone()[0]

        if orar_count > 0:
            # Dacă există intrări, trebuie mașină țintă
            if not nr_redir:
                return jsonify({"success": False, "error": "Mașina are intrări în Orar! Trebuie specificată mașina țintă"}), 400

            # Obținem id-ul mașinii pentru redirecționare
            cursor.execute("SELECT id_masina FROM Masina WHERE numar_inmatriculare=?", (nr_redir,))
            row = cursor.fetchone()
            if not row:
                return jsonify({"success": False, "error": "Mașina țintă inexistentă"}), 400
            id_redir = row[0]

            # Redirecționăm intrările din Orar
            cursor.execute("UPDATE Orar SET id_masina=? WHERE id_masina=?", (id_redir, id_de_sters))

        # Ștergem mașina
        cursor.execute("DELETE FROM Masina WHERE id_masina=?", (id_de_sters,))

        conn.commit()
        return jsonify({"success": True, "message": "Mașina ștersă, Orar actualizat dacă a fost cazul"})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

#------------------------- OPERATOR -------------------------
# OPERATOR - Obține detalii utilizator după email
@app.route('/operator/me', methods=['GET'])
def operator_me():
    email = request.headers.get("Email")
    print("Header Email primit:", email)  # DEBUG

    if not email:
        return jsonify({"success": False, "error": "Email header missing"}), 400

    cursor.execute("SELECT nume_utilizator, rol FROM Utilizator WHERE email=?", (email,))
    row = cursor.fetchone()

    print("Row din DB:", row)  # DEBUG

    if not row:
        return jsonify({"success": False, "error": "Utilizator inexistent"}), 404

    if row[1] != "OPERATOR":
        return jsonify({"success": False, "error": "Acces interzis"}), 403

    return jsonify({
        "success": True,
        "nume_utilizator": row[0],
        "rol": row[1]
    })

# Endpoint pentru toate zonele unice de activitate
@app.route('/operator/curieri/zones', methods=['GET'])
def curieri_zones():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    cursor.execute("SELECT DISTINCT zona_activitate FROM Curier")
    rows = cursor.fetchall()
    zone = [r[0] for r in rows]  # listă de stringuri

    return jsonify({"success": True, "zone": zone})

# ----------------- INTEROGĂRI SIMPLE -----------------=
# 1️⃣ Lista curierilor cu depozitele lor, filtrabilă pe zona de activitate
@app.route('/operator/curieri', methods=['GET'])
def operator_curieri():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    zona = request.args.get('zona')  # parametru variabil
    query = """
        SELECT c.nume, c.prenume, c.telefon, c.data_angajarii, c.zona_activitate, d.nume AS nume_depozit, a.judet, a.oras, a.cod_postal, a.strada, a.numar
        FROM Curier c
        JOIN Depozit d ON c.id_depozit = d.id_depozit
        JOIN Adresa a ON c.id_adresa = a.id_adresa
    """
    params = []
    if zona:
        query += " WHERE c.zona_activitate = ?"
        params.append(zona)

    cursor.execute(query, params)
    rows = cursor.fetchall()

    curieri = [{
        "nume": r[0], 
        "prenume": r[1], 
        "telefon": r[2],
        "data_angajarii": r[3],
        "zona_activitate": r[4], 
        "depozit": r[5],
        "adresa": f"{r[6]}, {r[7]}, {r[8]}, {r[9]} {r[10]}"
    } for r in rows]
    return jsonify({"success": True, "curieri": curieri})

# 2️⃣ Lista comenzilor cu detalii, filtrabilă după status
@app.route('/operator/comenzi', methods=['GET'])
def operator_comenzi():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    status = request.args.get('status')

    query = """
        SELECT
            cm.id_comanda,
            c.nume,
            c.prenume,
            cm.status_comanda,
            cm.data_preluare,

            COUNT(DISTINCT co.id_colet) AS nr_colete,
            COALESCE(SUM(DISTINCT p.suma), 0) AS suma_totala,

            cr.nume AS nume_curier,
            cr.prenume AS prenume_curier

        FROM Comanda cm
        JOIN Client c ON cm.id_client = c.id_client
        LEFT JOIN Colet co ON co.id_comanda = cm.id_comanda
        LEFT JOIN Plata p ON p.id_comanda = cm.id_comanda
        LEFT JOIN Curier cr ON cm.id_curier = cr.id_curier
    """

    params = []

    if status:
        query += " WHERE cm.status_comanda = ?"
        params.append(status)

    query += """
        GROUP BY
            cm.id_comanda,
            c.nume,
            c.prenume,
            cm.status_comanda,
            cm.data_preluare,
            cr.nume,
            cr.prenume
    """

    cursor.execute(query, params)
    rows = cursor.fetchall()

    comenzi = []
    for r in rows:
        comenzi.append({
            "id_comanda": r[0],
            "nume_client": r[1],
            "prenume_client": r[2],
            "status": r[3],
            "data_preluare": r[4],
            "nr_colete": r[5],
            "suma_totala": float(r[6]),
            "curier": (
                f"{r[7]} {r[8]}" if r[7] and r[8] else "Neasignat"
            )
        })

    return jsonify({
        "success": True,
        "comenzi": comenzi
    })

# 3️⃣ Lista coletelor preluate de curieri, filtrabilă după dimensiune
@app.route('/operator/colete', methods=['GET'])
def operator_colete():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    dimensiune = request.args.get('dimensiune')
    query = """
        SELECT co.id_colet, co.dimensiune, co.greutate, co.valoare, c.nume, c.prenume, a.judet, a.oras, a.cod_postal, a.strada, a.numar
        FROM Colet co
        JOIN Comanda cm ON co.id_comanda = cm.id_comanda
        JOIN Curier c ON cm.id_curier = c.id_curier
        JOIN Adresa a ON co.id_adresa = a.id_adresa
    """
    params = []
    if dimensiune:
        query += " WHERE co.dimensiune = ?"
        params.append(dimensiune)

    cursor.execute(query, params)
    rows = cursor.fetchall()
    colete = [{
        "id_colet": r[0],
        "dimensiune": r[1],
        "greutate": r[2],
        "valoare": float(r[3]),
        "curier_nume": r[4],
        "curier_prenume": r[5],
        "adresa": f"{r[6]}, {r[7]}, {r[8]}, {r[9]} {r[10]}"
    } for r in rows]

    return jsonify({"success": True, "colete": colete})

# 4️⃣ Lista plăților efectuate, filtrabilă după status
@app.route('/operator/plati', methods=['GET'])
def operator_plati():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    status_plata = request.args.get('status')
    query = """
        SELECT p.id_plata, p.suma, p.metoda_plata, p.status_plata, p.data_achitarii, c.nume, c.prenume
        FROM Plata p
        JOIN Comanda cm ON p.id_comanda = cm.id_comanda
        JOIN Client c ON cm.id_client = c.id_client
    """
    params = []
    if status_plata:
        query += " WHERE p.status_plata = ?"
        params.append(status_plata)

    cursor.execute(query, params)
    rows = cursor.fetchall()
    plati = [{
        "id_plata": r[0],
        "suma": float(r[1]),
        "metoda": r[2],
        "status": r[3],
        "data_achitarii": r[4],
        "client_nume": r[5],
        "client_prenume": r[6]
    } for r in rows]

    return jsonify({"success": True, "plati": plati})

# 5️⃣ Curieri activi într-o anumită perioadă (bazat pe comenzi)
@app.route('/operator/curieri/activi', methods=['GET'])
def curieri_activi():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    data_start = request.args.get('data_start')
    data_end = request.args.get('data_end')

    if not data_start or not data_end:
        return jsonify({"success": False, "error": "Trebuie specificate datele start și end"}), 400

    query = """
        SELECT DISTINCT c.nume, c.prenume, c.zona_activitate, c.telefon, c.data_angajarii, a.judet, a.oras, a.cod_postal, a.strada, a.numar
        FROM Curier c
            JOIN Comanda cm ON c.id_curier = cm.id_curier
            JOIN Adresa a ON c.id_adresa = a.id_adresa
        WHERE cm.data_preluare BETWEEN ? AND ?
    """
    cursor.execute(query, (data_start, data_end))
    rows = cursor.fetchall()
    curieri = [{
        "nume": r[0], 
        "prenume": r[1], 
        "zona": r[2],
        "telefon": r[3],
        "data_angajarii": r[4],
        "adresa": f"{r[5]}, {r[6]}, {r[7]}, {r[8]} {r[9]}"
    } for r in rows]

    return jsonify({"success": True, "curieri": curieri})

# 6️⃣ Depozitele deschise
@app.route('/operator/depozite', methods=['GET'])
def depozite_deschise():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    status = request.args.get('status')

    query = """
        SELECT d.nume, d.capacitate, a.judet, a.oras, a.cod_postal, a.strada, a.numar, d.status
        FROM Depozit d
        JOIN Adresa a ON d.id_adresa = a.id_adresa
    """
    params = []

    if status and status != "TOATE":
        query += " WHERE d.status = ?"
        params.append(status)

    cursor.execute(query, params)
    rows = cursor.fetchall()

    depozite = [{
        "nume": r[0],
        "capacitate": r[1],
        "adresa": f"{r[2]}, {r[3]}, {r[4]}, {r[5]} {r[6]}",
        "status": r[7]
    } for r in rows]

    return jsonify({"success": True, "depozite": depozite})

# ----------------- INTEROGĂRI COMPLEXE -----------------
# 1️⃣ Curierii dintr-o zonă care au încasat peste media zonei
@app.route('/operator/curieri/top-zona', methods=['GET'])
def curieri_top_zona():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    zona = request.args.get('zona_activitate', '')

    select_columns = """
        SELECT 
            C.nume, 
            C.prenume, 
            C.telefon, 
            C.data_angajarii, 
            C.zona_activitate,
            (
                SELECT COALESCE(SUM(P.suma), 0)
                FROM Comanda Cmd
                JOIN Plata P ON Cmd.id_comanda = P.id_comanda
                WHERE Cmd.id_curier = C.id_curier 
                AND P.status_plata = 'PLATITA'
            ) AS total_personal_incasat
        FROM Curier C
    """
    if zona:
        where_clause = """
            WHERE 
                C.zona_activitate = ? 
                AND 
                (
                    SELECT COALESCE(SUM(P.suma), 0)
                    FROM Comanda Cmd
                    JOIN Plata P ON Cmd.id_comanda = P.id_comanda
                    WHERE Cmd.id_curier = C.id_curier
                ) > (
                    SELECT AVG(totaluri.total_per_curier)
                    FROM (
                        SELECT SUM(P2.suma) as total_per_curier
                        FROM Curier C2
                        JOIN Comanda Cmd2 ON C2.id_curier = Cmd2.id_curier
                        JOIN Plata P2 ON Cmd2.id_comanda = P2.id_comanda
                        WHERE C2.zona_activitate = ?
                        GROUP BY C2.id_curier
                    ) AS totaluri
                )
        """
        query = select_columns + where_clause
        params = (zona, zona)
    else:
        where_clause = """
            WHERE 
                (
                    SELECT COALESCE(SUM(P.suma), 0)
                    FROM Comanda Cmd
                    JOIN Plata P ON Cmd.id_comanda = P.id_comanda
                    WHERE Cmd.id_curier = C.id_curier
                ) > (
                    SELECT AVG(totaluri.total_per_curier)
                    FROM (
                        SELECT SUM(P2.suma) as total_per_curier
                        FROM Curier C2
                        JOIN Comanda Cmd2 ON C2.id_curier = Cmd2.id_curier
                        JOIN Plata P2 ON Cmd2.id_comanda = P2.id_comanda
                        -- Fara filtru de zona aici
                        GROUP BY C2.id_curier
                    ) AS totaluri
                )
        """
        query = select_columns + where_clause
        params = ()

    try:
        cursor.execute(query, params)
        rows = cursor.fetchall()

        curieri = []
        for r in rows:
            curieri.append({
                "nume": r[0],
                "prenume": r[1],
                "telefon": r[2],
                "data_angajarii": str(r[3]),
                "zona_activitate": r[4] if zona else "Toate zonele",               
                "total_incasat": float(r[5]) if r[5] else 0 
            })

        return jsonify({
            "success": True, 
            "zona": zona if zona else "Toate (Global)",
            "count": len(curieri),
            "curieri_top_performeri": curieri
        })

    except Exception as e:
        print("Eroare SQL:", str(e))
        return jsonify({"success": False, "error": str(e)}), 500

# 2️⃣ Depozitul cu valoarea maximă a coletelor în tranzit
@app.route('/operator/depozite/valoare-max', methods=['GET'])
def depozit_valoare_max():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    query = """
        SELECT d.nume, 
               COUNT(t.id_colet) AS numar_colete,
               SUM(co.valoare + 10) AS valoare_totala
        FROM Depozit d
        LEFT JOIN Tranzit t ON d.id_depozit = t.id_depozit
        LEFT JOIN Colet co ON t.id_colet = co.id_colet
        GROUP BY d.nume
        HAVING SUM(co.valoare + 10) = (
            SELECT MAX(total_valoare)
            FROM (
                SELECT SUM(co2.valoare + 10) AS total_valoare
                FROM Depozit d2
                LEFT JOIN Tranzit t2 ON d2.id_depozit = t2.id_depozit
                LEFT JOIN Colet co2 ON t2.id_colet = co2.id_colet
                GROUP BY d2.nume
            ) AS sub
        )
    """
    cursor.execute(query)
    rows = cursor.fetchall()

    depozite = [{
        "nume": r[0],
        "numar_colete": r[1],
        "valoare_totala": float(r[2]) if r[2] else 0
    } for r in rows]

    return jsonify({"success": True, "depozite": depozite})

# 3️⃣ Depozitele cu cele mai multe colete
@app.route('/operator/depozite/tranzit', methods=['GET'])
def depozite_multe_colete():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    cursor.execute("""
        SELECT d.nume, COUNT(t.id_colet) as numar_colete
        FROM Depozit d
        LEFT JOIN Tranzit t ON d.id_depozit = t.id_depozit
        GROUP BY d.nume
        HAVING COUNT(t.id_colet) = (
            SELECT MAX(cnt) FROM (
                SELECT COUNT(id_colet) as cnt
                FROM Tranzit
                GROUP BY id_depozit
            ) as sub
        )
    """)
    rows = cursor.fetchall()

    depozite = [{"nume": r[0], "numar_colete": r[1]} for r in rows]

    return jsonify({"success": True, "depozite": depozite})

# 4️⃣ Clienți cu restanțe la plată
@app.route('/operator/clienti/restante', methods=['GET'])
def clienti_restante():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    query = """
        SELECT DISTINCT c.nume, c.prenume, c.email, c.telefon
        FROM Client c
        JOIN Comanda cm ON c.id_client = cm.id_client
        WHERE NOT EXISTS (
            SELECT 1
            FROM Plata p
            WHERE p.id_comanda = cm.id_comanda
              AND p.status_plata = 'PLATITA'
        )
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    clienti = [{
        "nume": r[0],
        "prenume": r[1],
        "email": r[2],
        "telefon": r[3]
    } for r in rows]

    return jsonify({"success": True, "clienti": clienti})

# Statistici rapide
@app.route('/operator/statistici', methods=['GET'])
def statistici_rapide():
    if not is_operator(request):
        return jsonify({"error": "Acces interzis"}), 403

    # Total comenzi
    cursor.execute("SELECT COUNT(*) FROM Comanda")
    total_comenzi = cursor.fetchone()[0]

    # Comenzi livrate
    cursor.execute("SELECT COUNT(*) FROM Comanda WHERE status_comanda = 'LIVRATĂ'")
    comenzi_livrate = cursor.fetchone()[0]

    # Comenzi în curs (procesata, preluata, in tranzit, in depozit)
    cursor.execute("""
        SELECT COUNT(*) 
        FROM Comanda 
        WHERE status_comanda IN ('PROCESATĂ', 'PRELUATĂ', 'ÎN TRANZIT', 'ÎN DEPOZIT')
    """)
    comenzi_curs = cursor.fetchone()[0]

    # Curieri activi (care au cel puțin o comandă asignată)
    cursor.execute("""
        SELECT COUNT(DISTINCT id_curier)
        FROM Comanda
    """)
    curieri_activi = cursor.fetchone()[0]

    # Total masini
    cursor.execute("""
        SELECT COUNT(DISTINCT id_masina)
        FROM Masina
    """)
    total_masini = cursor.fetchone()[0]

    return jsonify({
        "success": True,
        "total_comenzi": total_comenzi,
        "comenzi_livrate": comenzi_livrate,
        "comenzi_curs": comenzi_curs,
        "curieri_activi": curieri_activi,
        "total_masini": total_masini
    })

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
