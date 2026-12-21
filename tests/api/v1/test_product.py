"""产品管理接口测试。"""

from unittest.mock import ANY

from httpx import AsyncClient

PRODUCTS = "/api/v1/products"


# ---------- 列表 ----------


async def test_list_products_returns_first_page(client: AsyncClient) -> None:
    response = await client.get(PRODUCTS)

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 5
    assert body["page"] == 1
    assert body["size"] == 10
    assert [item["id"] for item in body["items"]] == [1, 2, 3, 4, 5]


async def test_list_products_pagination(client: AsyncClient) -> None:
    response = await client.get(PRODUCTS, params={"page": 2, "size": 2})

    assert response.status_code == 200
    body = response.json()
    assert [item["id"] for item in body["items"]] == [3, 4]
    assert body["total"] == 5
    assert (body["page"], body["size"]) == (2, 2)


async def test_list_products_filter_by_status(client: AsyncClient) -> None:
    response = await client.get(PRODUCTS, params={"status": 0})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["name"] == "无线鼠标"


async def test_list_products_filter_by_keyword(client: AsyncClient) -> None:
    response = await client.get(PRODUCTS, params={"keyword": "键盘"})

    assert response.status_code == 200
    assert [item["name"] for item in response.json()["items"]] == ["机械键盘"]


async def test_list_products_keyword_is_matched_literally(client: AsyncClient) -> None:
    """用户输入的 % 不应当被当作通配符。"""
    response = await client.get(PRODUCTS, params={"keyword": "%"})

    assert response.status_code == 200
    assert response.json()["total"] == 0


async def test_list_products_filter_by_remark(client: AsyncClient) -> None:
    response = await client.get(PRODUCTS, params={"remark": "蓝牙"})

    assert response.status_code == 200
    assert [item["name"] for item in response.json()["items"]] == ["桌面音箱"]


async def test_list_products_filter_by_name_and_remark(client: AsyncClient) -> None:
    """名称和备注同时筛选时，两个条件需要同时满足。"""
    response = await client.get(PRODUCTS, params={"keyword": "鼠标", "remark": "蓝牙"})

    assert response.status_code == 200
    assert response.json()["total"] == 0


async def test_list_products_remark_is_matched_literally(client: AsyncClient) -> None:
    """用户输入的 % 不应当被当作通配符。"""
    response = await client.get(PRODUCTS, params={"remark": "%"})

    assert response.status_code == 200
    assert response.json()["total"] == 0


async def test_list_products_rejects_invalid_page(client: AsyncClient) -> None:
    response = await client.get(PRODUCTS, params={"page": 0})

    assert response.status_code == 422
    body = response.json()
    assert body["code"] == 422
    assert body["data"][0]["field"] == "query.page"


# ---------- 详情 ----------


async def test_get_product(client: AsyncClient) -> None:
    response = await client.get(f"{PRODUCTS}/2")

    assert response.status_code == 200
    assert response.json() == {
        "id": 2,
        "name": "机械键盘",
        "remark": "茶轴，手感舒适，适合长时间输入",
        "status": 1,
        "create_time": ANY,
        "update_time": ANY,
    }


async def test_get_product_not_found(client: AsyncClient) -> None:
    response = await client.get(f"{PRODUCTS}/999")

    assert response.status_code == 404
    assert response.json() == {"code": 404, "message": "产品不存在：id=999", "data": None}


async def test_get_product_rejects_invalid_id(client: AsyncClient) -> None:
    response = await client.get(f"{PRODUCTS}/0")

    assert response.status_code == 422


# ---------- 新增 ----------


async def test_create_product(client: AsyncClient) -> None:
    payload = {"name": "升降桌", "remark": "电动升降", "status": 1}

    response = await client.post(PRODUCTS, json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 6
    assert {key: body[key] for key in payload} == payload
    # 数据确实已经落库
    detail = await client.get(f"{PRODUCTS}/{body['id']}")
    assert detail.status_code == 200


async def test_create_product_uses_default_values(client: AsyncClient) -> None:
    """remark、status 没传时使用默认值：空字符串、启用。"""
    response = await client.post(PRODUCTS, json={"name": "升降桌"})

    assert response.status_code == 201
    body = response.json()
    assert body["remark"] == ""
    assert body["status"] == 1


async def test_create_product_strips_name(client: AsyncClient) -> None:
    response = await client.post(PRODUCTS, json={"name": "  升降桌  "})

    assert response.status_code == 201
    assert response.json()["name"] == "升降桌"


async def test_create_product_duplicate_name(client: AsyncClient) -> None:
    response = await client.post(PRODUCTS, json={"name": "机械键盘"})

    assert response.status_code == 409
    assert response.json() == {"code": 409, "message": "产品名称已存在：机械键盘", "data": None}


async def test_create_product_blank_name(client: AsyncClient) -> None:
    response = await client.post(PRODUCTS, json={"name": "   "})

    assert response.status_code == 422


async def test_create_product_invalid_status(client: AsyncClient) -> None:
    response = await client.post(PRODUCTS, json={"name": "升降桌", "status": 2})

    assert response.status_code == 422


# ---------- 更新 ----------


async def test_update_product_partially(client: AsyncClient) -> None:
    """只传 status 时，其它字段保持不变。"""
    response = await client.put(f"{PRODUCTS}/3", json={"status": 1})

    assert response.status_code == 200
    assert response.json() == {
        "id": 3,
        "name": "无线鼠标",
        "remark": "轻巧便携，续航长",
        "status": 1,
        "create_time": ANY,
        "update_time": ANY,
    }


async def test_update_product_all_fields(client: AsyncClient) -> None:
    payload = {"name": "无线鼠标 Pro", "remark": "支持蓝牙", "status": 0}

    response = await client.put(f"{PRODUCTS}/3", json=payload)

    assert response.status_code == 200
    assert {key: response.json()[key] for key in payload} == payload


async def test_update_product_to_occupied_name(client: AsyncClient) -> None:
    response = await client.put(f"{PRODUCTS}/3", json={"name": "机械键盘"})

    assert response.status_code == 409
    assert response.json()["message"] == "产品名称已存在：机械键盘"


async def test_update_product_with_unchanged_name(client: AsyncClient) -> None:
    """名称没有变化时不应当被判为重复。"""
    response = await client.put(f"{PRODUCTS}/3", json={"name": "无线鼠标", "status": 1})

    assert response.status_code == 200


async def test_update_product_not_found(client: AsyncClient) -> None:
    response = await client.put(f"{PRODUCTS}/999", json={"status": 1})

    assert response.status_code == 404


# ---------- 删除 ----------


async def test_delete_product(client: AsyncClient) -> None:
    response = await client.delete(f"{PRODUCTS}/3")

    assert response.status_code == 204
    assert response.content == b""
    assert (await client.get(f"{PRODUCTS}/3")).status_code == 404


async def test_delete_product_not_found(client: AsyncClient) -> None:
    response = await client.delete(f"{PRODUCTS}/999")

    assert response.status_code == 404
