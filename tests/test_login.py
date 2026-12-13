import requests

import allure

from config import BASE_URL

@allure.epic("新蜂商城接口自动化")
@allure.feature("用户登录")
@allure.story("正确登录")
@allure.title("正确账号密码登录成功")
@allure.severity(allure.severity_level.CRITICAL)
#正确账号密码
def test_login_success():
    with allure.step("准备登录测试数据"):
        payload = {
            "loginName": "13700002703",
            "passwordMd5": "e10adc3949ba59abbe56e057f20f883e",
        }

    with allure.step("调用用户登录接口"):
        response = requests.post(
            f"{BASE_URL}/api/v1/user/login",
            json=payload,
            timeout=10,
        )

    with allure.step("校验登录响应"):
        assert response.status_code == 200

        body = response.json()
        assert body["resultCode"] == 200
        assert body["message"] == "SUCCESS"
        assert isinstance(body["data"], str)
        assert len(body["data"]) == 32

    with allure.step("输出 token 获取结果"):
        print(f"\nLogin token acquired, length={len(body['data'])}")

@allure.epic("新蜂商城接口自动化")
@allure.feature("用户登录")
@allure.story("登录失败")
@allure.title("密码错误时登录失败")
#正确账号+错误密码
def test_login_wrong_password():
    with allure.step("准备错误密码测试数据"):
        payload = {
            "loginName": "13700002703",
            "passwordMd5": "00000000000000000000000000000000",
        }

    with allure.step("调用用户登录接口"):
        response = requests.post(
            f"{BASE_URL}/api/v1/user/login",
            json=payload,
            timeout=10,
        )

    with allure.step("校验登录失败响应"):
        body = response.json()

        assert response.status_code == 200
        assert body["resultCode"] == 500
        assert body["message"] == "登录失败！"
        assert body["data"] is None