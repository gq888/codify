-- MySQL dump 10.13  Distrib 8.0.43, for macos15 (x86_64)
--
-- Host: localhost    Database: admin_system
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `roles`
--

DROP TABLE IF EXISTS `roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `roles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `permissions` json DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  KEY `idx_name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=163 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `roles`
--

LOCK TABLES `roles` WRITE;
/*!40000 ALTER TABLE `roles` DISABLE KEYS */;
INSERT INTO `roles` VALUES (1,'admin','系统管理员','{\"chat_access\": true, \"manage_users\": true, \"manage_system\": true}','2025-11-14 06:24:42'),(2,'user','普通用户','{\"chat_access\": true, \"manage_profile\": true}','2025-11-14 06:24:42'),(3,'guest','访客','{\"read_only\": true, \"chat_access\": false}','2025-11-14 06:24:42');
/*!40000 ALTER TABLE `roles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_roles`
--

DROP TABLE IF EXISTS `user_roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_roles` (
  `user_id` int NOT NULL,
  `role_id` int NOT NULL,
  `assigned_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`user_id`,`role_id`),
  KEY `role_id` (`role_id`),
  CONSTRAINT `user_roles_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `user_roles_ibfk_2` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_roles`
--

LOCK TABLES `user_roles` WRITE;
/*!40000 ALTER TABLE `user_roles` DISABLE KEYS */;
/*!40000 ALTER TABLE `user_roles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `hashed_password` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `full_name` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `role` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT 'user',
  `disabled` tinyint(1) DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `last_login` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`),
  KEY `idx_username` (`username`),
  KEY `idx_email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'admin','admin@admin.com','$2b$12$35NSbmogKhxQR0joJ4ccbui1QWsNZB5tA.ncT2aJy.qylJGY8rUeS','系统管理员','admin',0,'2025-11-14 06:27:24','2025-12-14 03:45:29','2025-12-14 03:45:29'),(2,'testuser','updated@example.comsdf','$2b$12$Hn2hdEMwCLXlVGBU4sMlYuXoQIhQ9jNkFqbr2Twd8iE83L25.gsdG','更新的用户','user',1,'2025-11-14 06:27:47','2025-11-14 10:45:50',NULL),(3,'afd','dfsdf@22.com','$2b$12$i183y348RGwMHh0stMy2uOI5U89lbzZAOh9QCBt4aN8LBTHbC4s1.','sdfas','admin',0,'2025-11-14 10:41:39','2025-11-14 12:40:51',NULL),(4,'admin2','admin2@qq.com','$2b$12$GEQykPS1tEikDdr5v3k6R.IrLOSTuvjBVomZmltaSfuyua.1vYABG','admin','admin',0,'2025-11-14 12:40:12','2025-11-14 12:40:12',NULL),(5,'aaaa','updated_aaaa@example.com','$2b$12$B3OKOpkhvFgua0tkW1oLNex4TNKV86C/cqrgnv0pqR5mwxGuwur8S','aaaa','admin',0,'2025-11-14 12:46:00','2025-11-14 13:01:43',NULL),(6,'vbbb','bbbb@b.bb','$2b$12$Yq1dwGppxQ3lEQ6rSldHHeb8o.VQJ/PQTY3XfQicNIyycNax9CU3.','bbbb','user',0,'2025-11-14 12:46:31','2025-11-14 12:46:31',NULL),(7,'cccc','c@c.cc','$2b$12$Wjob5AzYTpdQpPAXFBDub.TKfA5vvKK0RmoJKHIOpLeBCl3zovyMi','cccc','user',1,'2025-11-14 12:46:49','2025-11-14 13:02:08',NULL),(8,'dddd','d@dd.dd','$2b$12$j3VCpLwpfHadXTzGdgi5g.O72LOzeHaLvZOO60K5j91ZtfgET.iue','dddd','user',1,'2025-11-14 12:47:06','2025-11-14 13:02:08',NULL),(9,'eee','ee@ee.ee','$2b$12$L.DvBYKHOzKJab94dJFs2OZmjOQMhyV857CV8WlUobfZ/lWzJhaRK','eee','user',1,'2025-11-14 12:47:24','2025-11-14 13:01:51',NULL),(10,'ffff','ff@fff.ff','$2b$12$/gB7fOQq2JrPhhTn/QEase2uaPFRUwZ/Ffrf6DTavfR7hzPP67wlu','fff','user',1,'2025-11-14 12:47:48','2025-11-14 16:06:49',NULL),(11,'ggg','gg@gg.gg','$2b$12$RQDoiE0nRvntUunueMnBoezxAnySBnn/yIySh8uGu8ofDTABCAYPO','gg','user',1,'2025-11-14 12:48:04','2025-11-14 16:07:36',NULL),(12,'testuser_new','updated_test@example.com','$2b$12$WleP05Gobl8pMEgYbCa3z.vISQ3EGq3zR.f8ugFs8zEs/3Q3tce.q','更新后的测试用户','user',1,'2025-11-14 15:43:41','2025-11-14 15:44:21',NULL),(13,'sdfa','asdfa@aadf.asdf','$2b$12$/LA8W8HcBb8oIY4RptE3..Cz/3gvgfXpt24ufrqG.3leoikXlUt/a','sadf1','user',1,'2025-11-15 01:48:27','2025-11-15 01:54:26',NULL),(14,'asdfasdf','aa@a.com','$2b$12$1j5qUXy3tgSbGbAfQ4UsKOxiJPkzLLqnb.3W9jlfPFkj4JDZJBv86','asdf','user',0,'2025-11-15 02:02:05','2025-11-15 02:02:05',NULL),(15,'testuser_1','test1@example.com','$2b$12$RpGrK5MTrqv9FvzRqpndQuJmInJ8Q9m0m.1stIlhde8KzLWUjYi.G','测试用户1','user',1,'2025-11-15 03:54:02','2025-11-15 03:54:05',NULL),(16,'testuser_2','test2@example.com','$2b$12$YdIix/FUUc0HCyD/VXXkRehGfIdSGuYcBgWJaxDPrakJ6d18Nkiua','测试用户2','user',1,'2025-11-15 03:54:03','2025-11-15 03:54:05',NULL),(17,'testuser_3','test3@example.com','$2b$12$WYJ26fPCNHb7dnCtb7vkX.SuW2ITusQEFS4C.jCZhaRucxwUD/v5G','测试用户3','user',1,'2025-11-15 03:54:04','2025-11-15 03:54:06',NULL),(18,'edit_test_user','updated_email@example.com','$2b$12$YjrxuKJNnz/VtdKpz4Qq2e8PPRU6MvHCJEmKnQmBOptAV4LY6G23u','修改后的姓名','admin',0,'2025-11-15 03:54:36','2025-11-15 03:54:37',NULL);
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

-- Dump completed on 2025-12-14 13:49:16
