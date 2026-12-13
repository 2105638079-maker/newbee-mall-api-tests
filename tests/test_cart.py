import requests
import pytest
import allure

from config import BASE_URL

@allure.epic("新蜂商城接口自动化")
@allure.feature("购物车管理")
@allure.story("查询购物车")
@allure.title("获取当前用户购物车")
@allure.severity(allure.severity_level.CRITICAL)
def test_get_cart(auth_token):
    response = requests.get(
        f"{BASE_URL}/api/v1/shop-cart",
        headers = {"token":auth_token},
        timeout = 10,
    )

    body = response.json()

    assert response.status_code == 200
    assert body["resultCode"] == 200
    assert body["message"] == "SUCCESS"
    assert isinstance(body["data"], list)

@allure.epic("新蜂商城接口自动化")
@allure.feature("购物车管理")
@allure.story("登录校验")
@allure.title("未登录访问购物车")
@allure.severity(allure.severity_level.CRITICAL)
def test_get_cart_without_token():
    response = requests.get(
        f"{BASE_URL}/api/v1/shop-cart",
        timeout = 10,
    )

    body =response.json()

    assert response.status_code == 200
    assert body["resultCode"] == 416
    assert body["message"] == "未登录！"
    assert body["data"] is None

@allure.epic("新蜂商城接口自动化")
@allure.feature("购物车管理")
@allure.story("登录校验")
@allure.title("使用无效token访问购物车")
@allure.severity(allure.severity_level.CRITICAL)
def test_get_cart_with_invalid_token():
    response = requests.get(
        f"{BASE_URL}/api/v1/shop-cart",
        headers = {"token":"00000000000000000000000000000000"},
        timeout = 10,
    )

    body = response.json()

    assert response.status_code == 200
    assert body["resultCode"] == 416
    assert body["message"] == "无效认证！请重新登录！"
    assert body["data"] is None

def cleanup_cart_item(token, goods_id):
    # 1. 查询购物车
    response = requests.get(
        f"{BASE_URL}/api/v1/shop-cart",
        headers = {"token":token},
        timeout = 10,
    )
    # 2. 遍历 data
    # 3. 找到 item["goodsId"] == goods_id 的购物项
    body = response.json()
    for item in body["data"]:
        if item["goodsId"] == goods_id:
            # 4. 使用 item["cartItemId"] 调用删除接口
            cart_item_id = item['cartItemId']

            requests.delete(
                f"{BASE_URL}/api/v1/shop-cart/{cart_item_id}",
                headers = {"token":token},
                timeout = 10,
            )
    # 5. 如果没有找到，不做任何操作

@allure.epic("新蜂商城接口自动化")
@allure.feature("购物车管理")
@allure.story("添加购物车")
@allure.title("添加商品到购物车")
@allure.severity(allure.severity_level.CRITICAL)
def test_add_cart_item(auth_token):
    goods_id = 10003
    cleanup_cart_item(auth_token, goods_id)

    try:
        add_response = requests.post(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            json={"goodsId": goods_id,
                  "goodsCount": 1,
                  },
            timeout=10,
        )

        add_body = add_response.json()

        assert add_response.status_code == 200
        assert add_body["resultCode"] == 200
        assert add_body["message"] == "SUCCESS"
        assert add_body["data"] is None

        cart_response = requests.get(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            timeout=10, )

        cart_body = cart_response.json()
        assert cart_response.status_code == 200
        assert cart_body["resultCode"] == 200
        assert cart_body["message"] == "SUCCESS"

        items = []

        for item in cart_body["data"]:
            if item["goodsId"] == goods_id:
                items.append(item)

        assert len(items) == 1
        assert items[0]["goodsId"] == goods_id

        assert items[0]["goodsCount"] == 1
    finally:
        cleanup_cart_item(auth_token, goods_id)

@allure.epic("新蜂商城接口自动化")
@allure.feature("购物车管理")
@allure.story("删除购物车")
@allure.title("删除购物车商品")
@allure.severity(allure.severity_level.CRITICAL)
def test_delete_cart_item(auth_token):
    goods_id = 10003
    cleanup_cart_item(auth_token, goods_id)

    try:
        # 1. POST 添加商品
        add_response = requests.post(
            f"{BASE_URL}/api/v1/shop-cart",
        headers={"token": auth_token},
        json={"goodsId": goods_id,
              "goodsCount": 1,},
        timeout = 10,
        )

        add_body = add_response.json()
        assert add_response.status_code == 200
        assert add_body["resultCode"] == 200
        assert add_body["message"] == "SUCCESS"
        assert add_body["data"] is None

        # 2. GET 查询购物车
        cart_response = requests.get(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            timeout=10,
        )

        cart_body = cart_response.json()
        assert cart_response.status_code == 200
        assert cart_body["resultCode"] == 200
        assert cart_body["message"] == "SUCCESS"

        # 3. 找到 goodsId 对应的购物项，取得 cart_item_id
        items = [
            item
            for item in cart_body["data"]
            if item["goodsId"] == goods_id
        ]

        assert len(items) == 1
        cart_item_id = items[0]["cartItemId"]

        # 并断言只找到 1 条
        assert items[0]["goodsCount"] == 1

        # 4. DELETE 删除购物项
        delete_response = requests.delete(
            f"{BASE_URL}/api/v1/shop-cart/{cart_item_id}",
            headers={"token": auth_token},
            timeout=10,
        )
        # 5. 断言删除响应
        delete_body = delete_response.json()

        assert delete_response.status_code == 200
        assert delete_body["resultCode"] == 200
        assert delete_body["message"] == "SUCCESS"
        assert delete_body["data"] is None

        # 6. 再次 GET 查询
        cart_response = requests.get(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            timeout=10,
        )
        cart_body = cart_response.json()
        assert cart_response.status_code == 200
        assert cart_body["resultCode"] == 200
        assert cart_body["message"] == "SUCCESS"


        # 7. 断言购物车中已经没有 goodsId=10003
        remaining_items = [
            item
            for item in cart_body["data"]
            if item["goodsId"] == goods_id
        ]
        assert len(remaining_items) == 0

    finally:
        cleanup_cart_item(auth_token, goods_id)

@allure.epic("新蜂商城接口自动化")
@allure.feature("购物车管理")
@allure.story("修改购物车")
@allure.title("修改购物车商品数量")
@allure.severity(allure.severity_level.CRITICAL)
def test_update_cart_item(auth_token):
    goods_id = 10003
    cleanup_cart_item(auth_token, goods_id)

    try:
        # 1. POST 添加商品
        add_response = requests.post(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            json={"goodsId": goods_id,
                  "goodsCount": 1, },
            timeout=10,
        )

        add_body = add_response.json()
        assert add_response.status_code == 200
        assert add_body["resultCode"] == 200
        assert add_body["message"] == "SUCCESS"
        assert add_body["data"] is None

        # 2. GET 查询购物车
        cart_response = requests.get(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            timeout=10,
        )

        cart_body = cart_response.json()
        assert cart_response.status_code == 200
        assert cart_body["resultCode"] == 200
        assert cart_body["message"] == "SUCCESS"

        items = [
            item
            for item in cart_body["data"]
            if item["goodsId"] == goods_id
        ]

        assert len(items) == 1
        assert items[0]["goodsCount"] == 1
        cart_item_id = items[0]["cartItemId"]

        #TODO 3：PUT 将 goodsCount 修改为 3
        update_response = requests.put(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            json={"cartItemId": cart_item_id,
                  "goodsCount": 3,},
            timeout = 10,
        )

        # TODO 4：验证修改响应
        update_body = update_response.json()
        assert update_response.status_code == 200
        assert update_body["resultCode"] == 200
        assert update_body["message"] == "SUCCESS"
        assert update_body["data"] is None

        # TODO 5：再次 GET 查询
        cart_response = requests.get(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            timeout=10,
        )

        cart_body = cart_response.json()
        assert cart_response.status_code == 200
        assert cart_body["resultCode"] == 200
        assert cart_body["message"] == "SUCCESS"

        # TODO 6：断言目标商品数量为 3
        update_items = [
            item
            for item in cart_body["data"]
            if item["goodsId"] == goods_id
        ]
        assert len(update_items) == 1
        assert update_items[0]["cartItemId"] == cart_item_id
        assert update_items[0]["goodsCount"] == 3

    finally:
        cleanup_cart_item(auth_token, goods_id)

@allure.epic("新蜂商城接口自动化")
@allure.feature("购物车管理")
@allure.story("数量校验")
@allure.title("修改数量超过上限")
@allure.severity(allure.severity_level.CRITICAL)
def test_update_cart_item_exceeds_limit(auth_token):
    goods_id = 10003
    cleanup_cart_item(auth_token, goods_id)

    try:
        # 1. POST 添加商品
        add_response = requests.post(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            json={"goodsId": goods_id,
                  "goodsCount": 1, },
            timeout=10,
        )

        add_body = add_response.json()
        assert add_response.status_code == 200
        assert add_body["resultCode"] == 200
        assert add_body["message"] == "SUCCESS"
        assert add_body["data"] is None

        # 2. GET 查询购物车
        cart_response = requests.get(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            timeout=10,
        )

        cart_body = cart_response.json()
        assert cart_response.status_code == 200
        assert cart_body["resultCode"] == 200
        assert cart_body["message"] == "SUCCESS"

        items = [
            item
            for item in cart_body["data"]
            if item["goodsId"] == goods_id
        ]

        assert len(items) == 1
        assert items[0]["goodsCount"] == 1
        cart_item_id = items[0]["cartItemId"]

        # TODO 3：PUT 将 goodsCount 修改为 6
        update_response = requests.put(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            json={"cartItemId": cart_item_id,
                  "goodsCount": 6, },
            timeout=10,
        )

        # TODO 4：验证修改响应
        update_body = update_response.json()
        assert update_response.status_code == 200
        assert update_body["resultCode"] == 500
        assert update_body["message"] == "超出单个商品的最大购买数量！"
        assert update_body["data"] is None

        # TODO 5：再次 GET 查询
        cart_response = requests.get(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            timeout=10,
        )

        cart_body = cart_response.json()
        assert cart_response.status_code == 200
        assert cart_body["resultCode"] == 200
        assert cart_body["message"] == "SUCCESS"

        # TODO 6：断言目标商品数量为 1
        update_items = [
            item
            for item in cart_body["data"]
            if item["goodsId"] == goods_id
        ]
        assert len(update_items) == 1
        assert update_items[0]["cartItemId"] == cart_item_id
        assert update_items[0]["goodsCount"] == 1

    finally:
        cleanup_cart_item(auth_token, goods_id)

@allure.epic("新蜂商城接口自动化")
@allure.feature("购物车管理")
@allure.story("数量校验")
@allure.title("修改数量低于下限：{goods_count}")
@allure.severity(allure.severity_level.CRITICAL)

@pytest.mark.xfail(
    strict=True,
    reason="BUG-CART-001: 后端未校验购物车商品数量小于 1 的非法值",
)
@pytest.mark.parametrize("goods_count", [0, -1])

def test_update_cart_item_below_minimum(auth_token, goods_count):
    goods_id = 10003
    cleanup_cart_item(auth_token, goods_id)

    try:
        # 1. POST 添加商品
        add_response = requests.post(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            json={"goodsId": goods_id,
                  "goodsCount": 1, },
            timeout=10,
        )

        add_body = add_response.json()
        assert add_response.status_code == 200
        assert add_body["resultCode"] == 200
        assert add_body["message"] == "SUCCESS"
        assert add_body["data"] is None

        # 2. GET 查询购物车
        cart_response = requests.get(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            timeout=10,
        )

        cart_body = cart_response.json()
        assert cart_response.status_code == 200
        assert cart_body["resultCode"] == 200
        assert cart_body["message"] == "SUCCESS"

        items = [
            item
            for item in cart_body["data"]
            if item["goodsId"] == goods_id
        ]

        assert len(items) == 1
        assert items[0]["goodsCount"] == 1
        cart_item_id = items[0]["cartItemId"]

        # 3. 修改数量为参数 goods_count，也就是 0 或 -1
        update_response = requests.put(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            json={
                "cartItemId": cart_item_id,
                "goodsCount": goods_count,
            },
            timeout=10,
        )

        update_body = update_response.json()

        # 4. 按业务规则，0 和 -1 都应该失败
        assert update_response.status_code == 200
        assert update_body["resultCode"] == 500
        assert update_body["message"] == "商品数量不能小于 1 ！"
        assert update_body["data"] is None

        # 5. 修改失败后，查询并确认原数量仍然是 1
        cart_response = requests.get(
            f"{BASE_URL}/api/v1/shop-cart",
            headers={"token": auth_token},
            timeout=10,
        )

        cart_body = cart_response.json()

        items = [
            item
            for item in cart_body["data"]
            if item["goodsId"] == goods_id
        ]

        assert len(items) == 1
        assert items[0]["goodsCount"] == 1


    finally:
        cleanup_cart_item(auth_token, goods_id)

@allure.epic("新蜂商城接口自动化")
@allure.feature("购物车管理")
@allure.story("商品校验")
@allure.title("添加不存在的商品")
@allure.severity(allure.severity_level.CRITICAL)
def test_add_nonexistent_goods(auth_token):
    goods_id = 99999999

    response = requests.post(
        f"{BASE_URL}/api/v1/shop-cart",
        headers={"token": auth_token},
        json={
            "goodsId": goods_id,
            "goodsCount": 1,
        },
        timeout=10,
    )

    body = response.json()

    # TODO 1：断言 HTTP 状态码
    assert response.status_code == 200
    # TODO 2：断言业务状态码 resultCode
    assert body["resultCode"] == 500
    # TODO 3：断言 message
    assert body["message"] == "商品不存在！"
    # TODO 4：断言 data 为空
    assert body["data"] is None

    cart_response = requests.get(
        f"{BASE_URL}/api/v1/shop-cart",
        headers={"token": auth_token},
        timeout=10,
    )

    cart_body = cart_response.json()

    assert cart_response.status_code == 200
    assert cart_body["resultCode"] == 200


    # TODO 5：从购物车 data 中筛选 goodsId=99999999 的商品
    items = [
        item
        for item in cart_body["data"]
        if item["goodsId"] == goods_id
    ]

    # TODO 6：断言筛选结果为空
    assert len(items) == 0




