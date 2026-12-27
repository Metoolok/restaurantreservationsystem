/*
  RestoranRezervasyonDB: tablolar, view'lar, stored procedure'ler ve başlangıç verisi.
  SSMS, Azure Data Studio veya sqlcmd ile bir kez çalıştırılır:
      sqlcmd -S localhost -U sa -C -f 65001 -i database/schema.sql
  Var olan bir veritabanının üzerine çalıştırılmaz.
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO
CREATE DATABASE RestoranRezervasyonDB;
GO
USE RestoranRezervasyonDB;
GO

CREATE TABLE Masalar (
    MasaID   INT IDENTITY(1,1) PRIMARY KEY,
    MasaNo   INT NOT NULL UNIQUE,
    Kapasite INT NOT NULL CHECK (Kapasite > 0),
    Durum    NVARCHAR(10) NOT NULL DEFAULT N'Bos' CHECK (Durum IN (N'Bos', N'Dolu'))
);

CREATE TABLE Musteriler (
    MusteriID   INT IDENTITY(1,1) PRIMARY KEY,
    Ad          NVARCHAR(50) NOT NULL,
    Soyad       NVARCHAR(50) NOT NULL,
    Telefon     NVARCHAR(11) NOT NULL UNIQUE,
    KayitTarihi DATETIME2(0) NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE Calisanlar (
    CalisanID INT IDENTITY(1,1) PRIMARY KEY,
    Ad        NVARCHAR(50) NOT NULL,
    Soyad     NVARCHAR(50) NOT NULL,
    Telefon   NVARCHAR(11) NULL,
    Gorev     NVARCHAR(30) NOT NULL,
    Maas      DECIMAL(10,2) NOT NULL CHECK (Maas >= 0),
    Durum     NVARCHAR(10) NOT NULL DEFAULT N'Aktif' CHECK (Durum IN (N'Aktif', N'Pasif'))
);

CREATE TABLE Rezervasyonlar (
    RezervasyonID INT IDENTITY(1,1) PRIMARY KEY,
    MusteriID     INT NOT NULL REFERENCES Musteriler(MusteriID),
    MasaID        INT NOT NULL REFERENCES Masalar(MasaID),
    CalisanID     INT NULL REFERENCES Calisanlar(CalisanID),
    GelisSaati    DATETIME2(0) NOT NULL,
    KisiSayisi    INT NOT NULL CHECK (KisiSayisi > 0),
    Durum         NVARCHAR(15) NOT NULL DEFAULT N'Aktif'
                  CHECK (Durum IN (N'Aktif', N'Tamamlandi', N'Iptal'))
);

CREATE TABLE AyrilanMusteriler (
    AyrilanID     INT IDENTITY(1,1) PRIMARY KEY,
    RezervasyonID INT NOT NULL REFERENCES Rezervasyonlar(RezervasyonID),
    AyrilisSaati  DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    UNIQUE (RezervasyonID)
);

CREATE TABLE Kullanicilar (
    KullaniciID  INT IDENTITY(1,1) PRIMARY KEY,
    KullaniciAdi NVARCHAR(50) NOT NULL UNIQUE,
    Sifre        NVARCHAR(100) NOT NULL,
    Rol          NVARCHAR(20) NOT NULL,
    Durum        NVARCHAR(10) NOT NULL DEFAULT N'Aktif' CHECK (Durum IN (N'Aktif', N'Pasif'))
);

CREATE TABLE IslemLoglari (
    LogID        INT IDENTITY(1,1) PRIMARY KEY,
    KullaniciAdi NVARCHAR(50) NOT NULL,
    Rol          NVARCHAR(20) NOT NULL,
    IslemTipi    NVARCHAR(50) NOT NULL,
    Aciklama     NVARCHAR(500) NULL,
    IslemTarihi  DATETIME2(0) NOT NULL DEFAULT SYSDATETIME()
);
GO

/* ---------- View'lar ---------- */
CREATE VIEW vw_AktifRezervasyonlar AS
SELECT r.RezervasyonID,
       m.Ad + N' ' + m.Soyad AS MusteriAdSoyad,
       m.Telefon,
       ms.MasaNo,
       ms.Kapasite,
       COALESCE(c.Ad + N' ' + c.Soyad, N'-') AS CalisanAdSoyad,
       COALESCE(c.Gorev, N'-') AS Gorev,
       r.GelisSaati,
       r.KisiSayisi,
       r.Durum
FROM Rezervasyonlar r
JOIN Musteriler m ON m.MusteriID = r.MusteriID
JOIN Masalar ms ON ms.MasaID = r.MasaID
LEFT JOIN Calisanlar c ON c.CalisanID = r.CalisanID
WHERE r.Durum = N'Aktif';
GO

CREATE VIEW vw_AyrilanMusteriler AS
SELECT a.AyrilanID,
       m.MusteriID,
       m.Ad + N' ' + m.Soyad AS MusteriAdSoyad,
       m.Telefon,
       ms.MasaNo,
       ms.Kapasite,
       r.KisiSayisi,
       r.GelisSaati,
       a.AyrilisSaati
FROM AyrilanMusteriler a
JOIN Rezervasyonlar r ON r.RezervasyonID = a.RezervasyonID
JOIN Musteriler m ON m.MusteriID = r.MusteriID
JOIN Masalar ms ON ms.MasaID = r.MasaID;
GO

CREATE VIEW vw_GenelRapor AS
SELECT (SELECT COUNT(*) FROM Masalar) AS ToplamMasa,
       (SELECT COUNT(*) FROM Masalar WHERE Durum = N'Bos') AS BosMasa,
       (SELECT COUNT(*) FROM Masalar WHERE Durum = N'Dolu') AS DoluMasa,
       (SELECT COUNT(*) FROM Rezervasyonlar WHERE Durum = N'Aktif') AS AktifRezervasyon,
       (SELECT COUNT(*) FROM Rezervasyonlar WHERE Durum = N'Tamamlandi') AS TamamlananRezervasyon,
       (SELECT COUNT(*) FROM Rezervasyonlar WHERE Durum = N'Iptal') AS IptalRezervasyon,
       (SELECT COUNT(*) FROM Musteriler) AS ToplamMusteri,
       (SELECT COUNT(*) FROM Calisanlar WHERE Durum = N'Aktif') AS AktifCalisan;
GO

CREATE VIEW vw_CalisanRezervasyonRaporu AS
SELECT c.CalisanID,
       c.Ad + N' ' + c.Soyad AS CalisanAdSoyad,
       c.Gorev,
       COUNT(r.RezervasyonID) AS IlgilendigiRezervasyonSayisi
FROM Calisanlar c
LEFT JOIN Rezervasyonlar r ON r.CalisanID = c.CalisanID
GROUP BY c.CalisanID, c.Ad, c.Soyad, c.Gorev;
GO

CREATE VIEW vw_MasaKullanimRaporu AS
SELECT ms.MasaNo,
       ms.Kapasite,
       COUNT(r.RezervasyonID) AS KullanimSayisi
FROM Masalar ms
LEFT JOIN Rezervasyonlar r ON r.MasaID = ms.MasaID AND r.Durum <> N'Iptal'
GROUP BY ms.MasaNo, ms.Kapasite;
GO

CREATE VIEW vw_IslemLoglari AS
SELECT LogID, KullaniciAdi, Rol, IslemTipi, Aciklama, IslemTarihi
FROM IslemLoglari;
GO

/* ---------- Stored procedure'ler ---------- */
CREATE PROCEDURE sp_UygunMasaBul
    @KisiSayisi INT
AS
BEGIN
    SET NOCOUNT ON;
    /* Büyük masalar boşa gitmesin diye sığan en küçük boş masa seçilir. */
    SELECT TOP 1 MasaID, MasaNo, Kapasite, Durum
    FROM Masalar
    WHERE Durum = N'Bos' AND Kapasite >= @KisiSayisi
    ORDER BY Kapasite, MasaNo;
END;
GO

CREATE PROCEDURE sp_RezervasyonEkle
    @Ad NVARCHAR(50),
    @Soyad NVARCHAR(50),
    @Telefon NVARCHAR(11),
    @GelisSaati DATETIME2(0),
    @KisiSayisi INT,
    @CalisanID INT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRANSACTION;

    DECLARE @MasaID INT, @MusteriID INT;

    /* Kilit, iki kişinin aynı anda aynı masayı almasını önler. */
    SELECT TOP 1 @MasaID = MasaID
    FROM Masalar WITH (UPDLOCK, HOLDLOCK)
    WHERE Durum = N'Bos' AND Kapasite >= @KisiSayisi
    ORDER BY Kapasite, MasaNo;

    IF @MasaID IS NULL
        THROW 50001, N'Bu kişi sayısına uygun boş masa yok.', 1;

    SELECT @MusteriID = MusteriID FROM Musteriler WHERE Telefon = @Telefon;
    IF @MusteriID IS NULL
    BEGIN
        INSERT INTO Musteriler (Ad, Soyad, Telefon) VALUES (@Ad, @Soyad, @Telefon);
        SET @MusteriID = SCOPE_IDENTITY();
    END;

    INSERT INTO Rezervasyonlar (MusteriID, MasaID, CalisanID, GelisSaati, KisiSayisi)
    VALUES (@MusteriID, @MasaID, @CalisanID, @GelisSaati, @KisiSayisi);

    UPDATE Masalar SET Durum = N'Dolu' WHERE MasaID = @MasaID;
    COMMIT TRANSACTION;
END;
GO

CREATE PROCEDURE sp_RezervasyonGuncelle
    @RezervasyonID INT,
    @GelisSaati DATETIME2(0),
    @KisiSayisi INT,
    @CalisanID INT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRANSACTION;

    DECLARE @EskiMasaID INT, @YeniMasaID INT, @Kapasite INT;

    SELECT @EskiMasaID = r.MasaID, @Kapasite = m.Kapasite
    FROM Rezervasyonlar r
    JOIN Masalar m ON m.MasaID = r.MasaID
    WHERE r.RezervasyonID = @RezervasyonID AND r.Durum = N'Aktif';

    IF @EskiMasaID IS NULL
        THROW 50002, N'Aktif rezervasyon bulunamadı.', 1;

    SET @YeniMasaID = @EskiMasaID;

    /* Grup masaya sığmıyorsa rezervasyon daha büyük bir boş masaya taşınır. */
    IF @KisiSayisi > @Kapasite
    BEGIN
        SET @YeniMasaID = NULL;
        SELECT TOP 1 @YeniMasaID = MasaID
        FROM Masalar WITH (UPDLOCK, HOLDLOCK)
        WHERE Durum = N'Bos' AND Kapasite >= @KisiSayisi
        ORDER BY Kapasite, MasaNo;

        IF @YeniMasaID IS NULL
            THROW 50001, N'Bu kişi sayısına uygun boş masa yok.', 1;

        UPDATE Masalar SET Durum = N'Bos' WHERE MasaID = @EskiMasaID;
        UPDATE Masalar SET Durum = N'Dolu' WHERE MasaID = @YeniMasaID;
    END;

    UPDATE Rezervasyonlar
    SET GelisSaati = @GelisSaati,
        KisiSayisi = @KisiSayisi,
        CalisanID = @CalisanID,
        MasaID = @YeniMasaID
    WHERE RezervasyonID = @RezervasyonID;
    COMMIT TRANSACTION;
END;
GO

CREATE PROCEDURE sp_RezervasyonIptalEt
    @RezervasyonID INT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRANSACTION;

    DECLARE @MasaID INT;
    SELECT @MasaID = MasaID FROM Rezervasyonlar
    WHERE RezervasyonID = @RezervasyonID AND Durum = N'Aktif';

    IF @MasaID IS NULL
        THROW 50002, N'Aktif rezervasyon bulunamadı.', 1;

    UPDATE Rezervasyonlar SET Durum = N'Iptal' WHERE RezervasyonID = @RezervasyonID;
    UPDATE Masalar SET Durum = N'Bos' WHERE MasaID = @MasaID;
    COMMIT TRANSACTION;
END;
GO

CREATE PROCEDURE sp_MusteriAyrildi
    @RezervasyonID INT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRANSACTION;

    DECLARE @MasaID INT;
    SELECT @MasaID = MasaID FROM Rezervasyonlar
    WHERE RezervasyonID = @RezervasyonID AND Durum = N'Aktif';

    IF @MasaID IS NULL
        THROW 50002, N'Aktif rezervasyon bulunamadı.', 1;

    UPDATE Rezervasyonlar SET Durum = N'Tamamlandi' WHERE RezervasyonID = @RezervasyonID;
    UPDATE Masalar SET Durum = N'Bos' WHERE MasaID = @MasaID;
    INSERT INTO AyrilanMusteriler (RezervasyonID) VALUES (@RezervasyonID);
    COMMIT TRANSACTION;
END;
GO

CREATE PROCEDURE sp_CalisanEkle
    @Ad NVARCHAR(50),
    @Soyad NVARCHAR(50),
    @Telefon NVARCHAR(11),
    @Gorev NVARCHAR(30),
    @Maas DECIMAL(10,2)
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO Calisanlar (Ad, Soyad, Telefon, Gorev, Maas)
    VALUES (@Ad, @Soyad, @Telefon, @Gorev, @Maas);
END;
GO

CREATE PROCEDURE sp_CalisanGuncelle
    @CalisanID INT,
    @Ad NVARCHAR(50),
    @Soyad NVARCHAR(50),
    @Telefon NVARCHAR(11),
    @Gorev NVARCHAR(30),
    @Maas DECIMAL(10,2),
    @Durum NVARCHAR(10)
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE Calisanlar
    SET Ad = @Ad, Soyad = @Soyad, Telefon = @Telefon, Gorev = @Gorev, Maas = @Maas, Durum = @Durum
    WHERE CalisanID = @CalisanID;
END;
GO

CREATE PROCEDURE sp_CalisanPasifYap
    @CalisanID INT
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE Calisanlar SET Durum = N'Pasif' WHERE CalisanID = @CalisanID;
END;
GO

CREATE PROCEDURE sp_MusteriGuncelle
    @MusteriID INT,
    @Ad NVARCHAR(50),
    @Soyad NVARCHAR(50),
    @Telefon NVARCHAR(11)
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE Musteriler
    SET Ad = @Ad, Soyad = @Soyad, Telefon = @Telefon
    WHERE MusteriID = @MusteriID;
END;
GO

CREATE PROCEDURE sp_LogEkle
    @KullaniciAdi NVARCHAR(50),
    @Rol NVARCHAR(20),
    @IslemTipi NVARCHAR(50),
    @Aciklama NVARCHAR(500)
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO IslemLoglari (KullaniciAdi, Rol, IslemTipi, Aciklama)
    VALUES (@KullaniciAdi, @Rol, @IslemTipi, @Aciklama);
END;
GO

CREATE PROCEDURE sp_SifreDegistir
    @KullaniciAdi NVARCHAR(50),
    @EskiSifre NVARCHAR(100),
    @YeniSifre NVARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE Kullanicilar
    SET Sifre = @YeniSifre
    WHERE KullaniciAdi = @KullaniciAdi AND Sifre = @EskiSifre;

    IF @@ROWCOUNT = 0
        THROW 50003, N'Eski şifre yanlış.', 1;
END;
GO

/* ---------- Başlangıç verisi ---------- */
INSERT INTO Masalar (MasaNo, Kapasite) VALUES
    (1, 1), (2, 1), (3, 1), (4, 1), (5, 1),
    (6, 2), (7, 2), (8, 2), (9, 2), (10, 2),
    (11, 4), (12, 4), (13, 4), (14, 4), (15, 4), (16, 4), (17, 4), (18, 4),
    (19, 10), (20, 10);

INSERT INTO Calisanlar (Ad, Soyad, Telefon, Gorev, Maas) VALUES
    (N'Ayşe', N'Örnek', N'05550000001', N'Garson', 30000),
    (N'Mehmet', N'Örnek', N'05550000002', N'Sef', 45000);

/* Örnek kullanıcılar. Gerçek kullanımda ilk iş olarak şifreleri değiştir. */
INSERT INTO Kullanicilar (KullaniciAdi, Sifre, Rol) VALUES
    (N'admin', N'1234', N'Admin'),
    (N'yonetici', N'1234', N'Yonetici'),
    (N'resepsiyon', N'1234', N'Resepsiyon'),
    (N'garson', N'1234', N'Garson');
GO
