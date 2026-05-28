# Polygon 接入说明

这个仓库当前使用 Polygon 的最轻量接入方式。

## 依赖的两个接口

- `GET /v3/reference/tickers/{ticker}`: 读取个股基础信息
- `GET /v2/aggs/ticker/{stocksTicker}/prev`: 读取上一交易日 OHLCV

这两个接口适合免费档或轻量跟踪场景。

## 环境变量

运行前设置：

```bash
export POLYGON_API_KEY="your_key_here"
```

## 当前策略

- 只做每日级别的最轻量更新
- 不依赖实时 snapshot
- 不依赖 WebSocket
- 不做复杂重试和分页

## 下一步

- 接入更多股票
- 加缓存
- 接入更完整的宏观指标

