# 接口自动化测试用例

- 被测系统：newbee-mall-api
- 测试地址：http://127.0.0.1:28019
- 测试框架：pytest + requests
- 执行日期：2026-12-13
- 执行结果：14 条用例，12 条通过，2 条预期失败（已确认后端缺陷 BUG-CART-001）

| 用例编号 | 模块 | 用例标题 | 前置条件 | 测试数据 | 操作步骤 | 预期结果 | 类型 | 自动化映射 | 结果 |
|---|---|---|---|---|---|---|---|---|---|
| LOGIN-001 | 登录 | 登录成功（正确账号密码） | 后端服务正常，测试账号已注册 | `loginName=13700002703`，`passwordMd5=e10adc3949ba59abbe56e057f20f883e` | 调用 `POST /api/v1/user/login` | HTTP 200；`resultCode=200`；`message=SUCCESS`；`data` 为 32 位 token | 正向 | `test_login.py::test_login_success` | 通过 |
| LOGIN-002 | 登录 | 密码错误时登录失败 | 后端服务正常，测试账号已注册 | 正确手机号，错误密码 MD5 `00000000000000000000000000000000` | 调用 `POST /api/v1/user/login` | HTTP 200；`resultCode=500`；`message=登录失败！`；`data=null` | 异常 | `test_login.py::test_login_wrong_password` | 通过 |
| CART-001 | 购物车 | 已登录用户查看购物车 | 用户已登录并取得有效 token | 有效 token | 调用 `GET /api/v1/shop-cart` | HTTP 200；`resultCode=200`；`message=SUCCESS`；`data` 为列表 | 正向 | `test_cart.py::test_get_cart` | 通过 |
| CART-002 | 购物车 | 未携带 token 查看购物车 | 后端服务正常 | 不携带 token | 调用 `GET /api/v1/shop-cart` | HTTP 200；`resultCode=416`；`message=未登录！`；`data=null` | 鉴权 | `test_cart.py::test_get_cart_without_token` | 通过 |
| CART-003 | 购物车 | 携带无效 token 查看购物车 | 后端服务正常 | `token=00000000000000000000000000000000` | 调用 `GET /api/v1/shop-cart` | HTTP 200；`resultCode=416`；`message=无效认证！请重新登录！`；`data=null` | 鉴权 | `test_cart.py::test_get_cart_with_invalid_token` | 通过 |
| CART-004 | 购物车 | 添加商品后查询购物车 | 用户已登录，购物车中不存在 `goodsId=10003` | `goodsId=10003`，`goodsCount=1` | 调用 `POST /api/v1/shop-cart`；再调用 `GET /api/v1/shop-cart` | 添加成功；购物车中仅存在 1 条该商品记录，数量为 1 | 正向 | `test_cart.py::test_add_cart_item` | 通过 |
| CART-005 | 购物车 | 删除购物车商品 | 用户已登录，购物车中存在 `goodsId=10003` | `goodsId=10003`，`goodsCount=1`，目标 `cartItemId` | 添加商品并取得 `cartItemId`；调用 `DELETE /api/v1/shop-cart/{cartItemId}`；再次查询购物车 | 删除接口返回成功；再次查询时购物车中不存在该商品 | 正向 | `test_cart.py::test_delete_cart_item` | 通过 |
| CART-006 | 购物车 | 修改购物车商品数量成功 | 用户已登录，购物车中存在数量为 1 的 `goodsId=10003` | `cartItemId`，目标 `goodsCount=3` | 调用 `PUT /api/v1/shop-cart`；再次查询购物车 | 修改成功；目标商品数量由 1 变为 3 | 正向 | `test_cart.py::test_update_cart_item` | 通过 |
| CART-007 | 购物车 | 修改数量超过单个商品上限 | 用户已登录，购物车中存在数量为 1 的 `goodsId=10003` | `cartItemId`，`goodsCount=6` | 调用 `PUT /api/v1/shop-cart`；再次查询购物车 | HTTP 200；`resultCode=500`；`message=超出单个商品的最大购买数量！`；数量仍为 1 | 边界 | `test_cart.py::test_update_cart_item_exceeds_limit` | 通过 |
| CART-008 | 购物车 | 修改商品数量为 0 时应失败 | 用户已登录，购物车中存在数量为 1 的 `goodsId=10003` | `cartItemId`，`goodsCount=0` | 调用 `PUT /api/v1/shop-cart`；再次查询购物车 | HTTP 200；`resultCode=500`；`message=商品数量不能小于 1 ！`；数量仍为 1 | 边界/异常 | `test_cart.py::test_update_cart_item_below_minimum[0]` | XFAIL（BUG-CART-001） |
| CART-009 | 购物车 | 修改商品数量为负数时应失败 | 用户已登录，购物车中存在数量为 1 的 `goodsId=10003` | `cartItemId`，`goodsCount=-1` | 调用 `PUT /api/v1/shop-cart`；再次查询购物车 | HTTP 200；`resultCode=500`；`message=商品数量不能小于 1 ！`；数量仍为 1 | 边界/异常 | `test_cart.py::test_update_cart_item_below_minimum[-1]` | XFAIL（BUG-CART-001） |
| CART-010 | 购物车 | 添加不存在的商品 | 用户已登录 | `goodsId=99999999`，`goodsCount=1` | 调用 `POST /api/v1/shop-cart`；查询购物车 | HTTP 200；`resultCode=500`；`message=商品不存在！`；`data=null`；购物车中不存在该商品 | 异常 | `test_cart.py::test_add_nonexistent_goods` | 通过 |
| ADDR-001 | 地址 | 新增并查询收货地址 | 用户已登录 | 用户姓名、手机号、广东省/深圳市/南山区、唯一详细地址、`defaultFlag=0` | 调用 `POST /api/v1/address`；调用 `GET /api/v1/address`；测试结束后删除地址 | 新增成功；地址列表中存在 1 条对应记录，姓名、手机号及省市区字段与提交数据一致 | 正向 | `test_address.py::test_add_and_get_address` | 通过 |
| ORDER-001 | 订单 | 订单完整生命周期 | 用户已登录，存在可售商品 `goodsId=10004` | 唯一收货地址；`goodsId=10004`，`goodsCount=1`；`cartItemIds=[cartItemId]` | 新增地址 → 添加商品 → 查询购物车获取 `cartItemId` → 调用 `POST /api/v1/saveOrder` → 查询购物车 → 调用 `GET /api/v1/order/{orderNo}` → 调用 `PUT /api/v1/order/{orderNo}/cancel` → 再次查询订单 | 创建订单成功并返回订单号；商品从购物车移除；订单金额与商品信息正确；初始状态为待支付；取消后状态变为 -1（手动关闭） | 正向/业务链路 | `test_order.py::test_order_lifecycle` | 通过 |

## 缺陷说明

- `BUG-CART-001`：修改购物车商品数量为 0 或负数时，接口仍返回成功并写入非法数量。
- 自动化表现：`test_update_cart_item_below_minimum[0]` 和 `test_update_cart_item_below_minimum[-1]` 被标记为 `xfail`。
- 修复后若两条用例通过，pytest 会报告 `XPASS`，届时应移除 `xfail` 标记并更新缺陷状态。