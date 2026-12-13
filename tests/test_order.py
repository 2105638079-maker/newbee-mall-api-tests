import time
import json

import requests
import allure

from config import BASE_URL


def attach_json(name, data):
    allure.attach(
        json.dumps(data, ensure_ascii=False, indent=2),
        name=name,
        attachment_type=allure.attachment_type.JSON,
    )

def cleanup_cart_item(token, goods_id):
    response = requests.get(
        f"{BASE_URL}/api/v1/shop-cart",
        headers={"token": token},
        timeout=10,
    )
    body = response.json()

    for item in body["data"]:
        if item["goodsId"] == goods_id:
            requests.delete(
                f"{BASE_URL}/api/v1/shop-cart/{item['cartItemId']}",
                headers={"token": token},
                timeout=10,
            )

@allure.epic("新蜂商城接口自动化")
@allure.feature("订单管理")
@allure.story("订单生命周期")
@allure.title("创建、查询并取消订单")
@allure.severity(allure.severity_level.BLOCKER)
def test_order_lifecycle(auth_token):
    unique_suffix = time.time_ns()

    #添加地址
    address_payload = {
        "userName":"订单自动化测试用户",
        "userPhone":"13700002703",
        "provinceName":"广东省",
        "cityName":"深圳市",
        "regionName":"南山区",
        "detailAddress":f"订单自动化地址-{unique_suffix}",
        "defaultFlag":"0",
    }
    address_id = None
    cart_item_id = None

    try:
        with allure.step("1.准备并新增收货地址"):
            # 添加地址
            add_response = requests.post(
                f"{BASE_URL}/api/v1/address",
                json=address_payload,
                headers={"token": auth_token},
                timeout=10,
            )

            add_body = add_response.json()

            attach_json("新增地址-响应结果", add_body)

            assert add_response.status_code == 200
            assert add_body["resultCode"] == 200
            assert add_body["message"] == "SUCCESS"
            assert add_body["data"] is None

            # 查询地址
            list_response = requests.get(
                f"{BASE_URL}/api/v1/address",
                headers={"token": auth_token},
                timeout=10,
            )

            list_body = list_response.json()

            attach_json("查询地址-响应结果", list_body)

            assert list_response.status_code == 200
            assert list_body["resultCode"] == 200
            assert list_body["message"] == "SUCCESS"

            items = [
                item
                for item in list_body["data"]
                if item["detailAddress"] == address_payload["detailAddress"]
            ]

            assert len(items) == 1
            assert items[0]["userName"] == address_payload["userName"]
            assert items[0]["userPhone"] == address_payload["userPhone"]
            assert items[0]["provinceName"] == address_payload["provinceName"]
            assert items[0]["cityName"] == address_payload["cityName"]
            assert items[0]["regionName"] == address_payload["regionName"]

            address_id = items[0]["addressId"]

            assert isinstance(address_id, int)
            assert address_id > 0

        with allure.step("2. 添加商品并确认购物车"):
            # 添加商品
            goods_id = 10004
            cleanup_cart_item(auth_token, goods_id)

            cart_payload = {
                "goodsId": goods_id,
                "goodsCount": 1,
            }

            attach_json("添加购物项-请求参数", cart_payload)

            cart_add_response = requests.post(
                f"{BASE_URL}/api/v1/shop-cart",
                json=cart_payload,
                headers={"token": auth_token},
                timeout=10,
            )

            cart_add_body = cart_add_response.json()

            attach_json("添加购物项-响应结果", cart_add_body)

            assert cart_add_response.status_code == 200
            assert cart_add_body["resultCode"] == 200
            assert cart_add_body["message"] == "SUCCESS"
            assert cart_add_body["data"] is None

            # 查询购物项
            cart_response = requests.get(
                f"{BASE_URL}/api/v1/shop-cart",
                headers={"token": auth_token},
                timeout=10,
            )

            cart_body = cart_response.json()

            attach_json("查询购物车-响应结果", cart_body)

            assert cart_response.status_code == 200
            assert cart_body["resultCode"] == 200
            assert cart_body["message"] == "SUCCESS"
            assert isinstance(cart_body["data"], list)

            # 筛选商品
            cart_items = [
                item
                for item in cart_body["data"]
                if item["goodsId"] == 10004
            ]

            assert len(cart_items) == 1

            expected_goods_count = cart_items[0]["goodsCount"]
            expected_selling_price = cart_items[0]["sellingPrice"]
            expected_total_price = expected_goods_count * expected_selling_price

            cart_item_id = cart_items[0]["cartItemId"]

            assert isinstance(cart_item_id, int)
            assert cart_item_id > 0
        with allure.step("3. 创建订单"):
            # 创建订单

            order_payload = {
                "addressId": address_id,
                "cartItemIds": [cart_item_id],
            }

            attach_json("创建订单-请求参数", order_payload)

            order_response = requests.post(
                f"{BASE_URL}/api/v1/saveOrder",
                json=order_payload,
                headers={"token": auth_token},
                timeout=10,
            )

            order_body = order_response.json()

            attach_json("创建订单-响应结果", order_body)

            assert order_response.status_code == 200
            assert order_body["resultCode"] == 200
            assert order_body["message"] == "SUCCESS"
            assert isinstance(order_body["data"], str)
            assert len(order_body["data"]) > 0

            order_no = order_body["data"]
            print(f"\n创建订单成功：orderNo={order_no}")

        with allure.step("4. 查询订单并校验详情"):
            # 确认购物项已移出购物车
            cart_response = requests.get(
                f"{BASE_URL}/api/v1/shop-cart",
                headers={"token": auth_token},
                timeout=10,
            )

            cart_body = cart_response.json()

            assert cart_response.status_code == 200
            assert cart_body["resultCode"] == 200
            assert cart_body["message"] == "SUCCESS"
            assert isinstance(cart_body["data"], list)

            remaining_items = [
                item
                for item in cart_body["data"]
                if item["cartItemId"] == cart_item_id
            ]

            assert len(remaining_items) == 0


            # 查询订单详情
            detail_response = requests.get(
                f"{BASE_URL}/api/v1/order/{order_no}",
                headers={"token": auth_token},
                timeout=10,
            )
            detail_body = detail_response.json()

            attach_json("查询订单详情-响应结果", detail_body)

            assert detail_response.status_code == 200
            assert detail_body["resultCode"] == 200
            assert detail_body["message"] == "SUCCESS"
            assert isinstance(detail_body["data"], dict)

            detail = detail_body["data"]

            # 验证查询到的订单就是刚刚创建的订单
            assert detail["orderNo"] == order_no
            assert detail["totalPrice"] == expected_total_price
            assert detail["payStatus"] == 0
            assert detail["payType"] == 0
            assert detail["orderStatus"] == 0
            assert detail["orderStatusString"] == "待支付"

            order_items = detail["newBeeMallOrderItemVOS"]

            assert isinstance(order_items, list)
            assert len(order_items) == 1

            item = order_items[0]
            assert isinstance(item, dict)
            # 验证订单中只有一条商品记录
            assert item["goodsId"] == goods_id
            assert item["goodsCount"] == expected_goods_count
            assert item["sellingPrice"] == expected_selling_price

        with allure.step("5. 取消订单并校验状态"):
            # 取消订单
            cancel_response = requests.put(
                f"{BASE_URL}/api/v1/order/{order_no}/cancel",
                headers={"token": auth_token},
                timeout=10,
            )
            cancel_body = cancel_response.json()

            attach_json("取消订单-响应结果", cancel_body)

            assert cancel_response.status_code == 200
            assert cancel_body["resultCode"] == 200
            assert cancel_body["message"] == "SUCCESS"
            assert cancel_body["data"] is None

            # 再次查询订单，确认订单状态变化
            canceled_detail_response = requests.get(
                f"{BASE_URL}/api/v1/order/{order_no}",
                headers={"token": auth_token},
                timeout=10,
            )

            canceled_detail_body = canceled_detail_response.json()

            attach_json("取消后订单详情-响应结果", canceled_detail_body)

            assert canceled_detail_response.status_code == 200
            assert canceled_detail_body["resultCode"] == 200
            assert canceled_detail_body["message"] == "SUCCESS"

            canceled_order = canceled_detail_body["data"]

            assert canceled_order["orderNo"] == order_no
            assert canceled_order["orderStatus"] == -1
            assert canceled_order["orderStatusString"] == "手动关闭"

            with allure.step("6. 验证已取消订单不能再次取消"):
                second_cancel_response = requests.put(
                    f"{BASE_URL}/api/v1/order/{order_no}/cancel",
                    headers={"token": auth_token},
                    timeout=10,
                )

                second_cancel_body = second_cancel_response.json()

                attach_json("重复取消订单-响应结果", second_cancel_body)

                assert second_cancel_response.status_code == 200
                assert second_cancel_body["resultCode"] == 500
                assert second_cancel_body["message"] == "订单状态异常！"
                assert second_cancel_body["data"] is None


    finally:
        with allure.step("7. 清理测试数据"):
            cleanup_cart_item(auth_token, goods_id)

            if address_id is not None:
                requests.delete(
                    f"{BASE_URL}/api/v1/address/{address_id}",
                    headers={"token": auth_token},
                    timeout=10,
                )

@allure.epic("新蜂商城接口自动化")
@allure.feature("订单管理")
@allure.story("创建订单失败场景")
@allure.title("不存在的购物项不能生成订单")
@allure.severity(allure.severity_level.CRITICAL)
def test_create_order_failure_does_not_create_order(auth_token):
    invalid_cart_item_id = 999999999

    with allure.step("1. 记录创建订单前的订单总数"):
        before_response = requests.get(
            f"{BASE_URL}/api/v1/order",
            headers={"token": auth_token},
            timeout=10,
        )
        before_body = before_response.json()

        attach_json("失败场景-创建前订单列表", before_body)

        assert before_response.status_code == 200
        assert before_body["resultCode"] == 200
        assert before_body["message"] == "SUCCESS"

        before_total = before_body["data"]["totalCount"]
        assert isinstance(before_total, int)

    with allure.step("2. 使用不存在的购物项创建订单"):
        failure_payload = {
            "addressId": 999999999,
            "cartItemIds": [invalid_cart_item_id],
        }

        attach_json("失败场景-创建订单请求参数", failure_payload)

        order_response = requests.post(
            f"{BASE_URL}/api/v1/saveOrder",
            headers={"token": auth_token},
            json=failure_payload,
            timeout=10,
        )
        order_body = order_response.json()

        attach_json("失败场景-创建订单响应结果", order_body)

        assert order_response.status_code == 200
        assert order_body["resultCode"] == 500
        assert order_body["message"] == "购物项不能为空"
        assert order_body["data"] is None

    with allure.step("3. 校验订单数量没有增加"):
        after_response = requests.get(
            f"{BASE_URL}/api/v1/order",
            headers={"token": auth_token},
            timeout=10,
        )
        after_body = after_response.json()

        attach_json("失败场景-创建后订单列表", after_body)

        assert after_response.status_code == 200
        assert after_body["resultCode"] == 200
        assert after_body["message"] == "SUCCESS"

        after_total = after_body["data"]["totalCount"]
        assert after_total == before_total





