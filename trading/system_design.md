# 系统设计

这个选股 agent 采用三层结构。

## 1. 常驻上下文层

这层文件是“长期稳定、不依赖实时数据”的内容。

- `knowledge.md`：投资理念
- `claude.md`：AI 行为准则

职责：
- 固化判断标准
- 避免每次分析都重建规则
- 保证输出风格稳定

## 2. 宏观层

这层只负责维护市场状态快照，不直接产生成交信号。

- `macro/thermometer.md`：宏观判断框架
- `macro/data.md`：脚本自动更新的宏观快照
- `macro_data.py`：最轻量的数据更新脚本

职责：
- 定期抓取极少量宏观指标
- 输出“风险偏好/流动性环境”的当前状态
- 只做状态判断，不直接给买卖建议

建议最小数据集：
- VIX
- 美债收益率或利差
- DXY
- P/C ratio
- 重大风险事件状态

## 3. 个股层

每个标的一个独立文件夹。

示例：
- `holdings/AAPL/index.md`
- `holdings/AAPL/data.md`
- `holdings/AAPL/fetch_data.py`

职责：
- `index.md`：人工维护的静态投资档案
- `data.md`：脚本自动更新的实时/准实时快照
- `fetch_data.py`：最轻量的数据抓取脚本

推荐最小数据集：
- 最新价格
- 日内涨跌
- 近 5 日简单趋势
- 最近一次公告/新闻时间
- 一个简化的状态标签

## 4. 决策层

`agent.py` 负责把上下文、宏观层、个股层拼起来。

它不做复杂交易执行，只做：
- 读取静态规则
- 拉取宏观快照
- 拉取每个标的快照
- 生成一份简短的统一结果

## 5. 数据流

```mermaid
flowchart TD
    A[knowledge.md] --> D[agent.py]
    B[claude.md] --> D
    C[macro/thermometer.md] --> E[macro_data.py]
    E --> F[macro/data.md]
    G[holdings/AAPL/index.md] --> H[fetch_data.py]
    H --> I[holdings/AAPL/data.md]
    F --> D
    I --> D
    D --> J[run_once 输出]
```

## 6. 设计原则

- `index.md` 只写思考，不写实时数字
- `data.md` 只写脚本生成的事实快照，不写主观推理
- `macro` 只管大环境，不管单票买卖
- `stock` 只管单票，不混入宏观结论
- 先做最轻量更新，再逐步接更完整的数据源

