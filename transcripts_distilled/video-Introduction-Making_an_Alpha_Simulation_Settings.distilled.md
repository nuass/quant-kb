# video Introduction Making_an_Alpha_Simulation_Settings

> 来源: transcripts/video-Introduction-Making_an_Alpha_Simulation_Settings.md

## 要点

- 本视频展示平台模拟设置的使用方法及其对 Alpha 结果的影响，现模拟设置更简单，“Lookback days”自动填充，“Max stock weight” 更名为 “Truncation”。
- 为 Alpha 设置模拟环境，首先要确定交易金融工具的区域和范围。
- 交易股票的流动性是关键因素，高流动性范围如 top 500 或 top 200 虽有挑战但因交易成本低更有价值。
- Alpha 所用数据的时间设置即 “Delay”，可设为使用昨日价格（Delay - 1）或截至当日所选时间的今日价格（Delay - 0）。
- “Decay” 是对过去指定天数的 Alpha 值进行加权求和，有助于消除重大波动或异常值。
- 开发多空中性 Alpha 时，“Neutralization” 很重要，可在选定组（如市场交易所或行业）内进行中性化。
- “Truncation” 可确保不过多资金分配到少数股票，使 Alpha 多元化，建议设置值为 0.1 或更低。
- 模拟持续时间用于选择回测 Alpha 想法的时长，建议至少使用五年窗口。
- “Lookback days” 需设置为大于或等于 Alpha 回溯的天数。

## QA

### Q: 平台上模拟设置有哪些更新？
A: 现在模拟设置比以往更简单，平台会自动处理 “Lookback days” 指标并自动填充值，“Max stock weight” 已更名为 “Truncation”。

### Q: 为 Alpha 设置模拟环境的第一步是什么？
A: 第一步是确定要交易的金融工具的区域和范围，例如决定交易美国股票后，再选择交易多少只流动性最强的股票。

### Q: 交易股票的流动性有什么影响？
A: 流动性是关键因素，高流动性范围如 top 500 或 top 200 较难开发 Alpha，因为信息吸收快，但此类 Alpha 因交易成本低更有价值。

### Q: 模拟设置中的 “Delay” 是什么？
A: “Delay” 指 Alpha 所用数据的时间设置，“Delay - 1” 使用昨日价格，“Delay - 0” 使用截至当日所选时间的今日价格。

### Q: “Decay” 设置有什么作用？
A: “Decay” 对过去指定天数的 Alpha 值进行加权求和，能帮助消除 Alpha 值的重大波动或异常值，可降低 Alpha 换手率。

### Q: 开发多空中性 Alpha 时 “Neutralization” 如何使用？
A: 开发多空中性 Alpha 时，需在模拟设置中选择要对 Alpha 进行中性化的组，如市场交易所或行业，也可在表达式框中用 “IndNeut” 运算符自定义组。

### Q: “Truncation” 设置的作用和建议值是多少？
A: “Truncation” 可确保不过多资金分配到少数股票，使 Alpha 多元化，建议设置值为 0.1 或更低，即控制单只股票的风险敞口在 10% 以内。

### Q: 模拟持续时间有什么建议？
A: 模拟持续时间用于回测 Alpha 想法，建议使用至少五年的窗口进行模拟。

### Q: “Lookback days” 如何设置？
A: “Lookback days” 必须设置为大于或等于 Alpha 回溯的天数，因为 Alpha 通常需用过去信息生成当前持仓。
