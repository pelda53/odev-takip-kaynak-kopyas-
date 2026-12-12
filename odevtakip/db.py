"""Veri erişim katmanı.

Varsayılan arka uç SQLite'tır. DB_BACKEND=mssql verilirse SQL Server kullanılır.
Her iki arka uçta da aynı '?' parametre biçimi ve aynı tablo/sütun adları kullanılır.
"""
import logging
import os
import sqlite3
import time
from contextlib import contextmanager

log = logging.getLogger("odevtakip.db")

SQLITE_DDL = [
    """CREATE TABLE IF NOT EXISTS Kullanicilar (
        Id INTEGER PRIMARY KEY AUTOINCREMENT,
        AdSoyad TEXT NOT NULL,
        KullaniciAdi TEXT NOT NULL UNIQUE,
        SifreHash TEXT NOT NULL,
        Rol TEXT NOT NULL CHECK (Rol IN ('ogretmen','ogrenci')),
        OlusturmaTarihi TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""",
    """CREATE TABLE IF NOT EXISTS Odevler (
        Id INTEGER PRIMARY KEY AUTOINCREMENT,
        Baslik TEXT NOT NULL,
        Konu TEXT NOT NULL,
        Aciklama TEXT,
        TeslimTarihi TEXT NOT NULL,
        OlusturanId INTEGER REFERENCES Kullanicilar(Id))""",
    """CREATE TABLE IF NOT EXISTS Ilerlemeler (
        OdevId INTEGER NOT NULL REFERENCES Odevler(Id) ON DELETE CASCADE,
        OgrenciId INTEGER NOT NULL REFERENCES Kullanicilar(Id),
        Ilerleme INTEGER NOT NULL DEFAULT 0 CHECK (Ilerleme BETWEEN 0 AND 10),
        Teslim INTEGER NOT NULL DEFAULT 0,
        GuncellemeTarihi TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (OdevId, OgrenciId))""",
]

MSSQL_DDL = [
    """IF OBJECT_ID('dbo.Kullanicilar','U') IS NULL
       CREATE TABLE dbo.Kullanicilar (
           Id INT IDENTITY(1,1) PRIMARY KEY,
           AdSoyad NVARCHAR(100) NOT NULL,
           KullaniciAdi NVARCHAR(50) NOT NULL UNIQUE,
           SifreHash NVARCHAR(255) NOT NULL,
           Rol NVARCHAR(10) NOT NULL CHECK (Rol IN ('ogretmen','ogrenci')),
           OlusturmaTarihi DATETIME2 NOT NULL DEFAULT SYSDATETIME())""",
    """IF OBJECT_ID('dbo.Odevler','U') IS NULL
       CREATE TABLE dbo.Odevler (
           Id INT IDENTITY(1,1) PRIMARY KEY,
           Baslik NVARCHAR(200) NOT NULL,
           Konu NVARCHAR(100) NOT NULL,
           Aciklama NVARCHAR(500) NULL,
           TeslimTarihi DATE NOT NULL,
           OlusturanId INT NULL REFERENCES dbo.Kullanicilar(Id))""",
    """IF OBJECT_ID('dbo.Ilerlemeler','U') IS NULL
       CREATE TABLE dbo.Ilerlemeler (
           OdevId INT NOT NULL REFERENCES dbo.Odevler(Id) ON DELETE CASCADE,
           OgrenciId INT NOT NULL REFERENCES dbo.Kullanicilar(Id),
           Ilerleme TINYINT NOT NULL DEFAULT 0 CHECK (Ilerleme BETWEEN 0 AND 10),
           Teslim BIT NOT NULL DEFAULT 0,
           GuncellemeTarihi DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
           PRIMARY KEY (OdevId, OgrenciId))""",
]


def iso(value):
    """Tarihi her iki arka uçta da 'YYYY-AA-GG' metnine çevirir."""
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()[:10]
    return str(value)[:10]


class Session:
    """Tek bir bağlantı üzerinde basit sorgu yardımcıları."""

    def __init__(self, con, backend):
        self.con = con
        self.backend = backend

    def _run(self, sql, params):
        cur = self.con.cursor()
        cur.execute(sql, tuple(params))
        return cur

    def query(self, sql, params=()):
        cur = self._run(sql, params)
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, tuple(row))) for row in cur.fetchall()]

    def one(self, sql, params=()):
        rows = self.query(sql, params)
        return rows[0] if rows else None

    def execute(self, sql, params=()):
        return self._run(sql, params).rowcount

    def insert(self, sql, params=()):
        """INSERT çalıştırır, yeni satırın Id değerini döndürür."""
        cur = self._run(sql, params)
        if self.backend == "sqlite":
            return cur.lastrowid
        cur.execute("SELECT CAST(SCOPE_IDENTITY() AS INT)")
        return cur.fetchone()[0]


class Database:
    def __init__(self, cfg):
        self.backend = cfg["DB_BACKEND"]
        if self.backend not in ("sqlite", "mssql"):
            raise ValueError("DB_BACKEND 'sqlite' veya 'mssql' olmalı: %r" % self.backend)
        self.cfg = cfg
        if self.backend == "sqlite":
            folder = os.path.dirname(cfg["SQLITE_PATH"])
            if folder:
                os.makedirs(folder, exist_ok=True)

    # ---- bağlantı ----
    def _mssql_dsn(self, database):
        c = self.cfg
        return (
            "DRIVER={%s};SERVER=%s;DATABASE=%s;UID=%s;PWD={%s};TrustServerCertificate=yes;"
            % (c["DB_DRIVER"], c["DB_SERVER"], database, c["DB_USER"], c["DB_PASSWORD"])
        )

    def _connect(self):
        if self.backend == "sqlite":
            con = sqlite3.connect(self.cfg["SQLITE_PATH"], timeout=10)
            con.execute("PRAGMA foreign_keys=ON")
            try:
                con.execute("PRAGMA journal_mode=WAL")
            except sqlite3.DatabaseError:
                pass
            return con
        import pyodbc  # yalnızca SQL Server kullanılırken gerekir

        return pyodbc.connect(self._mssql_dsn(self.cfg["DB_NAME"]), timeout=10)

    @contextmanager
    def session(self):
        con = self._connect()
        try:
            yield Session(con, self.backend)
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    @property
    def integrity_errors(self):
        if self.backend == "sqlite":
            return (sqlite3.IntegrityError,)
        import pyodbc

        return (pyodbc.IntegrityError,)

    # ---- kurulum ----
    def init_schema(self):
        if self.backend == "mssql":
            self._ensure_mssql_database()
        ddl = SQLITE_DDL if self.backend == "sqlite" else MSSQL_DDL
        with self.session() as s:
            for statement in ddl:
                s.execute(statement)
        log.info("Veritabanı hazır (arka uç: %s)", self.backend)

    def _ensure_mssql_database(self):
        import pyodbc

        deadline = time.time() + self.cfg["MSSQL_WAIT_SECONDS"]
        while True:
            try:
                con = pyodbc.connect(self._mssql_dsn("master"), autocommit=True, timeout=5)
                break
            except pyodbc.Error as err:
                if time.time() > deadline:
                    raise RuntimeError("SQL Server'a bağlanılamadı: %s" % err)
                log.warning("SQL Server bekleniyor... (%s)", err)
                time.sleep(2)
        name = self.cfg["DB_NAME"]
        con.execute("IF DB_ID(N'%s') IS NULL CREATE DATABASE [%s]" % (name, name))
        con.close()

    def ping(self):
        with self.session() as s:
            s.one("SELECT 1 AS ok")
