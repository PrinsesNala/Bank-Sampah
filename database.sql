-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: localhost:3306
-- Generation Time: Dec 04, 2026 at 11:48 AM
-- Server version: 8.4.3
-- PHP Version: 8.3.33

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `manajemen_bank_sampah`
--

-- --------------------------------------------------------

--
-- Table structure for table `detail_setoran`
--

CREATE TABLE `detail_setoran` (
  `id_detail` int NOT NULL,
  `id_setoran` int NOT NULL,
  `id_jenis` int NOT NULL,
  `id_harga` int NOT NULL,
  `jumlah` decimal(10,2) NOT NULL DEFAULT '0.00',
  `harga_per_kg` decimal(12,2) NOT NULL DEFAULT '0.00',
  `subtotal` decimal(12,2) NOT NULL DEFAULT '0.00'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `harga_sampah`
--

CREATE TABLE `harga_sampah` (
  `id_harga` int NOT NULL,
  `id_jenis` int NOT NULL,
  `id_pengepul` int NOT NULL,
  `harga_per_kg` decimal(12,2) NOT NULL DEFAULT '0.00',
  `tanggal_update` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `harga_sampah`
--

INSERT INTO `harga_sampah` (`id_harga`, `id_jenis`, `id_pengepul`, `harga_per_kg`, `tanggal_update`) VALUES
(2426, 1, 240203, 2500.00, '2026-12-01 19:11:52'),
(2427, 3, 240204, 3000.00, '2026-12-01 20:42:07'),
(2428, 4, 240204, 1800.00, '2026-12-01 20:42:20'),
(2429, 1, 240204, 2200.00, '2026-12-01 20:42:33'),
(2430, 5, 240204, 2500.00, '2026-12-01 20:42:49'),
(2431, 2, 240204, 1500.00, '2026-12-01 20:42:54'),
(2432, 2, 240203, 1200.00, '2026-12-02 13:22:26'),
(2433, 4, 240203, 1800.00, '2026-12-02 13:23:02'),
(2434, 3, 240203, 2500.00, '2026-12-02 13:23:38'),
(2435, 5, 240203, 2000.00, '2026-12-02 13:24:13');

-- --------------------------------------------------------

--
-- Table structure for table `jenis_sampah`
--

CREATE TABLE `jenis_sampah` (
  `id_jenis` int NOT NULL,
  `nama_jenis` varchar(50) NOT NULL,
  `keterangan` text NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `jenis_sampah`
--

INSERT INTO `jenis_sampah` (`id_jenis`, `nama_jenis`, `keterangan`) VALUES
(1, 'Plastik', 'botol air mineral, botol shampoo, botol sabun, gelas plastik, galon plastik,'),
(2, 'Elektronik', 'kulkas, mesin cuci, tv, kipas angin, ac, oven, dispenser, magic com, mixer, vakum cleaner'),
(3, 'Kardus', 'kardus rokok, kardus sepatu, kardus mie instan, kardus tv, kardus kulkas, kardus mesin cuci'),
(4, 'Kaca', 'toples kaca, gelas kaca, botol parfum, botol sirup'),
(5, 'Logam', 'kaleng minuman, kaleng susu, kaleng cat, kaleng biskuit, panci bekas');

-- --------------------------------------------------------

--
-- Table structure for table `nasabah`
--

CREATE TABLE `nasabah` (
  `id_nasabah` int NOT NULL,
  `id_user` int NOT NULL,
  `nama_nasabah` varchar(100) NOT NULL,
  `no_hp` varchar(25) NOT NULL,
  `alamat` text NOT NULL,
  `tanggal_daftar` date NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `nasabah`
--

INSERT INTO `nasabah` (`id_nasabah`, `id_user`, `nama_nasabah`, `no_hp`, `alamat`, `tanggal_daftar`) VALUES
(220203, 2407, 'aluna', '08123456789022', 'Jl. Blue Spider Lily No. 02', '2026-12-01'),
(220205, 2411, 'angkasa', '0812345678912', 'Jl. Melati No.12', '2026-12-01');

-- --------------------------------------------------------

--
-- Table structure for table `penarikkan_saldo`
--

CREATE TABLE `penarikkan_saldo` (
  `id_penarikkan` int NOT NULL,
  `id_nasabah` int NOT NULL,
  `id_petugas` int DEFAULT NULL,
  `tanggal_penarikkan` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `jumlah_penarikkan` decimal(12,2) NOT NULL,
  `status_penarikkan` enum('menunggu','disetujui','ditolak') NOT NULL DEFAULT 'disetujui'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `pengepul`
--

CREATE TABLE `pengepul` (
  `id_pengepul` int NOT NULL,
  `id_user` int NOT NULL,
  `nama_pengepul` varchar(100) NOT NULL,
  `no_hp` varchar(25) NOT NULL,
  `alamat` text NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `pengepul`
--

INSERT INTO `pengepul` (`id_pengepul`, `id_user`, `nama_pengepul`, `no_hp`, `alamat`) VALUES
(240203, 2409, 'awan', '0812345678914', 'Jl. in aja dulu no. 100'),
(240204, 2410, 'langit', '0812345678904', 'Jl. Lentera No. 4');

-- --------------------------------------------------------

--
-- Table structure for table `petugas`
--

CREATE TABLE `petugas` (
  `id_petugas` int NOT NULL,
  `id_user` int NOT NULL,
  `nama_petugas` varchar(100) NOT NULL,
  `no_hp` varchar(25) NOT NULL,
  `jabatan` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `petugas`
--

INSERT INTO `petugas` (`id_petugas`, `id_user`, `nama_petugas`, `no_hp`, `jabatan`) VALUES
(200204, 2405, 'bulan', '081234567890', 'Petugas'),
(200205, 2406, 'bintang', '0812345678902', 'Petugas'),
(200206, 2412, 'Administrator', '-', 'Administrator'),
(200207, 2413, 'Administrator', '-', 'Administrator');

-- --------------------------------------------------------

--
-- Table structure for table `saldo_nasabah`
--

CREATE TABLE `saldo_nasabah` (
  `id_saldo` int NOT NULL,
  `id_nasabah` int NOT NULL,
  `saldo` decimal(12,2) NOT NULL DEFAULT '0.00',
  `tanggal_update` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `setoran_sampah`
--

CREATE TABLE `setoran_sampah` (
  `id_setoran` int NOT NULL,
  `id_nasabah` int NOT NULL,
  `id_petugas` int DEFAULT NULL,
  `id_pengepul` int NOT NULL,
  `tanggal_setor` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `total_berat` decimal(10,2) NOT NULL DEFAULT '0.00',
  `total_harga` decimal(12,2) NOT NULL DEFAULT '0.00',
  `status_setoran` enum('menunggu','disetujui','ditolak') NOT NULL DEFAULT 'menunggu'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `user`
--

CREATE TABLE `user` (
  `id_user` int NOT NULL,
  `nama_user` varchar(100) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('nasabah','petugas','pengepul') NOT NULL,
  `status_akun` enum('menunggu','disetujui','ditolak') NOT NULL DEFAULT 'menunggu'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `user`
--

INSERT INTO `user` (`id_user`, `nama_user`, `username`, `password`, `role`, `status_akun`) VALUES
(2405, 'bulan', 'petugas1', 'scrypt:32768:8:1$aYHCjuHTnkQZEOZ9$91ac34a7843853012bca0fc9dbf76721a72292eded1a6e5f6efd694313039b14cc8ff769e029be7dc87f4eafa52f8b107bbac6b464d73666ad49b80045c6820a', 'petugas', 'disetujui'),
(2406, 'bintang', 'petugas2', 'scrypt:32768:8:1$VcYoVVfXrlrrsHXo$57a672a28dd772e3b3eb6d29c3bd3112c332c4c7051d5743883cc2c5518a5a5a199ca73c839b721f7498a13090bfeca60dc31d685c9c65cb42390fa25df7bd74', 'petugas', 'disetujui'),
(2407, 'aluna', 'nasabah2', 'scrypt:32768:8:1$WKVUwwh1vUv2BGZT$406760098343e503347f6b068b8eb52606a0904e0cdaf431030d0f9c98c24901d08605fb44e1f1d1fa32eb136e6b62d61516aa4722baeda4d0e517ce806bbc2b', 'nasabah', 'disetujui'),
(2409, 'awan', 'pengepul1', 'scrypt:32768:8:1$m69phFeqjaBrkGl7$c1073d192829ebc594ab711a6e40365ac2d44236b38a2c1548610662620dc961da421e756cd3ebaf6b9ad74bb54209ef1066ae2a3cf01187686fad733b5912d9', 'pengepul', 'disetujui'),
(2410, 'langit', 'pengepul2', 'scrypt:32768:8:1$slR5Hc2DOuA4bHfi$9b0880b16f174c1b6b60ad38ceabc926c851956f9d131f058d72ecfd20292482fee218956ebc6c22a314b5e78e7fe9aa0a5aa93f81321a58dcb29e67eb8ae6f7', 'pengepul', 'disetujui'),
(2411, 'angkasa', 'nasabah1', 'scrypt:32768:8:1$i2ZkwNnuErC8jBn7$6cf421e497fd9a8e9f185449000c5b39a6e5f9f046a86be6dd00d758347eb399a427fb1b037674dc07b18034ac2142f04b5cf670e93e0ef56f51f943bbc8c74f', 'nasabah', 'disetujui'),
(2412, 'Administrator', 'admin utama', 'scrypt:32768:8:1$SR62vQYzKkNoRVmz$f9dd624553e2f62d7abecd04f12fa3cc2759656700e117858e07358224d1fa49435b3526a653acfc326ebaced5127db16e66add0a1d26484cb12fe66696c170c', 'petugas', 'disetujui'),
(2413, 'Administrator', 'admin', 'scrypt:32768:8:1$mHdFKuw76cIE65Ic$998ce292344d6ac29a3999062798e0085daf0b2fa54ba2ae9541fbfc40dfb8ef238c0847ea0da0819ffb01c066be92090ad06be47b9a5425a20b4f35cb83a4ca', 'petugas', 'disetujui');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `detail_setoran`
--
ALTER TABLE `detail_setoran`
  ADD PRIMARY KEY (`id_detail`),
  ADD KEY `id_setoran` (`id_setoran`),
  ADD KEY `id_jenis` (`id_jenis`),
  ADD KEY `fk_detail_harga` (`id_harga`);

--
-- Indexes for table `harga_sampah`
--
ALTER TABLE `harga_sampah`
  ADD PRIMARY KEY (`id_harga`),
  ADD UNIQUE KEY `unik_harga_pengepul_jenis` (`id_pengepul`,`id_jenis`),
  ADD KEY `id_jenis` (`id_jenis`),
  ADD KEY `id_pengepul` (`id_pengepul`);

--
-- Indexes for table `jenis_sampah`
--
ALTER TABLE `jenis_sampah`
  ADD PRIMARY KEY (`id_jenis`);

--
-- Indexes for table `nasabah`
--
ALTER TABLE `nasabah`
  ADD PRIMARY KEY (`id_nasabah`),
  ADD UNIQUE KEY `unik_nasabah_user` (`id_user`);

--
-- Indexes for table `penarikkan_saldo`
--
ALTER TABLE `penarikkan_saldo`
  ADD PRIMARY KEY (`id_penarikkan`),
  ADD KEY `id_nasabah` (`id_nasabah`),
  ADD KEY `id_petugas` (`id_petugas`);

--
-- Indexes for table `pengepul`
--
ALTER TABLE `pengepul`
  ADD PRIMARY KEY (`id_pengepul`),
  ADD UNIQUE KEY `unik_pengepul_user` (`id_user`);

--
-- Indexes for table `petugas`
--
ALTER TABLE `petugas`
  ADD PRIMARY KEY (`id_petugas`),
  ADD UNIQUE KEY `unik_petugas_user` (`id_user`);

--
-- Indexes for table `saldo_nasabah`
--
ALTER TABLE `saldo_nasabah`
  ADD PRIMARY KEY (`id_saldo`),
  ADD UNIQUE KEY `id_nasabah` (`id_nasabah`);

--
-- Indexes for table `setoran_sampah`
--
ALTER TABLE `setoran_sampah`
  ADD PRIMARY KEY (`id_setoran`),
  ADD KEY `id_nasabah` (`id_nasabah`),
  ADD KEY `id_petugas` (`id_petugas`),
  ADD KEY `fk_setoran_pengepul` (`id_pengepul`);

--
-- Indexes for table `user`
--
ALTER TABLE `user`
  ADD PRIMARY KEY (`id_user`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `detail_setoran`
--
ALTER TABLE `detail_setoran`
  MODIFY `id_detail` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `harga_sampah`
--
ALTER TABLE `harga_sampah`
  MODIFY `id_harga` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2436;

--
-- AUTO_INCREMENT for table `jenis_sampah`
--
ALTER TABLE `jenis_sampah`
  MODIFY `id_jenis` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `nasabah`
--
ALTER TABLE `nasabah`
  MODIFY `id_nasabah` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=220206;

--
-- AUTO_INCREMENT for table `penarikkan_saldo`
--
ALTER TABLE `penarikkan_saldo`
  MODIFY `id_penarikkan` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `pengepul`
--
ALTER TABLE `pengepul`
  MODIFY `id_pengepul` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=240205;

--
-- AUTO_INCREMENT for table `petugas`
--
ALTER TABLE `petugas`
  MODIFY `id_petugas` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=200208;

--
-- AUTO_INCREMENT for table `saldo_nasabah`
--
ALTER TABLE `saldo_nasabah`
  MODIFY `id_saldo` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2202023;

--
-- AUTO_INCREMENT for table `setoran_sampah`
--
ALTER TABLE `setoran_sampah`
  MODIFY `id_setoran` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `user`
--
ALTER TABLE `user`
  MODIFY `id_user` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2414;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `detail_setoran`
--
ALTER TABLE `detail_setoran`
  ADD CONSTRAINT `fk_detail_harga` FOREIGN KEY (`id_harga`) REFERENCES `harga_sampah` (`id_harga`),
  ADD CONSTRAINT `fk_detail_jenis` FOREIGN KEY (`id_jenis`) REFERENCES `jenis_sampah` (`id_jenis`),
  ADD CONSTRAINT `fk_detail_setoran` FOREIGN KEY (`id_setoran`) REFERENCES `setoran_sampah` (`id_setoran`);

--
-- Constraints for table `harga_sampah`
--
ALTER TABLE `harga_sampah`
  ADD CONSTRAINT `fk_harga_jenis` FOREIGN KEY (`id_jenis`) REFERENCES `jenis_sampah` (`id_jenis`),
  ADD CONSTRAINT `fk_harga_pengepul` FOREIGN KEY (`id_pengepul`) REFERENCES `pengepul` (`id_pengepul`);

--
-- Constraints for table `nasabah`
--
ALTER TABLE `nasabah`
  ADD CONSTRAINT `fk_nasabah_user` FOREIGN KEY (`id_user`) REFERENCES `user` (`id_user`);

--
-- Constraints for table `penarikkan_saldo`
--
ALTER TABLE `penarikkan_saldo`
  ADD CONSTRAINT `fk_penarikkan_nasabah` FOREIGN KEY (`id_nasabah`) REFERENCES `nasabah` (`id_nasabah`),
  ADD CONSTRAINT `fk_penarikkan_petugas` FOREIGN KEY (`id_petugas`) REFERENCES `petugas` (`id_petugas`);

--
-- Constraints for table `pengepul`
--
ALTER TABLE `pengepul`
  ADD CONSTRAINT `fk_pengepul_user` FOREIGN KEY (`id_user`) REFERENCES `user` (`id_user`);

--
-- Constraints for table `petugas`
--
ALTER TABLE `petugas`
  ADD CONSTRAINT `fk_petugas_user` FOREIGN KEY (`id_user`) REFERENCES `user` (`id_user`);

--
-- Constraints for table `saldo_nasabah`
--
ALTER TABLE `saldo_nasabah`
  ADD CONSTRAINT `fk_saldo_nasabah` FOREIGN KEY (`id_nasabah`) REFERENCES `nasabah` (`id_nasabah`);

--
-- Constraints for table `setoran_sampah`
--
ALTER TABLE `setoran_sampah`
  ADD CONSTRAINT `fk_setoran_nasabah` FOREIGN KEY (`id_nasabah`) REFERENCES `nasabah` (`id_nasabah`),
  ADD CONSTRAINT `fk_setoran_pengepul` FOREIGN KEY (`id_pengepul`) REFERENCES `pengepul` (`id_pengepul`),
  ADD CONSTRAINT `fk_setoran_petugas` FOREIGN KEY (`id_petugas`) REFERENCES `petugas` (`id_petugas`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
