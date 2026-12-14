# 新蜂商城 API 自动化测试

[![API Tests](https://github.com/2105638079-maker/newbee-mall-api-tests/actions/workflows/api-tests.yml/badge.svg)](https://github.com/2105638079-maker/newbee-mall-api-tests/actions/workflows/api-tests.yml)

## 项目简介

基于 Python + pytest + requests 对新蜂商城后端接口进行自动化测试，
覆盖登录、购物车、收货地址和订单生命周期等核心业务流程。

## 技术栈

- Python
- pytest
- requests
- Allure Report
- Postman
- Git
- MySQL
- Linux

## 测试范围

- 用户登录
- 购物车查询、添加、修改、删除
- 收货地址新增、查询、删除
- 订单创建、查询、取消
- 未登录和无效 token 鉴权校验
- 商品不存在、数量上下限等异常场景

## 持续集成

GitHub Actions 会自动完成数据库初始化、后端构建与启动、pytest 测试以及 Allure 报告上传。最近一次 CI 运行已通过。

[![GitHub Actions 测试流水线](docs/images/github-actions-success.png)](https://github.com/2105638079-maker/newbee-mall-api-tests/actions/runs/49187625800)

## 项目结构

```text
tests/
├── conftest.py
├── test_login.py
├── test_cart.py
├── test_address.py
└── test_order.py

docs/
├── TEST-CASES.md
└── BUG-CART-001.md
```

## 运行环境

- Python 3.14+
- pytest 9.2.0
- requests 2.34.2
- allure-pytest 2.16.2

## 安装依赖

```powershell
python -m pip install -r requirements.txt
```

## 运行测试

运行全部接口测试：

```powershell
python -m pytest -v
```

只运行购物车测试：

```powershell
python -m pytest tests/test_cart.py -v
```

## 生成 Allure 报告

先生成原始测试结果：

```powershell
python -m pytest `
  --alluredir=allure-results `
  --clean-alluredir
```

如果已经安装并配置 Allure CLI：

```powershell
allure generate allure-results -o allure-report --clean
allure open allure-report
```

如果使用项目本地的 Allure CLI：

```powershell
.\.tools\allure-2.46.2\bin\allure.bat generate `
  allure-results `
  -o allure-report `
  --clean
```

## 测试结果

当前项目共包含 15 条测试用例：

- 13 passed
- 2 xfailed

其中 2 条 `xfailed` 用例用于验证购物车商品数量小于 1 的非法场景。后端目前未正确校验该场景，已记录为缺陷：

```text
docs/BUG-CART-001.md
```

## 项目亮点

- 使用 pytest fixture 统一获取登录 token
- 对 HTTP 状态码、业务状态码、message 和响应数据做多层断言
- 使用 `try/finally` 清理购物车和地址数据，降低用例之间的数据污染
- 使用参数化覆盖购物车数量 0 和 -1 的异常场景
- 使用 `xfail` 区分“预期缺陷”和普通测试失败
- 使用 Allure Epic、Feature、Story、Title 和 Step 组织测试报告
- 覆盖登录、购物车、地址和订单完整生命周期

## Allure 报告截图

### 测试总览

![Allure 测试总览](docs/images/allure-overview.png)

### 订单生命周期步骤

![订单生命周期步骤](docs/images/order-steps.png)