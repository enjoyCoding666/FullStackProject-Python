-- 初始化产品数据（演示用，可按需执行）
-- 执行方式：mysql -u root -p fullstack_project < sql/003_init_product_data.sql
SET NAMES utf8mb4;

INSERT INTO `product` (`id`, `name`, `remark`, `status`) VALUES
    (1, '笔记本电脑', '14 英寸，16G 内存，办公首选', 1),
    (2, '机械键盘', '茶轴，手感舒适，适合长时间输入', 1),
    (3, '无线鼠标', '轻巧便携，续航长', 0),
    (4, '显示器', '27 英寸，2K 分辨率', 1),
    (5, '桌面音箱', '音质清晰，支持蓝牙连接', 1);
