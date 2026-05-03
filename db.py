import pyodbc


def get_connection():
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER=localhost;"
        "DATABASE=RestoranRezervasyonDB;"
        "UID=sa;"
        "PWD=Fm63qrk3044;"
        "TrustServerCertificate=yes;"
    )
    return conn