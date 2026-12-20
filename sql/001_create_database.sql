-- 创建数据库（已存在则跳过）
-- 执行方式：mysql -u root -p < sql/001_create_database.sql
--
-- 脚本文件是 UTF-8 编码，而 Windows 下 mysql 客户端的默认字符集通常是 gbk，
-- 所以每个脚本开头都用 SET NAMES 声明字符集，否则中文会被写成乱码
SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS `fullstack_project`
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;
