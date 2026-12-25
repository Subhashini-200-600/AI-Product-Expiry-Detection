CREATE DATABASE  IF NOT EXISTS `inventory_db` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `inventory_db`;
-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: inventory_db
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `categories`
--

DROP TABLE IF EXISTS `categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `categories` (
  `id` int NOT NULL AUTO_INCREMENT,
  `category_name` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `categories`
--

LOCK TABLES `categories` WRITE;
/*!40000 ALTER TABLE `categories` DISABLE KEYS */;
/*!40000 ALTER TABLE `categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `customer_behavior`
--

DROP TABLE IF EXISTS `customer_behavior`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `customer_behavior` (
  `id` int NOT NULL AUTO_INCREMENT,
  `customer_id` int DEFAULT NULL,
  `product_id` int DEFAULT NULL,
  `purchase_frequency` int DEFAULT NULL,
  `purchase_date` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `customer_behavior_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `customer_behavior`
--

LOCK TABLES `customer_behavior` WRITE;
/*!40000 ALTER TABLE `customer_behavior` DISABLE KEYS */;
/*!40000 ALTER TABLE `customer_behavior` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `inventory_prediction`
--

DROP TABLE IF EXISTS `inventory_prediction`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `inventory_prediction` (
  `id` int NOT NULL AUTO_INCREMENT,
  `product_id` int DEFAULT NULL,
  `predicted_quantity` int DEFAULT NULL,
  `prediction_date` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `inventory_prediction_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `inventory_prediction`
--

LOCK TABLES `inventory_prediction` WRITE;
/*!40000 ALTER TABLE `inventory_prediction` DISABLE KEYS */;
/*!40000 ALTER TABLE `inventory_prediction` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pending_products`
--

DROP TABLE IF EXISTS `pending_products`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pending_products` (
  `id` int NOT NULL AUTO_INCREMENT,
  `manufacturing_date` varchar(20) DEFAULT NULL,
  `expiry_date` varchar(20) DEFAULT NULL,
  `status` varchar(20) DEFAULT 'Pending',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `product_id` int DEFAULT NULL,
  `qr_exists` tinyint(1) DEFAULT '0',
  `net_weight` varchar(50) DEFAULT NULL,
  `product_name` varchar(100) DEFAULT NULL,
  `price` varchar(50) DEFAULT NULL,
  `quantity` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=186 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pending_products`
--

LOCK TABLES `pending_products` WRITE;
/*!40000 ALTER TABLE `pending_products` DISABLE KEYS */;
INSERT INTO `pending_products` VALUES (1,NULL,NULL,'Pending','2026-08-20 06:16:11',NULL,0,NULL,NULL,NULL,NULL),(2,NULL,NULL,'Pending','2026-08-20 06:27:59',NULL,0,NULL,NULL,NULL,NULL),(3,NULL,NULL,'Pending','2026-08-20 06:30:24',NULL,0,NULL,NULL,NULL,NULL),(4,NULL,NULL,'Pending','2026-08-23 09:36:36',NULL,0,NULL,NULL,NULL,NULL),(5,NULL,NULL,'Pending','2026-08-23 09:37:30',NULL,0,NULL,NULL,NULL,NULL),(6,NULL,NULL,'Pending','2026-08-23 09:46:31',NULL,0,NULL,NULL,NULL,NULL),(7,NULL,NULL,'Pending','2026-08-23 09:47:58',NULL,0,NULL,NULL,NULL,NULL),(8,'2026-08-12','2027-08-12','Pending','2026-08-23 10:44:01',NULL,0,NULL,NULL,NULL,NULL),(9,'2026-08-12','2027-08-12','Pending','2026-08-23 10:45:17',NULL,0,NULL,NULL,NULL,NULL),(10,'2026-08-12','2027-08-12','Pending','2026-08-23 10:54:22',NULL,0,NULL,NULL,NULL,NULL),(11,'2026-08-12','2027-08-12','Pending','2026-08-23 10:55:51',NULL,0,NULL,NULL,NULL,NULL),(12,'2026-08-12','2027-08-12','Pending','2026-08-23 11:00:54',NULL,0,NULL,NULL,NULL,NULL),(13,'2026-08-12','2027-08-12','Pending','2026-08-23 11:09:12',NULL,0,NULL,NULL,NULL,NULL),(14,'2026-08-12','2027-08-12','Pending','2026-08-24 18:15:50',NULL,0,'500 g',NULL,NULL,NULL),(15,'2026-08-12','2027-08-12','Pending','2026-08-25 17:06:25',NULL,0,'500 g',NULL,NULL,NULL),(16,'2023-10-10','2024-10-10','Pending','2026-08-25 17:32:34',NULL,0,'500 g',NULL,NULL,NULL),(17,'2023-10-10','2024-10-10','Pending','2026-08-25 17:37:47',NULL,0,'500 g',NULL,NULL,NULL),(18,'2023-10-10','2024-10-10','Pending','2026-08-25 17:38:46',NULL,0,'500 g',NULL,NULL,NULL),(19,'2023-10-10','2024-10-10','Pending','2026-08-25 17:39:17',NULL,0,'500 g',NULL,NULL,NULL),(20,'2023-10-10','2024-10-10','Pending','2026-08-25 17:39:54',NULL,0,'500 g',NULL,NULL,NULL),(21,'2023-10-10','2024-10-10','Pending','2026-08-25 17:41:32',NULL,0,'500 g',NULL,NULL,NULL),(22,'2023-10-10','2024-10-10','Pending','2026-08-25 17:42:09',NULL,0,'500 g',NULL,NULL,NULL),(23,'2023-10-10','2024-10-10','Pending','2026-08-26 13:47:50',NULL,0,'500 g',NULL,NULL,NULL),(24,'2023-10-10','2024-10-10','Pending','2026-08-26 13:59:00',NULL,0,'500 g',NULL,NULL,NULL),(25,'2023-10-10','2024-10-10','Pending','2026-08-26 13:59:48',NULL,0,'500 g',NULL,NULL,NULL),(26,'2023-10-10','2024-10-10','Pending','2026-08-26 14:12:32',NULL,0,'500 g',NULL,NULL,NULL),(27,'2023-10-10','2024-10-10','Pending','2026-08-26 14:21:29',NULL,0,'500 g',NULL,NULL,NULL),(28,'2023-10-10','2024-10-10','Pending','2026-08-26 16:24:04',NULL,0,'500 g','ORGANIC QUINOA',NULL,NULL),(29,'2023-10-10','2024-10-10','Approved','2026-08-26 16:38:33',69,0,'500 g','ORGANIC QUINOA',NULL,NULL),(30,'2023-10-10','2024-10-10','Pending','2026-08-26 17:52:14',NULL,0,'500 g','ORGANIC QUINOA',NULL,NULL),(31,'2023-10-10','2024-10-10','Pending','2026-08-26 17:52:17',NULL,0,'500 g','ORGANIC QUINOA',NULL,NULL),(32,'2026-08-12','2027-08-12','Pending','2026-08-26 17:52:52',NULL,0,'500 g','Biscuit',NULL,NULL),(33,'2023-10-10','2024-10-10','Approved','2026-08-30 16:21:43',75,0,'500 g','ORGANIC QUINOA',NULL,NULL),(34,NULL,NULL,'Pending','2026-08-30 16:28:47',NULL,0,NULL,NULL,NULL,NULL),(35,NULL,NULL,'Pending','2026-08-30 16:55:56',NULL,0,NULL,NULL,NULL,NULL),(36,NULL,NULL,'Pending','2026-08-30 17:02:08',NULL,0,NULL,NULL,NULL,NULL),(37,NULL,NULL,'Pending','2026-08-31 15:40:16',NULL,0,NULL,NULL,NULL,NULL),(38,NULL,NULL,'Pending','2026-08-31 16:29:03',NULL,0,NULL,NULL,NULL,NULL),(39,NULL,NULL,'Pending','2026-08-31 16:31:18',NULL,0,NULL,NULL,NULL,NULL),(40,'2026-01-01','2027-01-01','Approved','2026-08-31 18:02:10',76,0,NULL,NULL,NULL,NULL),(41,NULL,NULL,'Pending','2026-08-31 18:10:34',NULL,0,NULL,NULL,NULL,NULL),(42,NULL,NULL,'Pending','2026-09-05 09:22:41',NULL,0,NULL,NULL,NULL,NULL),(43,NULL,NULL,'Pending','2026-09-05 09:23:25',NULL,0,NULL,NULL,NULL,NULL),(44,NULL,NULL,'Pending','2026-09-05 09:24:18',NULL,0,NULL,NULL,NULL,NULL),(45,NULL,NULL,'Pending','2026-09-05 09:29:21',NULL,0,NULL,NULL,NULL,NULL),(46,NULL,NULL,'Pending','2026-09-05 09:29:21',NULL,0,NULL,NULL,NULL,NULL),(47,NULL,NULL,'Pending','2026-09-05 09:32:07',NULL,0,NULL,NULL,NULL,NULL),(48,NULL,NULL,'Pending','2026-09-28 06:13:55',NULL,0,NULL,'MRP < 10',NULL,NULL),(49,NULL,NULL,'Pending','2026-09-28 06:14:29',NULL,0,NULL,'ExP:',NULL,NULL),(50,NULL,NULL,'Pending','2026-09-28 06:15:16',NULL,0,NULL,'No. 34 1412/35',NULL,NULL),(51,NULL,NULL,'Pending','2026-09-28 06:22:39',NULL,0,NULL,'No. 34 1412/35',NULL,NULL),(52,NULL,NULL,'Pending','2026-09-28 06:30:11',NULL,0,NULL,'Lot & Control No',NULL,NULL),(53,NULL,NULL,'Pending','2026-10-08 17:48:18',NULL,0,NULL,'(ecord 65g',NULL,NULL),(54,NULL,NULL,'Pending','2026-10-08 17:49:04',NULL,0,NULL,'JNN',NULL,NULL),(55,NULL,NULL,'Pending','2026-10-08 17:50:26',NULL,0,NULL,'PC:',NULL,NULL),(56,NULL,NULL,'Pending','2026-10-08 17:50:55',NULL,0,NULL,'No. 34 1412/35',NULL,NULL),(57,NULL,NULL,'Pending','2026-10-08 17:51:56',NULL,0,NULL,'No. 34 1412/35',NULL,NULL),(58,NULL,NULL,'Pending','2026-10-08 17:52:00',NULL,0,NULL,'No. 34 1412/35',NULL,NULL),(59,NULL,NULL,'Pending','2026-10-08 18:00:47',NULL,0,NULL,'Lot & Control No',NULL,NULL),(60,'2023-10-10','2024-10-10','Pending','2026-10-08 18:01:41',NULL,0,'500 g','ORGANIC QUINOA',NULL,NULL),(61,'2020-08-10',NULL,'Pending','2026-10-11 12:59:41',NULL,0,NULL,'Lot No',NULL,NULL),(62,'2020-08-10',NULL,'Pending','2026-10-11 13:00:04',NULL,0,NULL,'Lot No',NULL,NULL),(63,'2020-08-10',NULL,'Pending','2026-10-11 13:21:33',NULL,0,NULL,'Lot No',NULL,NULL),(64,NULL,NULL,'Pending','2026-10-11 13:22:02',NULL,0,NULL,'Chips',NULL,NULL),(65,NULL,NULL,'Pending','2026-10-11 13:22:49',NULL,0,NULL,'Chips',NULL,NULL),(66,'2020-08-10',NULL,'Pending','2026-10-11 13:23:16',NULL,0,NULL,'Lot No',NULL,NULL),(67,NULL,NULL,'Pending','2026-10-11 13:25:25',NULL,0,NULL,'Lot & Control No',NULL,NULL),(68,NULL,NULL,'Pending','2026-10-11 13:46:13',NULL,0,NULL,'Lot & Control No',NULL,NULL),(69,'2020-08-10',NULL,'Pending','2026-10-11 13:47:03',NULL,0,NULL,'Lot No',NULL,NULL),(70,NULL,NULL,'Pending','2026-10-11 13:48:10',NULL,0,NULL,'P6u708',NULL,NULL),(71,NULL,NULL,'Pending','2026-10-11 13:48:45',NULL,0,NULL,'Per',NULL,NULL),(72,NULL,NULL,'Pending','2026-10-11 13:48:49',NULL,0,NULL,'Per',NULL,NULL),(73,NULL,NULL,'Pending','2026-10-11 13:50:12',NULL,0,NULL,'Link ir',NULL,NULL),(74,'2020-08-10',NULL,'Pending','2026-10-11 14:13:50',NULL,0,NULL,'Lot No',NULL,NULL),(75,'2020-08-10','2023-08-09','Approved','2026-10-11 14:22:30',78,0,NULL,'Lot No',NULL,NULL),(76,NULL,'2030-03-04','Pending','2026-10-11 14:24:11',NULL,0,NULL,'Lot & Control No',NULL,NULL),(77,NULL,'2030-03-04','Pending','2026-10-11 14:33:16',NULL,0,NULL,'Lot & Control No',NULL,NULL),(78,NULL,'2030-03-04','Pending','2026-10-11 14:34:38',NULL,0,NULL,'Lot & Control No',NULL,NULL),(79,NULL,'2030-03-04','Pending','2026-10-11 14:35:08',NULL,0,NULL,'Lot & Control No',NULL,NULL),(80,NULL,'2030-03-04','Pending','2026-10-11 14:38:39',NULL,0,NULL,'Lot & Control No',NULL,NULL),(81,NULL,'2030-03-04','Pending','2026-10-11 14:39:24',NULL,0,NULL,'Lot & Control No',NULL,NULL),(82,NULL,'2030-03-04','Pending','2026-10-11 14:41:21',NULL,0,NULL,'Lot & Control No',NULL,NULL),(83,NULL,'2030-03-04','Pending','2026-10-11 14:41:42',NULL,0,NULL,'Lot & Control No',NULL,NULL),(84,NULL,'2030-03-04','Pending','2026-10-11 14:47:42',NULL,0,NULL,'Lot & Control No',NULL,NULL),(85,NULL,'2030-03-04','Pending','2026-10-11 14:54:17',NULL,0,NULL,'Lot & Control No',NULL,NULL),(86,NULL,NULL,'Pending','2026-10-11 16:58:45',NULL,0,NULL,'Lot & Control No',NULL,NULL),(87,NULL,NULL,'Pending','2026-10-11 16:59:15',NULL,0,NULL,'Lot & Control No',NULL,NULL),(88,NULL,'2030-03-04','Pending','2026-10-11 17:10:12',NULL,0,NULL,'Lot & Control No',NULL,NULL),(89,NULL,NULL,'Pending','2026-10-11 17:45:36',NULL,0,NULL,'Lot & Control No',NULL,NULL),(90,NULL,'2030-03-04','Pending','2026-10-11 17:52:26',NULL,0,NULL,'Lot & Control No',NULL,NULL),(91,'2030-03-04','2030-03-04','Pending','2026-10-11 18:11:08',NULL,0,NULL,'Lot & Control No',NULL,NULL),(92,'2030-03-04','2030-03-04','Pending','2026-10-12 09:16:30',NULL,0,NULL,'Lot & Control No',NULL,NULL),(93,NULL,'2030-03-04','Pending','2026-10-12 09:46:21',NULL,0,NULL,'Lot & Control No',NULL,NULL),(94,NULL,'2030-03-04','Pending','2026-10-12 09:57:26',NULL,0,NULL,'Lot & Control No',NULL,NULL),(95,'2024-03-04','2030-03-04','Pending','2026-10-12 10:24:50',NULL,0,NULL,'Lot & Control No',NULL,NULL),(96,'2024-03-04','2030-03-04','Pending','2026-10-12 10:24:51',NULL,0,NULL,'Lot & Control No',NULL,NULL),(97,'2024-03-04','2030-03-04','Approved','2026-10-12 15:25:57',79,0,NULL,'Lot & Control No',NULL,NULL),(98,NULL,'2023-08-09','Pending','2026-10-13 06:03:17',NULL,0,NULL,'Lot No.',NULL,NULL),(99,'2024-03-04','2030-03-04','Pending','2026-10-13 06:03:55',NULL,0,NULL,'Lot & Control No',NULL,NULL),(100,NULL,'2023-08-09','Pending','2026-10-13 06:04:50',NULL,0,NULL,'Lot No.',NULL,NULL),(101,NULL,'2023-08-09','Pending','2026-10-13 06:04:56',NULL,0,NULL,'Lot No.',NULL,NULL),(102,'2020-08-10','2023-08-09','Pending','2026-10-13 06:25:45',NULL,0,NULL,'Lot No.',NULL,NULL),(103,NULL,NULL,'Pending','2026-10-13 06:26:34',NULL,0,NULL,'Lot & Control No',NULL,NULL),(104,NULL,NULL,'Pending','2026-10-13 06:26:56',NULL,0,NULL,'Lot & Control No',NULL,NULL),(105,NULL,NULL,'Pending','2026-10-13 06:27:33',NULL,0,NULL,'Lot & Control No',NULL,NULL),(106,NULL,NULL,'Pending','2026-10-18 14:42:42',NULL,0,NULL,'IlOi No:',NULL,NULL),(107,NULL,NULL,'Pending','2026-10-18 14:42:44',NULL,0,NULL,'IlOi No:',NULL,NULL),(108,NULL,NULL,'Pending','2026-10-18 14:46:43',NULL,0,NULL,'auy',NULL,NULL),(109,NULL,NULL,'Pending','2026-10-18 15:03:02',NULL,0,NULL,'BaTcK NO:B272',NULL,NULL),(110,NULL,NULL,'Pending','2026-10-18 15:03:42',NULL,0,NULL,'IlOi No:',NULL,NULL),(111,NULL,NULL,'Pending','2026-10-18 15:04:28',NULL,0,NULL,'auy',NULL,NULL),(112,NULL,NULL,'Pending','2026-10-18 15:09:13',NULL,0,NULL,'auy',NULL,NULL),(113,NULL,NULL,'Pending','2026-10-18 15:10:23',NULL,0,NULL,'IlOi No:',NULL,NULL),(114,NULL,NULL,'Pending','2026-10-18 15:11:06',NULL,0,NULL,'auy',NULL,NULL),(115,NULL,NULL,'Pending','2026-10-18 15:41:30',NULL,0,NULL,'auy',NULL,NULL),(116,NULL,NULL,'Pending','2026-10-20 09:41:49',NULL,0,NULL,'92026062 + 8pz','70.0',NULL),(117,NULL,NULL,'Pending','2026-10-20 09:42:17',NULL,0,NULL,'TGR125052026','45.00',NULL),(118,NULL,NULL,'Pending','2026-10-20 09:42:21',NULL,0,NULL,'TGR125052026','45.00',NULL),(119,NULL,NULL,'Pending','2026-10-20 09:42:52',NULL,0,NULL,'Q611BPSY2',NULL,NULL),(120,NULL,NULL,'Pending','2026-10-26 14:03:44',NULL,0,NULL,NULL,NULL,NULL),(121,NULL,NULL,'Pending','2026-10-26 14:03:46',NULL,0,NULL,NULL,NULL,NULL),(122,NULL,NULL,'Pending','2026-10-26 14:03:47',NULL,0,NULL,NULL,NULL,NULL),(123,NULL,NULL,'Pending','2026-10-26 14:05:21',NULL,0,NULL,'Q611BPSY2',NULL,NULL),(124,NULL,NULL,'Pending','2026-10-26 14:06:23',NULL,0,NULL,'OHAOB2',NULL,NULL),(125,NULL,NULL,'Pending','2026-10-26 14:06:23',NULL,0,NULL,'Q611BPSY2',NULL,NULL),(126,'2020-08-10','2023-08-09','Pending','2026-10-27 14:00:40',NULL,0,NULL,'OHAOB2',NULL,NULL),(127,'2020-08-10','2023-08-09','Pending','2026-10-27 14:01:06',NULL,0,NULL,'OHAOB2',NULL,NULL),(128,'2024-03-04','2030-03-01','Pending','2026-10-27 14:01:45',NULL,0,NULL,'Q611BPSY2',NULL,NULL),(129,'2026-05-25','2027-05-24','Approved','2026-10-27 14:02:39',81,0,NULL,'TGR125052026','45.00',NULL),(130,NULL,'2026-11-01','Pending','2026-10-27 14:12:14',NULL,0,NULL,'KARUN BAKES',NULL,NULL),(131,NULL,'2026-11-01','Pending','2026-10-27 14:13:05',NULL,0,NULL,'KARUN BAKES',NULL,NULL),(132,NULL,'2026-11-01','Pending','2026-10-27 14:13:05',NULL,0,NULL,'KARUN BAKES',NULL,NULL),(133,NULL,NULL,'Pending','2026-10-27 14:17:15',NULL,0,'250 gm','@ORI TASTE','100.00',NULL),(134,NULL,'2026-11-01','Pending','2026-10-27 14:20:55',NULL,0,NULL,'KARUN BAKES',NULL,NULL),(135,'2026-10-27','2026-11-01','Approved','2026-10-27 14:41:19',82,0,NULL,'KARUN BAKES',NULL,NULL),(136,NULL,NULL,'Pending','2026-10-27 14:42:53',NULL,0,'250 gm','@ORI TASTE','100.00',NULL),(137,'2024-03-04','2030-03-01','Pending','2026-10-27 14:43:30',NULL,0,NULL,'Q611BPSY2',NULL,NULL),(138,'2026-10-27','2026-11-01','Pending','2026-10-27 17:42:04',NULL,0,NULL,'KARUN BAKES',NULL,NULL),(139,NULL,NULL,'Pending','2026-10-27 17:43:14',NULL,0,'250 gm','@ORI TASTE','100.00',NULL),(140,NULL,NULL,'Pending','2026-10-27 17:43:14',NULL,0,'250 gm','@ORI TASTE','100.00',NULL),(141,NULL,NULL,'Pending','2026-10-27 17:43:15',NULL,0,'250 gm','@ORI TASTE','100.00',NULL),(142,NULL,NULL,'Pending','2026-10-27 17:46:57',NULL,0,'250 gm','@ORI TASTE','100.00',NULL),(143,'2024-03-04',NULL,'Pending','2026-10-27 17:47:45',NULL,0,NULL,'Q611BPSY2',NULL,NULL),(144,'2026-10-27','2026-11-01','Pending','2026-10-27 17:49:21',NULL,0,NULL,'KARUN BAKES',NULL,NULL),(145,'2024-03-04',NULL,'Pending','2026-10-27 17:53:45',NULL,0,NULL,'Q611BPSY2',NULL,NULL),(146,NULL,NULL,'Pending','2026-10-27 18:05:09',NULL,0,'250 gm','@ORI TASTE','100.00',NULL),(147,NULL,NULL,'Pending','2026-10-27 18:05:09',NULL,0,'250 gm','@ORI TASTE','100.00',NULL),(148,'2024-03-04',NULL,'Pending','2026-10-27 18:05:10',NULL,0,NULL,'Q611BPSY2',NULL,NULL),(149,'2024-03-04',NULL,'Pending','2026-10-27 18:05:37',NULL,0,NULL,'Q611BPSY2',NULL,NULL),(150,'2024-03-04','2030-03-01','Pending','2026-10-27 18:12:19',NULL,0,NULL,'Q611BPSY2',NULL,NULL),(151,'2020-08-10','2023-08-09','Pending','2026-10-27 18:12:50',NULL,0,NULL,'OHAOB2',NULL,NULL),(152,'2026-10-27','2026-11-01','Pending','2026-10-27 18:13:38',NULL,0,NULL,'KARUN BAKES',NULL,NULL),(153,'2026-10-27','2026-11-01','Pending','2026-10-28 16:11:24',NULL,0,NULL,'KARUN BAKES',NULL,NULL),(154,'2026-10-27','2026-11-01','Pending','2026-10-28 16:15:35',NULL,0,NULL,'KARUN BAKES',NULL,NULL),(155,'2024-03-04','2030-03-01','Pending','2026-10-28 16:16:20',NULL,0,NULL,'Q611BPSY2',NULL,NULL),(156,NULL,NULL,'Pending','2026-10-28 16:17:21',NULL,0,NULL,'92026062 + 8pz','70.0',NULL),(157,'2026-05-25','2027-05-24','Approved','2026-10-28 16:17:53',83,0,NULL,'TGR125052026','0.31',NULL),(158,NULL,NULL,'Pending','2026-10-28 16:20:55',NULL,0,NULL,NULL,NULL,NULL),(159,'2021-01-16','2024-01-16','Pending','2026-10-28 16:28:41',NULL,0,NULL,'Reg:',NULL,NULL),(160,NULL,NULL,'Pending','2026-10-28 16:30:07',NULL,0,NULL,'Code:',NULL,NULL),(161,NULL,NULL,'Pending','2026-10-31 10:16:22',NULL,0,NULL,'KARUN BAKES',NULL,NULL),(162,NULL,NULL,'Pending','2026-10-31 10:17:25',NULL,0,NULL,'KARUN',NULL,NULL),(163,'2026-10-27','2026-11-01','Pending','2026-10-31 10:18:31',NULL,0,NULL,'BAKES',NULL,NULL),(164,'2020-08-10','2023-08-09','Pending','2026-10-31 10:27:06',NULL,0,NULL,'OH1OB2',NULL,NULL),(165,NULL,NULL,'Pending','2026-11-05 15:40:11',NULL,0,NULL,'Rs 50 O0','50',NULL),(166,NULL,'2028-06-01','Pending','2026-11-05 15:41:56',NULL,0,NULL,'Rs 50 O0','50',NULL),(167,'2026-07-01','2028-06-01','Pending','2026-11-05 15:46:29',NULL,0,NULL,'IODE','50.00',NULL),(168,'2026-07-01','2028-06-01','Pending','2026-11-05 15:48:45',NULL,0,NULL,'IODE','50.00',NULL),(169,NULL,'2028-06-01','Pending','2026-11-05 15:50:44',NULL,0,NULL,'IODEX','50',NULL),(170,NULL,'2028-06-01','Pending','2026-11-05 15:51:32',NULL,0,NULL,'IODEX','50',NULL),(171,'2026-07-01','2028-06-01','Approved','2026-11-05 15:52:35',84,0,NULL,'IODE','50.00',NULL),(172,'2026-07-01','2028-06-01','Approved','2026-11-05 15:54:31',85,0,NULL,'IODE','50.00',NULL),(173,'2026-07-01','2028-06-01','Pending','2026-11-05 15:59:29',NULL,0,NULL,'IODE','50.00',NULL),(174,NULL,'2028-06-01','Pending','2026-11-06 09:36:52',NULL,0,NULL,'IODEX','50',NULL),(175,'2026-07-01','2028-06-01','Approved','2026-11-06 09:37:17',86,0,NULL,'IODE','50.00',NULL),(176,'2026-07-01','2028-06-01','Approved','2026-11-06 09:41:50',86,0,NULL,'IODE','50.00',NULL),(177,'2026-07-01','2028-06-01','Approved','2026-11-06 09:47:48',86,0,NULL,'IODE','50.00',NULL),(178,'2026-07-01','2028-06-01','Approved','2026-11-06 15:11:38',86,0,NULL,'IODE','50.00',NULL),(179,'2026-07-01','2028-06-01','Approved','2026-11-06 15:26:19',86,0,NULL,'IODE','50.00',NULL),(180,'2026-07-01','2028-06-01','Approved','2026-11-08 09:34:03',86,0,NULL,'IODE','50.00',NULL),(181,'2026-05-25','2027-05-24','Pending','2026-11-08 09:40:02',NULL,0,NULL,'TGR125052026','0.31',NULL),(182,'2026-10-27','2026-11-01','Approved','2026-11-08 09:40:51',87,0,NULL,'KARUN BAKES',NULL,NULL),(183,'2026-07-01','2028-06-01','Approved','2026-11-08 09:43:45',88,0,NULL,'IODE','50.00',NULL),(184,'2026-07-01','2028-06-01','Pending','2026-11-08 09:46:36',NULL,0,NULL,'lovely',NULL,NULL),(185,'2025-12-01','2027-12-01','Approved','2026-11-08 09:54:14',89,0,NULL,'Dettol',NULL,NULL);
/*!40000 ALTER TABLE `pending_products` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `products`
--

DROP TABLE IF EXISTS `products`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `products` (
  `id` int NOT NULL AUTO_INCREMENT,
  `product_name` varchar(100) DEFAULT NULL,
  `category` varchar(100) DEFAULT NULL,
  `quantity` int DEFAULT NULL,
  `price` float DEFAULT NULL,
  `expiry_date` varchar(20) DEFAULT NULL,
  `supplier` varchar(100) DEFAULT NULL,
  `manufacturing_date` varchar(20) DEFAULT NULL,
  `ingredients` text,
  `qr_code` varchar(255) DEFAULT NULL,
  `net_weight` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_product_name` (`product_name`)
) ENGINE=InnoDB AUTO_INCREMENT=90 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `products`
--

LOCK TABLES `products` WRITE;
/*!40000 ALTER TABLE `products` DISABLE KEYS */;
INSERT INTO `products` VALUES (73,'Biscuit','',20,60,'2026-12-21','abc supplier','2026-08-14','','static/images/qr/product_73.png','60g'),(74,'milkshake','',75,50,'2026-12-15','abc supplier','2026-08-21','','static/images/qr/product_74.png','60g'),(75,'ORGANIC QUINOA',NULL,20,1199,'2024-10-10','Unknown','2023-10-10',NULL,NULL,'500 g'),(76,'mango bites',NULL,5,80,'2027-01-01','Unknown','2026-01-01',NULL,NULL,'40'),(77,'icecream','',100,50,'2026-10-09','abc','2026-10-10','','static/images/qr/product_77.png','40'),(78,'paste',NULL,7,29,'2023-08-09','Unknown','2020-08-10',NULL,NULL,'50g'),(79,'brownie',NULL,7,90,'2030-03-04','Unknown','2024-03-04',NULL,NULL,'30'),(80,'maggie','',10,70,'2026-04-07','abc','2026-02-07','','static/images/qr/product_80.png','50g'),(81,'sneakers',NULL,6,45,'2027-05-24','Unknown','2026-05-25',NULL,NULL,'90'),(83,'choclate',NULL,9,40,'2027-05-24','Unknown','2026-05-25',NULL,NULL,'30'),(87,'Bun',NULL,2,10,'01/11/2026','Unknown','27/10/2026',NULL,NULL,'30'),(88,'IODEX',NULL,-41,50,'06/2028','Unknown','07/2026',NULL,NULL,'14'),(89,'Dettol soap',NULL,21,30,'12/2027','Unknown','12/2025',NULL,NULL,'30');
/*!40000 ALTER TABLE `products` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `sales`
--

DROP TABLE IF EXISTS `sales`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sales` (
  `id` int NOT NULL AUTO_INCREMENT,
  `product_id` int DEFAULT NULL,
  `quantity_sold` int DEFAULT NULL,
  `sale_date` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `sales_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=245 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sales`
--

LOCK TABLES `sales` WRITE;
/*!40000 ALTER TABLE `sales` DISABLE KEYS */;
INSERT INTO `sales` VALUES (239,88,45,'2026-11-10'),(240,74,5,'2026-11-10'),(241,76,4,'2026-11-09'),(242,81,3,'2026-11-09'),(243,89,2,'2026-11-10'),(244,78,2,'2026-11-08');
/*!40000 ALTER TABLE `sales` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `stock_alerts`
--

DROP TABLE IF EXISTS `stock_alerts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `stock_alerts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `product_id` int DEFAULT NULL,
  `alert_type` varchar(100) DEFAULT NULL,
  `message` varchar(255) DEFAULT NULL,
  `alert_date` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `stock_alerts_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=49 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `stock_alerts`
--

LOCK TABLES `stock_alerts` WRITE;
/*!40000 ALTER TABLE `stock_alerts` DISABLE KEYS */;
/*!40000 ALTER TABLE `stock_alerts` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `suppliers`
--

DROP TABLE IF EXISTS `suppliers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `suppliers` (
  `id` int NOT NULL AUTO_INCREMENT,
  `supplier_name` varchar(100) DEFAULT NULL,
  `contact` varchar(20) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `suppliers`
--

LOCK TABLES `suppliers` WRITE;
/*!40000 ALTER TABLE `suppliers` DISABLE KEYS */;
INSERT INTO `suppliers` VALUES (2,'lakshmi','9047285969','laksg@gmail.com');
/*!40000 ALTER TABLE `suppliers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(100) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `password` varchar(255) DEFAULT NULL,
  `role` varchar(20) DEFAULT 'staff',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (13,'admin','admin@gmail.com','subha123','admin'),(14,'staff1','staff@gmail.com','staff456','staff');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-25 11:35:16
