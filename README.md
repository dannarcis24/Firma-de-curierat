# 🚚 FastCourier Management System

O platformă integrată pentru gestionarea operațiunilor de curierat, oferind interfețe specializate pentru administratori și operatori, securitate avansată și logică de business pentru gestionarea resurselor logistice.

## 📑 Cuprins
1. [Funcționalități](#-funcționalități)
2. [Arhitectură și Tehnologii](#-arhitectură-și-tehnologii)
3. [Instalare și Configurare](#-instalare-și-configurare)
4. [Interfața API](#-interfața-api)
5. [Logica de Business](#-logica-de-business)

---

## 🚀 Funcționalități

### 🛡️ Modul Administrator
* **Management Resurse (CRUD):** Control complet pentru curieri, depozite și mașini.
* **Ștergere cu Redirecționare:** Permite eliminarea unei resurse (curier, mașină, depozit) prin transferarea automată a sarcinilor către o altă resursă activă pentru a menține fluxul operațional.
* **Căutare Avansată:** Localizarea rapidă a entităților în baza de date după nume sau număr de înmatriculare.

### 📊 Modul Operator
* **Monitorizare Comenzi:** Vizualizarea și filtrarea comenzilor după status (ex: În tranzit, Livrată, Refuzată).
* **Analiză Financiară:** Urmărirea plăților și identificarea clienților cu restanțe.
* **Statistici Complexe:**
    * Identificarea curierilor cu performanță peste media zonei.
    * Calculul valorii maxime a coletelor aflate în tranzit într-un depozit.
    * Statistici rapide (total livrări, mașini active, curieri).

---

## 🛠️ Arhitectură și Tehnologii

### Stack Tehnic
* **Backend:** Python cu framework-ul Flask.
* **Frontend:** HTML5, CSS3 (design modern cu efecte de blur/glassmorphism) și JavaScript (Vanilla ES6).
* **Baza de Date:** Microsoft SQL Server (conectare via `pyodbc`).
* **Securitate:** * Parole hash-uite folosind algoritmul SHA-256.
    * Validare riguroasă a datelor pe ambele părți (Regex pentru email, CNP, telefon și complexitate parolă).

---

## 📦 Instalare și Configurare

### 1. Prerechizite
* Python 3.x instalat.
* MS SQL Server Express activ.
* ODBC Driver 17 for SQL Server.

### 2. Configurare Bază de Date
În fișierul `app.py`, actualizați șirul de conexiune cu datele serverului dumneavoastră local:
```python
conn = pyodbc.connect(
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=NUME_SERVER\SQLEXPRESS;"
    "Database=Firma de curierat;"
    "Trusted_Connection=yes;"
)
```
### 3. Pornirea Aplicației

Pentru a lansa serverul local, rulați următoarele comenzi în terminal:

```bash
# Instalarea bibliotecilor necesare
pip install flask flask-cors pyodbc

# Pornirea serverului backend
python app.py
```
## 🛣️ Interfața API (Exemple)

Sistemul utilizează următoarele rute principale pentru gestionarea datelor:

| Endpoint | Metodă | Rol | Descriere |
| :--- | :--- | :--- | :--- |
| `/login` | **POST** | Public | Autentificarea utilizatorilor în sistem. |
| `/admin/curieri` | **GET/POST** | Admin | Vizualizarea listei de curieri sau adăugarea unuia nou. |
| `/operator/statistici` | **GET** | Operator | Obținerea datelor agregate despre sistem. |
| `/operator/curieri/top-zona` | **GET** | Operator | Analiza performanței curierilor dintr-o zonă. |

---

## 🧠 Logica de Business

Sistemul FastCourier implementează reguli stricte pentru a asigura integritatea datelor:

* **Redirecționare la Ștergere:** La ștergerea unui depozit, sistemul obligă utilizatorul să specifice un depozit țintă pentru curierii afectați, asigurându-se că nicio resursă nu rămâne neasignată.
* **Validare Status:** Comenzile și plățile urmează un flux logic (ex: o plată nu poate fi marcată ca "Livrată" fără a trece prin statusurile intermediare).
