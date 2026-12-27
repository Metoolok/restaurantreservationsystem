


https://github.com/user-attachments/assets/78604448-4682-4a94-b525-735516efbf35





# 🍽️ Restaurant Reservation Management System

A desktop-based **Restaurant Reservation Management System** developed with **Python Tkinter** and **Microsoft SQL Server (MSSQL)**.

This application allows restaurant staff to manage **tables, customers, employees, reservations, reports, user roles, operation logs, password changes, and theme settings** from a graphical desktop interface.

---

## 🚀 Project Summary

The goal of this project is to build a database-supported restaurant reservation system.

When a reservation is created, the system automatically finds the most suitable available table according to the number of guests.

The project uses **MSSQL Server** as the main database and uses **stored procedures** and **SQL views** for important database operations.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Tkinter | Desktop GUI |
| MSSQL Server | Database |
| pyodbc | Python-MSSQL connection |
| Stored Procedures | Database operations |
| SQL Views | Reports and listing |
| JSON | Theme configuration |
| PyInstaller | Packaging |

---

## ✨ Features

- 🔐 User login system
- 👤 Role-based menu access
- 🔑 Password change screen
- 🪑 Table management
- 📅 Smart reservation creation
- 📋 Active reservation management
- ❌ Reservation cancellation
- ✅ Customer departure process
- 📦 Departed customer archive
- 👥 Customer management
- 👨‍🍳 Employee management
- 📊 Reports screen
- 🕘 Operation log system
- ☎️ Phone number validation
- 🎨 Theme settings
- 📈 Live dashboard statistics

---

## 👤 Default Users

| Username | Password | Role |
|---|---|---|
| `admin` | `1234` | Admin |
| `yonetici` | `1234` | Manager |
| `resepsiyon` | `1234` | Reception |
| `garson` | `1234` | Waiter |

---

## 🔐 Role-Based Access

| Role | Access |
|---|---|
| Admin | Full access |
| Manager | Reports, logs, customers, employees |
| Reception | Reservations and customers |
| Waiter | Active reservations and table status |

---

## 🪑 Table Structure

The restaurant has **20 tables**:

| Table Capacity | Count |
|---|---|
| 1 person | 5 |
| 2 people | 5 |
| 4 people | 8 |
| 10 people | 2 |

Table statuses:

| Status | Meaning |
|---|---|
| `Bos` | Available |
| `Dolu` | Occupied |

---

## 📅 Reservation Workflow

1. User logs into the system.
2. User enters customer and reservation information.
3. System finds the most suitable available table.
4. Reservation is created.
5. Table status becomes `Dolu`.
6. Reservation appears in active reservations.
7. When the customer leaves, reservation becomes `Tamamlandi`.
8. Table status becomes `Bos`.
9. Customer departure is saved in a separate archive table.

---

## ☎️ Phone Validation

Phone numbers must:

- Start with `05`
- Contain exactly 11 digits
- Contain only numbers

Example:

```text
05551234567
```

---

## 🗄️ Database Tables

| Table | Description |
|---|---|
| `Masalar` | Stores table information |
| `Musteriler` | Stores customer information |
| `Calisanlar` | Stores employee information |
| `Rezervasyonlar` | Stores reservations |
| `AyrilanMusteriler` | Stores departed customer archive |
| `Kullanicilar` | Stores login users |
| `IslemLoglari` | Stores operation logs |

---

## ⚙️ Stored Procedures

| Procedure | Purpose |
|---|---|
| `sp_UygunMasaBul` | Finds suitable available table |
| `sp_RezervasyonEkle` | Creates reservation |
| `sp_RezervasyonGuncelle` | Updates reservation |
| `sp_RezervasyonIptalEt` | Cancels reservation |
| `sp_MusteriAyrildi` | Marks customer as departed |
| `sp_CalisanEkle` | Adds employee |
| `sp_CalisanGuncelle` | Updates employee |
| `sp_CalisanPasifYap` | Makes employee passive |
| `sp_MusteriGuncelle` | Updates customer |
| `sp_LogEkle` | Adds operation log |
| `sp_SifreDegistir` | Changes password |

---

## 👁️ SQL Views

| View | Purpose |
|---|---|
| `vw_AktifRezervasyonlar` | Lists active reservations |
| `vw_AyrilanMusteriler` | Lists departed customers |
| `vw_GenelRapor` | General report summary |
| `vw_CalisanRezervasyonRaporu` | Employee reservation report |
| `vw_MasaKullanimRaporu` | Table usage report |
| `vw_IslemLoglari` | Operation history |

---

## 🧱 Project Structure

```text
restaurantreservationsystem/
│
├── main.py
├── db.py
├── style.py
├── session.py
├── utils.py
│
├── login.py
├── sifre_degistir.py
├── tema_ayarlari.py
│
├── masa.py
├── musteri.py
├── calisan.py
├── rezervasyon.py
├── aktif_rezervasyonlar.py
├── ayrilan_musteriler.py
├── raporlar.py
├── islem_gecmisi.py
│
├── database/
│   └── schema.sql
├── tests/
├── config.example.json
├── requirements.txt
└── README.md
```

---

## ⚡ Installation

```bash
git clone https://github.com/Metoolok/restaurantreservationsystem.git
cd restaurantreservationsystem
pip install -r requirements.txt
```

For packaging:

```bash
pip install pyinstaller
```

The system also requires:

- Microsoft SQL Server
- ODBC Driver 18 for SQL Server
- Azure Data Studio or SQL Server Management Studio

---

## ⚙️ Database Setup

`database/schema.sql` creates the database with its tables, views, stored procedures, 20 tables and the default users. Run it once:

```bash
sqlcmd -S localhost -U sa -C -f 65001 -i database/schema.sql
```

Then copy `config.example.json` to `config.json` and fill in your own login:

```json
{
    "server": "localhost,1433",
    "database": "RestoranRezervasyonDB",
    "username": "restoran_app",
    "password": "your_password"
}
```

`config.json` is in `.gitignore`, so the password stays on your computer. The environment variables `DB_SERVER`, `DB_NAME`, `DB_USER` and `DB_PASSWORD` override the file.

For remote database usage:

```json
{
    "server": "192.168.1.25,1433",
    "database": "RestoranRezervasyonDB",
    "username": "restoran_app",
    "password": "your_password"
}
```

---

## ▶️ Run the Application

```bash
python main.py
```

Default login:

```text
Username: admin
Password: 1234
```

---

## 📦 Packaging

Create executable file:

```bash
pyinstaller --onefile --windowed --name RestoranRezervasyon main.py
```

Output folder:

```text
dist/
```

---

## 🌐 Remote MSSQL Usage

The application can run on another computer and connect to a central MSSQL database.

Example:

```text
Computer A:
MSSQL Server + RestoranRezervasyonDB

Computer B:
Restaurant Reservation Application
```

Requirements:

- Both computers must be on the same network or server must be reachable remotely.
- SQL Server port `1433` must be open.
- ODBC Driver 18 must be installed on the client computer.
- `config.json` must contain the correct server IP address.

---

## 🔒 Security Note

User passwords in the `Kullanicilar` table are stored as plain text for educational simplicity.

In a real-world application:

- Passwords should be hashed.
- The default `1234` passwords must be changed.
- The `sa` account should not be used for application access.

---

## ⭐ Project Status

✅ MSSQL database completed  
✅ Python-MSSQL connection completed  
✅ Login system completed  
✅ Role system completed  
✅ Reservation system completed  
✅ Customer and employee management completed  
✅ Reports completed  
✅ Operation logs completed  
✅ Theme settings completed  
✅ Password change completed  
✅ Ready for presentation  

---

## 👨‍💻 Author
Metin Mert Turan Ai engineering student

Developed as a database-supported desktop application project.
