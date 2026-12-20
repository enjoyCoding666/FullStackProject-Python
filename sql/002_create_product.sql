-- 产品表（与 app/models/product.py 中的 Product 模型保持一致，修改任意一方都要同步另一方）
-- 执行方式：mysql -u root -p fullstack_project < sql/002_create_product.sql
SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS `product` (
    `id`          BIGINT UNSIGNED  NOT NULL AUTO_INCREMENT COMMENT '主键 ID',
    `name`        VARCHAR(64)      NOT NULL COMMENT '产品名称',
    `remark`      VARCHAR(255)     NOT NULL DEFAULT '' COMMENT '备注',
    `status`      TINYINT UNSIGNED NOT NULL DEFAULT 1 COMMENT '状态：1-启用，0-禁用',
    `create_time` DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_name` (`name`)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_general_ci
  COMMENT = '产品表';
