import time

import requests
import allure

from config import BASE_URL

@allure.epic("新蜂商城接口自动化")
@allure.feature("收货地址管理")
@allure.story("地址增查")
@allure.title("新增并查询收货地址")
@allure.severity(allure.severity_level.CRITICAL)
def test_add_and_get_address(auth_token):
    unique_suffix = time.time_ns()
    payload = {
        "userName": "自动化测试用户",
        "userPhone": "13700002703",
        "provinceName": "广东省",
        "cityName": "深圳市",
        "regionName": "南山区",
        "detailAddress": f"科技园自动化测试路-{unique_suffix}",
        "defaultFlag": "0",
    }
    address_id = None

    try:
        add_response = requests.post(
            f"{BASE_URL}/api/v1/address",
            headers={"token": auth_token},
            json=payload,
            timeout=10,
        )

        add_body = add_response.json()

        assert add_response.status_code == 200
        assert add_body["resultCode"] == 200
        assert add_body["message"] == "SUCCESS"
        assert add_body["data"] is None

        list_response = requests.get(
            f"{BASE_URL}/api/v1/address",
            headers={"token": auth_token},
            timeout=10,
        )

        list_body = list_response.json()

        assert list_response.status_code == 200
        assert list_body["resultCode"] == 200

        items = [
            item
            for item in list_body["data"]
            if item["detailAddress"] == payload["detailAddress"]
        ]

        assert len(items) == 1
        assert items[0]["userName"] == payload["userName"]
        assert items[0]["userPhone"] == payload["userPhone"]
        assert items[0]["provinceName"] == payload["provinceName"]
        assert items[0]["cityName"] == payload["cityName"]
        assert items[0]["regionName"] == payload["regionName"]
        address_id = items[0]["addressId"]

    finally:
        if address_id is not None:
            delete_response = requests.delete(
                f"{BASE_URL}/api/v1/address/{address_id}",
                headers={"token": auth_token},
                timeout=10,
            )
            delete_body = delete_response.json()
            assert delete_response.status_code == 200
            assert delete_body["resultCode"] == 200
            assert delete_body["message"] == "SUCCESS"
            assert delete_body["data"] is None
