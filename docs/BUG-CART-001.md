# BUG-CART-001 修改购物车商品数量为 0 或负数时仍然成功

## 基本信息

- 缺陷编号：BUG-CART-001
- 所属模块：购物车
- 严重程度：高
- 优先级：P1
- 缺陷状态：待修复
- 发现人：马嘉银
- 发现日期：2026-12-12

## 测试环境

- 操作系统：Windows
- 后端地址：http://127.0.0.1:28019
- Python：3.13.3
- pytest：9.2.0
- 数据库：MySQL

## 前置条件

1. 用户已登录并取得有效 token
2. 购物车中存在 goodsId=10003 的商品
3. 该商品当前数量为 1

## 复现步骤

1. 调用 GET /api/v1/shop-cart，取得目标商品的 cartItemId
2. 调用 PUT /api/v1/shop-cart
3. 请求体传入：
    - cartItemId：目标购物项 ID
    - goodsCount：0
4. 再次调用 GET /api/v1/shop-cart，查询商品数量
5. 将 goodsCount 改为 -1，重复上述操作

## 请求示例

PUT /api/v1/shop-cart

请求体：

{
  "cartItemId": 20,
  "goodsCount": -1
}

## 预期结果

1. 接口返回 HTTP 200
2. resultCode=500
3. message="商品数量不能小于 1 ！"
4. data=null
5. 再次查询购物车时，商品数量仍然为 1

## 实际结果

1. 接口返回 HTTP 200
2. resultCode=200
3. message="SUCCESS"
4. data=null
5. 再次查询购物车时，商品数量分别变成 0 和 -1

## 自动化证据

- test_update_cart_item_below_minimum[0]：XFAIL
- test_update_cart_item_below_minimum[-1]：XFAIL
- 当前测试结果：9 passed, 2 xfailed

## 影响范围

1. 非法数量可以写入购物车数据
2. 可能影响订单金额、库存扣减和结算逻辑
3. 存在数据一致性风险

## 修复建议

在修改购物车数量时应同时校验：

- 参数不能为空
- goodsCount 不能小于 1
- goodsCount 不能大于 5

## 回归验证

修复后应验证：

1. goodsCount=0 返回业务失败
2. goodsCount=-1 返回业务失败
3. 接口失败后购物车数量保持不变
4. goodsCount=1 和 goodsCount=5 修改成功
5. goodsCount=6 返回超过上限错误