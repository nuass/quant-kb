# BRAIN Consultant 基础能力测试复习大全

基于《零基础学量化》四节课完整转写稿整理，涵盖所有关键概念、定义、数字阈值与平台规则。

---

## 一、Alpha 核心概念

### 1.1 Alpha 的定义
- **Alpha** 是 BRAIN 平台自定义的术语（≠ 金融学传统 Alpha），指一个**数学公式/数学模型**，每天计算出一个值，对股票未来回报具有预测性。
- Alpha 的本质 = **Operator（运算符） + Data（数据字段）+ 参数** 的组合。
- 每天根据 Alpha 值，经过 Neutralization → Normalization，最终算出**权重（Weight）**，决定每只股票投多少钱。

### 1.2 两大 Idea 类型
| 类型 | 中文 | 含义 |
|---|---|---|
| **Momentum** | 动量 | 越高越好，好的越好（如资产负债率越高涨得越好） |
| **Reversal** | 反转/均值回归 | 越高越差，物极必反（如过去涨太多明天该跌了） |

### 1.3 两种计算维度
- **Cross-sectional（横截面）**：A 公司与 B 公司、C 公司之间横向比较（如 rank、group_rank）。
- **Time Series（时间序列）**：自己跟自己比，现在跟过去比（如 ts_rank、ts_mean、ts_delta）。

---

## 二、平台设置（Settings）详解

| 设置项 | 含义与考点 |
|---|---|
| **Region** | 回测区域（如 USA、China）。不同区域可用的 Data Field 不同，回测速度也可能不同。 |
| **Universe** | 股票池（如 TOP3000、TOP2000）。表示在多少只股票中选股。 |
| **Delay（DK）** | **Decay** 的简写，持仓衰减/线性加权平均天数。DK=0 表示不启用。DK=n 时，今日权重按公式加权过去 n 天的仓位。 |
| **Neutralization** | 中性化。用户阶段主要是**市值中性化（多空金额平衡）**。选项：None / Market / Sector / Industry / Sub-industry 等。 |
| **Truncation** | 截断，限制极端权重 |
| **Pasteurization** | 巴氏杀菌，处理异常值 |

### DK（Decay）计算公式
- 分母 = n + (n-1) + ... + 1 = n(n+1)/2
- 今天（x_day）的权重系数 = n / 分母
- 昨天（x_day-1）的权重系数 = (n-1) / 分母，以此类推。
- **关键原则**：若 Alpha 中用了 `ts_xxx(..., 10)`，DK 不宜超过 10，否则会引入额外信息，造成"词不达意"。

### Neutralization 计算步骤
1. 在指定分组（market/sector/industry）内计算 Alpha 值的**均值**。
2. 每个股票的 Alpha 值减去该组均值 → 得到有正有负的序列，且**组内求和为 0**。
3. 取绝对值后归一化为权重 → 正数部分合计为 +0.5，负数部分合计为 -0.5，实现**金额上的多空平衡**。

---

## 三、关键指标与术语

| 指标 | 定义 | 阈值/考点 |
|---|---|---|
| **Returns** | 年化收益率 | 过去 5 年（用户）/ 10 年（顾问）回测的平均每年收益 |
| **Sharpe** | 夏普比率 = 每日收益均值 / 每日收益标准差。衡量赚钱稳不稳。 | 参考值：**>1.25** 或 **>1.62**（不同 region/universe 可能不同） |
| **Fitness** | 稳健性指标，类似夏普 | 需 **>1** 才能通过 |
| **Turnover** | 换手率，交易频繁程度 | 越低代表交易频率越低 |
| **Long Count** | 平均每日做多的股票数量（Alpha 值为正的股票数） | 若未做 Neutralization，Long Count 可能接近 Universe 总数 |
| **Short Count** | 平均每日做空的股票数量（Alpha 值为负的股票数） | 若未做 Neutralization，可能为 0 |
| **Coverage** | 数据覆盖度，即该数据字段覆盖了多少只股票 | TOP3000 下 close 的 coverage 约在 3000 左右波动 |
| **Self-correlation** | 与自己历史 Alpha 的盈亏相关性 | 成为顾问后必须 check，用户阶段只检查自己 |

### 样本内 vs 样本外
- **IS（In-Sample）**：样本内，即回测可见的历史数据（用户目前看到约 5 年，2017-2022）。
- **OS（Out-of-Sample）**：样本外，2022 年之后的数据。
- **好 Alpha 的黄金标准**：**OS 表现 ≈ IS 表现**，偏离越小越好（一致性 Consistency）。

---

## 四、FASTEXPR / Operator 大全

### 4.1 横截面运算符（Cross-sectional）
| Operator | 功能 |
|---|---|
| **rank(x)** | 将数据映射到 [0,1]，最小值为 0，最大值为 1，等距分布。消除极端值影响，保留相对排位。 |
| **group_rank(x, group)** | 在指定分组内做 rank |
| **group_zscore(x, group)** | 在组内计算 Z-score（标准化） |
| **group_neutralize(x, group)** | 在组内做中性化（减均值） |
| **sign(x)** | 取符号（正/负） |
| **scale(x)** | 归一化 |

### 4.2 时间序列运算符（Time Series）
| Operator | 功能 |
|---|---|
| **ts_rank(x, n)** | 过去 n 天自己跟自己比，映射到 [0,1] |
| **ts_mean(x, n)** | 过去 n 天均值 |
| **ts_delta(x, n)** | 今天减去第 n 天前的值（环比） |
| **ts_delay(x, n)** | 取过去第 n 天的值 |
| **ts_std(x, n)** | 过去 n 天的标准差 |
| **ts_correlation(x, y, n)** | 过去 n 天 x 与 y 的相关性 |

### 4.3 逻辑与条件运算符
| Operator | 功能 |
|---|---|
| **if_else(condition, true_val, false_val)** | 条件判断 |
| `> < >= <= == !=` | 比较运算 |
| `&&` `||` `!` | 与、或、非 |

### 4.4 Trade_When（非常重要）
- **三个参数**：`(open_condition, alpha_value, close_condition)`
- **判断逻辑**：
  1. 先判断第三个参数（close_condition），若满足 → **直接平仓**，后面的都不看。
  2. 若不满足平仓，再判断第一个参数（open_condition），若满足 → **更新 Alpha 值为第二个参数**。
  3. 若开仓条件也不满足 → **保留上一次的 Alpha 值（previous alpha）**。
- 若第三个参数设为 -1，相当于**关闭平仓功能**（因为条件永远为假）。

### 4.5 Vector 运算符（三维数据专用）
- **Vector Data**：一天内一只股票可能有多条记录（如新闻、分析师数据），是三维数据。
- 使用前必须用 **Vector Operator** 转成二维（Matrix），否则平台报错（brain platform difficulty / take too much resources）。
- 常见：`vector_mean`, `vector_median`, `vector_count`, `vector_std`, `vector_choose_last`（选当天最后一条）。

### 4.6 其他重要运算符
| Operator | 功能 |
|---|---|
| **bucket(x, n)** | 自定义分组，将数据按数值切成 n 个桶，生成 group data field |
| **densify(x)** | 压缩离散的分组编号为连续整数，**使用 group data field 前必须加 densify**，否则可能报资源错误或耗时过长 |

---

## 五、数据字段（Data Fields）

### 5.1 数据层级
- **Data Set（数据集）**：如 `FND6`（Fundamental 6）、`PV`（Price Volume）。相当于"公文包"。
- **Data Field（数据字段）**：如 `close`, `capx`, `liabilities`。是实际写到 Alpha 表达式里的内容。
- **Group Data Field**：分组字段，如 `market`, `sector`, `industry`, `sub_industry`，以及通过 `bucket` 自定义的组。专用于 group operator 的第二个参数。

### 5.2 两大入门数据类型
| 类型 | 更新频率 | 典型字段 |
|---|---|---|
| **Fundamental（基本面）** | 最快**季度更新**（因需审计） | 资产、负债、营收、资本支出(capx)、员工薪酬等 |
| **Price Volume（量价）** | **每日更新**（交易日） | open, close, high, low, vwap, volume, adv20 |

### 5.3 定量探测数据特征的方法（Six Tips）
- 设置 **Neutralization = None**, **Decay = 0**，然后回测。
- 观察 **Long Count / Short Count**：
  - 若 Long Count ≈ Universe 总数，Short Count ≈ 0 → 说明原始值几乎全为正，未做中性化。
- 用 `ts_std(x, n) == 0` 可判断数据在过去 n 天是否有变化 → 推断**更新频率**。
- 常用逻辑：用 `if_else(ts_std(...) == 0, 0, 1)` 统计有变化的股票数，推算 annual update frequency。

---

## 六、回测与提交工作流

### 6.1 用户阶段流程
1. **Write Alpha**（写表达式 + 设置 Settings）
2. **Simulate**（回测）→ 等待进度条（Location）
3. **Check Submission**（检查测试）
4. **Submit**（提交，每天最多拿 2000 分）

### 6.2 并发限制
- **User**：最多同时跑 **3 个** Simulation。
- **Consultant**：最多同时跑 **10 个** Simulation。

### 6.3 代码批量回测要点
- 用 API（`post` 到 simulation endpoint）实现批量提交。
- 通过 `retry` 机制处理 `no location`（进度条未生成）：
  - 可能是表达式错误、排队中、或账号断线。
  - 建议设置失败容忍次数（如 15 次），连续失败后重新登录。
- 建议用 **Log** 记录运行日志，防止断开后不知道跑到哪里。
- 建议把 Alpha 生成与回测执行拆分为**两个 Notebook/脚本**，中间用 CSV 存储。
- 成熟的 Consultant 工作流：写 Alpha → 存入 CSV → Worker 读取并发回测 → 结果写入另一个 CSV/数据库。

### 6.4 Search Space（搜索空间）
- 由模板中各自由度的组合数决定（如 operator 替换、时间参数替换、group data field 替换）。
- 示例：某模板组合出 **57,400+** 个 Alpha；有同学搜到 40 万被认为**过大**。
- 需关注搜索空间大小，过大则回测时间过长。

---

## 七、顾问（Consultant）收入结构与等级

### 7.1 用户阶段积分
- 每提交一个 Alpha：**1500-2000 分**。
- **每天积分上限：2000 分**（无论提交多少个）。
- 达到 **10,000 分** → 收到顾问邀请。

### 7.2 顾问收入组成
| 收入类型 | 说明 |
|---|---|
| **Base Payment（日度底薪）** | Regular Alpha：$1-60/个；Super Alpha：$1-60/个。每天最多交 4 个，日度上限约 **$120**。 |
| **Quarterly Bonus（季度奖金）** | 保底 $100，最高 **$25,000**。需该季度内 **20 个自然日**有提交（不是 20 个 Alpha）。 |
| **Genius Program（天才计划）** | 按评级给保底季度奖金：最高档 **$8,500**，中档 **$2,000**，低档 **$200**。 |
| **Referral（推荐奖励）** | 成功推荐一人成为顾问且对方在 10 个不同自然日提交 Alpha → **$200/人**。 |

### 7.3 新人挑战奖励（仅限首次参加、协议 11/1 后生效）
- 7 个自然日提交 Alpha → **¥500**
- 14 个自然日提交 Alpha → **¥1,000**
- 20 个自然日提交 Alpha → **¥1,700**（¥1,000 + $100 季度保底）
- 截止日期：当年 12/31。

### 7.4 成为顾问流程（三阶段）
1. **提交申请表**（Workday 系统）→ 快速初审（通常 1 天内）。
2. **签署合同**（学生版默认合同；非学生需申请非学生版本）→ 获得 **Conditional Consultant** 权限（可开始累积津贴）。
3. **背景调查**（无犯罪记录、SEC 制裁等）+ 填写银行卡 → 成为 **Full Consultant**。
- 即使 Conditional 阶段，提交 Alpha 已开始累计顾问津贴。

### 7.5 顾问申请填写要点
- 授权表有**两页**，都要填。
- 签名处必须**手写签名**或 iPad/Adobe 签，不能打印名字。
- 身份证只上传**人像面**（或正反面合在一个文件），**不要上传 HEIC 格式**。
- **5 年完整地址历史**，中间不能断。
- 除签名外尽量用英文/拼音，但"完整中文姓名"处必须写**中文**。
- 过去 12 个月内是否是"Work on University"学生 → 在线课程**不算**，选 **No**。
- 如在金融机构任职，可能因利益冲突**不被批准**。
- 全部填完后必须回任务列表再点一次 **Submit**，直到任务栏为空才算完成。

---

## 八、平台规则：该做与不该做

### 8.1 该做的（Good Practice）
- **先理解数据再写 Alpha**：定性（读 description）+ 定量（用 Six Tips 方法探测统计特征）。
- **关注一致性（Consistency）**：OS 与 IS 表现越接近越好。
- **积累模板**：从一个好 idea 抽象出模板，批量替换 data field / operator / group / 时间参数。
- **保持好奇心**：主动搜索、读论文、读论坛帖子（如 Alpha 101、Alpha 灵感启示录）。
- **多尝试不同 Group Data Field**：如 hc（hierarchical clustering）等，可能提升表现。
- **善用 Vector Data**：成为顾问后，可用于降低相关性。

### 8.2 不该做的（禁忌 / Overfitting 红线）
| 行为 | 原因 |
|---|---|
| **不要为了某一年修改 Alpha**（如用 if_else 排除 2018-19 科技股） | 典型的用后视镜开车、Overfitting |
| **Correlation 差一点点就硬改到通过** | 大概率是 Overfitting 或 Underfitting |
| **在一个 Alpha 上花太多时间**（几小时调参数） | 沉默成本导致控制不住 Overfitting |
| **加噪音降低相关性**（如乘 0.03*rank(...)） | 质量极差，虽能提交但拿不到钱 |
| **搜索空间过大（如 40 万+）** | 不现实，回测耗时过长 |
| **不关注样本外表现，只追求能提交** | 会导致组合表现差，季度奖金极低 |

### 8.3 Fitting 的三种状态
- **Underfitting**：还能再改，但过早提交。
- **Overfitting**：调得太细，样本内极好但样本外变差。
- **Ideal Fitting**：样本内与样本外表现基本一致（极少出现）。

---

## 九、关键数字与阈值速查表

| 项目 | 数字 |
|---|---|
| BRAIN 成立年份 | 2007 年 |
| 全球办公室 | 13 个国家/地区，24 个办公室 |
| 员工人数 | 1,000 人 |
| 平台用户 | 100,000+ |
| 顾问人数 | 3,500+ |
| 数据字段总数 | **140,000+** |
| 用户回测历史长度 | **5 年** |
| 顾问回测历史长度 | **10 年** |
| 成为顾问门槛 | **10,000 分** |
| 每日积分上限 | **2,000 分** |
| 每 Alpha 积分 | 1,500-2,000 分 |
| 用户并发回测 | **3 个** |
| 顾问并发回测 | **10 个** |
| 季度奖金最低/最高 | $100 / **$25,000** |
| Genius 保底档位 | $8,500 / $2,000 / $200 |
| 新人挑战 7/14/20 天奖励 | ¥500 / ¥1,000 / ¥1,700 |
| 推荐成功奖励 | $200/人 |
| 季度奖金参评最低提交天数 | **20 个自然日** |
| 顾问日提交上限 | 1-4 个 Alpha |
| Sharpe 常见通过线 | >1.25 或 >1.62（视设置而定） |
| Fitness 通过线 | >1 |
| 标准一年交易日 | 252 天 |
| 一个季度交易日 | 66 天（约） |
| FND6 字段数示例 | 约 574 个可生成 Alpha |

---

## 十、考试关键阈值 QA 速查

短问题命中专用：把高频考点的数字/规则拆成独立可检索的 QA。

### Q: Consultant 考试通过的 Sharpe 比率最低要求是多少？
A: **1.25**。部分 region/universe（如 USA TOP3000）需要 1.62。这是 Consultant 申请审核的硬阈值。

### Q: Consultant 的 Fitness 通过线是多少？
A: **>1**。Fitness 由 Sharpe、Returns、Turnover 三个维度综合计算。

### Q: Fitness 指标主要由哪三个维度综合计算？
A: **Sharpe、Returns、Turnover** 三个维度综合得出。

### Q: Consultant 同时可以跑几个 Simulation？
A: **10 个**。用户阶段是 3 个，成为 Consultant 后上限提升到 10。

### Q: 顾问每天最多可提交几个 Alpha？
A: **1-4 个**（按等级不同），日 base pay 上限 **120 美元**，由 RIQ Alpha + Super Alpha 两部分组成。

### Q: 拿到 Super Alpha 权限的条件是什么？
A: 已提交 **100 个** Alpha 后开通 Super Alpha 权限；卡槽 3 个，可在 ACE templates 下载 API。

### Q: Super Alpha 提交对 turnover 的要求？
A: **turnover < 40%**，且必须填 description，否则无法提交。Super Alpha 选择数量限制 10-500 个。

### Q: BRAIN 积分体系中触发顾问邀请的积分门槛是多少？
A: **10000 分**（Bronze/Silver/Gold 体系下的 Gold 门槛）。达到后会收到顾问邀请邮件。

### Q: POST /submit 返回 201/200 后，如何验证 Alpha 已成功上线？
A: 检查 `/alphas/{id}` 的 `status` 字段是否为 **ACTIVE**。**不要**轮询 Location header（提交不是异步任务）。

### Q: /check 端点返回 SELF_CORRELATION 时最可靠的做法？
A: 信 `/check` 端点的结论。**不要**查 `/alphas/{id}`——SELF_CORRELATION 状态在 `/alphas/{id}` 永远显示 PENDING（已知缓存 bug）。

### Q: 优秀顾问的 self correlation 应控制在什么范围？
A: **< 0.6**。high value factor 的同学，每天提交 ~4 个 Alpha 时收入增加最多。

### Q: 季度奖金的参评最低提交天数？
A: **20 个自然日**（同一季度内）。

### Q: 标准一年和一个季度的交易日数？
A: 一年 **252** 天，一个季度约 **66** 天。

### Q: 选择 Alpha 时 operator 总数上限？
A: 500 个 Alpha 的 operator 总和 **不能超过 8000 个**。

---

## 十一、Alpha → Weight 转换全流程（来自 How BRAIN Works 官方教程）

### Q: 结合《How BRAIN platform works》的知识，用一句话概括 Alpha 在 BRAIN 中把输入数据转换成了什么？
A: **Alpha 把输入的市场数据经过 Neutralization → Normalization，最终转换成决定每只股票投资金额的权重（Weight）**——也就是每天每只股票的仓位比例，用来生成 PnL。

### Q: BRAIN 在 simulate 一个 Alpha 时后台执行的 7 步（幕后流程）是什么？
A: 用户点 Simulate 后，平台对回测区间每一天依次执行 7 步：
1. **Evaluate Expression**：对当日数据求值，生成该日 Alpha 向量（每只股票一个值）。Delay 1 表示用 T-1 数据算 T 日的 Alpha。
2. **Neutralization（中性化）**：按选定分组（Market / Sector / Industry / Sub-industry）在组内减去均值，使各组内 Alpha 值之和为 0，实现多空金额平衡。
3. **Truncation（截断）**：对单只股票权重设上限（例如 0.08），防止个股集中。
4. **Decay（时间衰减/平滑）**：按 DK 参数把今天 Alpha 与前几天 Alpha 做线性加权平均，降低换手率。
5. **Normalization（归一化）**：把 Alpha 向量按绝对值归一，正数部分合为 +0.5，负数部分合为 -0.5，得到最终 **Weight 向量**（Book Size 内的百分比仓位）。
6. **Pasteurization（异常值处理）**：处理 NaN 或异常值，保证权重有效。
7. **PnL 计算**：用当天权重 × 次日收益，累加到 PnL 曲线。

### Q: 上面 7 步中，Neutralization 和 Normalization 的分工是什么？
A:
- **Neutralization** 解决"方向"问题：让多空组内 Alpha 均值为 0，从而不承担市场/板块 β。
- **Normalization** 解决"金额"问题：把 Alpha 值转成占 Book Size 的百分比权重，多头合计 +0.5、空头合计 -0.5，Book Size 恒定不变。

---

## 十二、BRAIN 数据字段体系（Data Fundamentals）

### Q: BRAIN 的数据字段分为哪几种类别？逐一说明其结构差异及在表达式中的使用要求。
A: BRAIN 数据体系分为三层结构，可按结构差异细分为 **Matrix / Vector / Group Data Field** 三类字段：

**层级：Dataset（数据集）→ Data Field（数据字段）**
- **Dataset**：一个主题的数据源集合，例如 `pv1`（价格量数据）、`fnd6`（基本面）、`news12`（新闻）。可用名字或短 ID 引用。
- **Data Field**：Dataset 里具体的字段，如 `close`、`returns`、`cap`。

**字段结构上的三分类**：

| 类别 | 结构 | 表达式使用要求 |
|---|---|---|
| **Matrix Data Field**（矩阵字段） | 每（日期, 股票）**只有一个值** | **无特殊语法**，可直接用于任意 operator。例：`close`、`returns`、`cap`、`volume`。 |
| **Vector Data Field**（向量字段） | 每（日期, 股票）**有多个值/事件**（数量不固定） | **必须先用 `vec_*` operator 聚合成 matrix** 后才能用其他 operator，否则报错。常用聚合 operator：`vec_avg` / `vec_sum` / `vec_count` / `vec_max` / `vec_ir` / `vec_stddev`。例：`nws12_afterhsz_1_minute`（新闻）、`fnd6_newqeventv110_*`（Deferred Revenue 事件流）。 |
| **Group Data Field**（分组字段） | 每（日期, 股票）取一个**分组标签**（如所属行业代码） | **只能作为 `group_*` operator 的分组入参**，不能当数值算。例：`sector`、`industry`、`subindustry`、`exchange`（多存于 `pv1` dataset，Data Explorer 里用 `type == 'group'` 筛选）。可用 `bucket(rank(x), range="0.1,1,0.1")` 由数值字段临时构造新分组，再配合 `densify()` 去空组。 |

### Q: 为什么 Vector Data Field 一定要先用 vec_* operator 转成矩阵？
A: 平台上所有普通 operator（rank、ts_mean、group_zscore 等）都是**为 matrix 输入设计**的，只接受"每天每股票一个值"的形状。Vector 字段每股票每天有多个记录（例如一天有多条新闻），必须先用 vec_ 聚合成单值，才能进入后续 operator 链。

### Q: Group Data Field 常见用法举例？
A:
- 直接用现成分组：`group_zscore(<alpha>, densify(subindustry))`
- 自建分组：`asset_group = bucket(rank(assets), range="0.1,1,0.1"); group_zscore(<alpha>, densify(asset_group))`
- 建议在传入 group 前套 `densify()` 去掉空组，性能更好。

---

## 十三、四类可提交 Alpha 与 letter testing 标签规则

### Q: 平台上目前可提交的 4 类 Alpha 分别是哪几种？各自有什么标签/检测特点？
A:
| 类别 | 中文名 | 关键限制 | 检测特点 |
|---|---|---|---|
| **Regular** | 普通 alpha | 无字段限制 | 检测最严格，7 大 check 全部要过 |
| **RRTerm**（Regular 子集） | 单数据集 alpha | 所有 data field 必须**来自同一个 dataset** | 平台给专门标签，**放宽 letter testing（s letter / two-year sharpe）**检测阈值 |
| **PPAC** | 少字段少算子 alpha | 最多 **3 个 data field + 8 个 operator** | 检测阈值降低，但需要注重 alpha 质量 |
| **Super** | 组合 alpha | 用已提交的 alpha 做资产/alpha 组合 | 需 100 个已提交 alpha 才开通；turnover < 40%；必须填 description |

### Q: 为什么平台会鼓励大家提交所有 data field 来自同一个 data set 的 alpha？
A: 主要有两点动机，一是**降低过拟合概率**——同一 dataset 内的字段业务含义相关、数据口径统一，用它们构造 alpha 内在逻辑更一致，比拼凑跨 dataset 字段的模型泛化性更好；二是**平台给专门标签（RRTerm）并放宽 letter testing**（s letter test / two-year sharpe 的阈值降低），提交更容易过 check。因此平台通过标签+放宽阈值这一"制度激励"引导用户走单数据集路线。

### Q: s letter test 和 two-year sharpe 分别检测什么？
A:
- **two-year sharpe**：检测最近 2 年的 Sharpe 值。
- **s letter test**：在过去 10 年里**任取一个 2 年窗口**，Sharpe 都不能低于阈值——保证 alpha 表现相对稳定，不是靠某段行情侥幸。
- RRTerm 标签的 alpha 上述两个阈值都会被放宽。

---

## 十四、Vector Operators 完整清单（用于把 Vector Data Field 聚合成 Matrix）

### Q: BRAIN 平台上可用的 vec_* Vector Operator 一共有哪些？
A: 用于把 vector 型 data field 聚合成 matrix（每股票每天单一值），可用的完整清单如下：

| Operator | 作用 |
|---|---|
| `vec_avg(x)` | 取向量 x 的均值 |
| `vec_sum(x)` | 向量 x 的元素求和 |
| `vec_count(x)` | 向量 x 的元素个数 |
| `vec_max(x)` | 向量 x 的最大值 |
| `vec_min(x)` | 向量 x 的最小值 |
| `vec_range(x)` | 向量 x 的最大最小差 |
| `vec_stddev(x)` | 向量 x 的样本标准差 |
| `vec_ir(x)` | Information Ratio = mean/std |
| `vec_skewness(x)` | 向量 x 的偏度 |
| `vec_kurtosis(x)` | 向量 x 的峰度 |
| `vec_powersum(x, constant=2)` | 元素幂次求和（默认 2 次方） |
| `vec_norm(x)` | 元素绝对值求和 |
| `vec_percentage(x, percentage=0.5)` | 向量 x 的百分位（默认中位数 0.5） |
| `vec_choose(x, nth=k)` | 选取向量 x 中第 k 个元素（0-based） |

### Q: 使用 vec_* 之外，还需要注意哪些坑？
A:
- **必须先把 vector 聚合成 matrix 才能进入普通 operator**，否则会返回 error message。
- 常见组合：`ts_mean(vec_avg(news_field), 20)` —— 先每日聚合成标量，再时间序列平滑。
- 若一个 vector field 每天多个事件较稀疏，用 `vec_count` 和 `ts_delta` 组合可以做"事件频次动量"信号。

---

## 十五、Group Operators 常用清单

### Q: BRAIN 平台上常用的 group_* Group Operator 有哪些？各自用途？
A:
| Operator | 作用 | 备注 |
|---|---|---|
| `group_rank(x, group)` | 组内排名，返回 0-1 之间的分数 | 类似 rank 但只在组内比较 |
| `group_zscore(x, group)` | 组内 z-score | 常配合 `densify()` 使用 |
| `group_neutralize(x, group)` | 组内中性化，减去组均值 | 用于板块中性化预处理 |
| `group_normalize(x, group)` | 组内归一化 | 让组内和为 0 或 1 |
| `group_scale(x, group)` | 组内缩放 | |
| `group_backfill(x, group, d)` | 组内回填 NaN | 低 coverage 字段常用 |
| `group_sum(x, group)` | 组内求和 | 常配合 z-score 用 |
| `group_mean(x, group)` | 组内均值 | |
| `group_median(x, group)` | 组内中位数 | |
| `bucket(x, range="0.1,1,0.1")` | 由数值字段构造分组 | 不是 group_*，但常配合 group_* 用 |
| `densify(group)` | 移除空分组 | 传入 group 前建议先用 densify，提升性能 |

### Q: Group operator 与普通 cross-sectional operator (rank / zscore) 的差别？
A: 普通 rank / zscore 是在**整个 universe 内**做横截面排名，Group operator 只在**每个组内部**做横截面排名。例如 group_rank 会先把股票按 subindustry 划分，然后在每个子行业内部单独排名，比全市场排名对**同行业内相对好坏**更敏感。

---

## 十六、BRAIN 数据集（Dataset）总览

### Q: USA / TOP3000 / delay=1 下平台可用的 14 个 dataset 分别是什么？各自属于哪一类、包含多少字段？
A:

| Dataset ID | 中文简称 | 类别 | 字段数 | Coverage | 描述 |
|---|---|---|---|---|---|
| **pv1** | 价格量数据 | Price Volume | 24 | 100% | 股价（open/high/low/close）、成交量、市值、returns、分红、拆股 —— 最基础也是**用户量最大**（84K+ 用户）。 |
| **pv13** | 关联映射（BBID↔RIC） | Price Volume | 165 | 79.77% | Bloomberg ID 与 Refinitiv Instrument Codes 的映射，用于跨平台数据整合。 |
| **fundamental6** | 公司基本面 | Fundamental | 886 | 50% | 全球公司 point-in-time 基本面：财务报表、资产负债表、现金流、关键比率，日频快照。**alpha 数最多（78 万）**。 |
| **fundamental2** | 报表脚注（XBRL） | Fundamental | 766 | 43.86% | 通过 XBRL 抓取的报表脚注细节：商誉、递延税、股份支付等。 |
| **analyst4** | 分析师预测 | Analyst | 1324 | 72.63% | 800+ 券商的共识预测、实际值、公司 guidance，覆盖全球 16000+ 公司，日内多次 delta 更新。 |
| **news12** | 美国新闻数据 | News | 875 | 82.28% | 实时新闻事件 + 市场反应：headlines、timestamps、事前事后价格反应。 |
| **news18** | Ravenpack 新闻 | News | 121 | 73.01% | 全球新闻情绪、事件检测、实体相关度打分。 |
| **socialmedia12** | 社交媒体情绪 | Social Media | 18 | 98.55% | 聚合社交媒体和新闻，量化个股/板块/行业的市场情绪与热度。 |
| **socialmedia8** | Twitter 情绪 (S-Factor) | Social Media | 4 | 99.99% | 基于 Twitter 的 S-Score / S-Volume / S-Dispersion / S-Buzz，覆盖 Russell 3000。 |
| **option8** | 期权隐含波动率 | Option | 64 | 96.98% | 2500+ 美股的日频波动率：历史波动率 + 期权隐含波动率，多个时间窗口。 |
| **option9** | 期权分析 | Option | 74 | 98.17% | 2500+ 美股：Put/Call Ratio（按成交量/未平仓）、Forward Volatility 等。 |
| **model16** | 估值模型 (BBID↔RIC 映射) | Model | 24 | 55.82% | Bloomberg 与 Reuters 代码映射，供 systematic 引用。 |
| **model51** | 系统性风险指标 | Model | 16 | 96.26% | Optionable 美股的 beta / correlation / systematic risk / unsystematic risk / implied vol 等风险量。 |
| **univ1** | Universe 元数据 | Price Volume | 6 | 100% | Universe 相关字段，valueScore=3.0（少人用但价值高）。 |

> **字段数排名（重要考点）**：`analyst4`（1324，字段数最多）> news12（875）> fundamental6（886，alpha 数最多但字段数第 3）> fundamental2（766）> pv13（165）> news18（121）。
>
> 记忆口诀："**字段数最多 = analyst4（分析师预测 1324）**；alpha 数最多 = fundamental6（78 万 alpha，886 字段）；用户最多 = pv1"。

### Q: BRAIN Data Category 分为几类？哪几类字段最多、哪几类"性价比"最高？
A: 平台把 dataset 归为 **7 大 category**：

| Category | Name | 字段总数 | ValueScore | 用户偏好 |
|---|---|---|---|---|
| `analyst` | Analyst | 1374 | 4.0 | 使用者多，价值高 |
| `fundamental` | Fundamental | 1758 | 4.0 | 字段最多，价值高 |
| `model` | Model | 40 | 7.0 | **最高 valueScore**，字段少但价值最高 |
| `news` | News | 1021 | 3.0 | 中等价值 |
| `option` | Option | 138 | 6.0 | 价值第二高 |
| `pv` | Price Volume | 202 | 2.0 | 最基础，价值分低（因用户量太大、alpha 已挖得多） |
| `socialmedia` | Social Media | 22 | 2.0 | 情绪数据，价值分低 |

> 备注：`valueScore` 越高意味着"该类别被利用度低但研究价值高"——顾问建议优先挖 valueScore 高的 category（model / option）。

### Q: 顾问用来判断 dataset 未挖掘度的指标是什么？
A: **Dataset Value Score**（仅顾问可见），衡量"这个数据集的挖掘不充分程度"。顾问被建议**优先选择 valueScore 高**的 dataset 做 alpha。不要与 Value Factor 混淆。

---

## 十七、考纲专题速记（Consultant 考试核心考点）

### Q: BRAIN 上一个可提交的 alpha 需要通过的 7 大 check（Alpha check suite）是什么？
A: 完整 7 项 pre-submission check：
1. **Sharpe check**：In-Sample Sharpe 需超过阈值（顾问用户 ≥ 1.25，普通用户 ≥ 1.58）
2. **Fitness check**：Fitness ≥ 1
3. **Turnover check**：Turnover 落在 1%–70% 区间内（Super Alpha 需 < 40%）
4. **Sub-universe / weight check**：单一股票权重不超过截断上限（默认 8%）
5. **Correlation check**：与已提交 alpha 的相关度低于阈值（**Self-Correlation < 0.7**）
6. **Prod-Correlation check**：与生产 alpha 的相关度低于 0.7
7. **s letter test（Letter test）**：过去 10 年任取一个 2 年窗口，Sharpe 都不能低于阈值

### Q: BRAIN alpha 的 5 个 Grade（Excellent / Good / Average / Inferior / Sub-Standard）分别对应什么？
A:
- **Excellent**：Fitness ≥ 2 且 Sharpe ≥ 2，稀有；每季度奖励最高。
- **Good**：Fitness ≥ 1.5 或 Sharpe ≥ 1.8。
- **Average**：过 check 但未达 Good，属大多数上线 alpha。
- **Inferior**：几个次要指标掉线，仍能上线但奖励折扣。
- **Sub-Standard**：至少一个 check 未过，通常不能上线。

### Q: BRAIN Consultant 分级与积分门槛？
A:
| Level | Challenge 积分门槛 | 特权 |
|---|---|---|
| **Bronze** 🥉 | 1000 分（1,000） | 解锁 Alpha Examples for Bronze 页面 |
| **Silver** 🥈 | 5000 分（5,000） | 解锁 Silver 例子、部分 group/vector operator |
| **Gold** 🥇 | **10000 分（10,000）** | 触发 **Consultant 邀请邮件**入口 |

> 三档 Challenge 积分门槛：Bronze 1000、Silver 5000、Gold 10000。10000 分即成为 Consultant 候选。
| **Consultant** | 通过面试后 | 每日 1–4 submit / base pay $120/天 / 10 年 IS 窗 |

### Q: Consultant 收入结构由几部分组成？各自触发条件？
A: 三个来源：
1. **Base Pay**：每日固定 $120 上限，分 **RIQ Alpha submission** + **Super Alpha submission** 两部分。
2. **Bonus Pay**：季度奖金，参评需当季至少提交 **20 个自然日**；Excellent alpha 权重最大。
3. **Super Alpha Multiplier**：Super Alpha 的额外系数倍数。

### Q: Super Alpha 权限的开通条件与主要限制？
A:
- 需**累计提交 ≥ 100 个 alpha** 后才开通
- 卡槽 **3 个**（同时最多 3 个待处理）
- 提交要求：**turnover < 40%**、必须填写 description（Idea / 使用数据的原因 / 使用 operator 的原因）
- Super Alpha 选择时可选 alpha 数量限制在 **10–500** 个之间

### Q: In-Sample (IS) 与 Out-of-Sample (OS) 时间窗口分别有多长？
A:
- **普通用户 IS = 滚动 5 年**（从 7 年前 → 2 年前，每天更新）
- **顾问 IS = 滚动 10 年**（更大回测样本）
- **OS = 最近 2 年**（对所有人一致，用于验证）

### Q: Challenge 积分刷新与规则？
A:
- 每天 **凌晨 3 AM EST** 刷新一次
- **无负分机制**：积分不会因 alpha 表现变差而下降
- 积分累加达到 10K 触发 Consultant 邀请入口

### Q: BRAIN 处理盈亏时对下一日 booksize 如何处理？
A: **恒定 booksize**——无论今日盈亏，下一日的 booksize 保持不变。盈利不复利再投资，亏损也不缩减，等同于每日重置到相同规模。

### Q: 违规行为（会触发账号处罚）主要有哪些？
A:
- **与其他用户私下共享自己的 alpha 代码**（视为敏感信息泄露）
- 用外部账号或多账号规避限制
- 恶意刷提交
- 剽窃他人 alpha
- 允许：使用平台示例 alpha 起点、参考公开量化论文、同一 alpha 思路做不同参数测试。

### Q: 什么样的 Alpha 构造方式属于过拟合（Overfitting）？
A:
- 在 IS 期内**反复调整参数直到 Sharpe 最高**（最典型过拟合）
- 通过微调常数（如把 20 天窗口调成 21、22...）榨取 IS Sharpe
- 对少数板块静态翻转符号
- 上述做法通常 OS 期崩掉，无法通过 letter test。

### Q: 如何在不显著改变 Alpha 逻辑的情况下降低换手率（Turnover）？
A: 首选 **增大 Decay 参数**——用 Decay=N 让 alpha 在 N 天内线性平均化，直接降换手率。其他方式：
- 加 ts_decay_linear 显式加权
- 使用更慢频率的输入（如季度基本面数据代替日频价格）
- 增大 Truncation 只影响权重集中度，不显著降 turnover
- 改 Neutralization 为 None 会破坏中性性，反而可能增加换手

### Q: zscore(x) vs ts_zscore(x, d) 的区别？
A:
- **zscore(x)**：横截面标准化——同一天内对 universe 里所有股票 x 值做标准化。
- **ts_zscore(x, d)**：时间序列标准化——同一只股票的 x 在最近 d 天窗口内做标准化，反映"今天的值与近期平均偏离几个 σ"。
- 一个是"和别人比"，一个是"和过去自己比"。

### Q: BRAIN 平台上可以提交的 4 类 Alpha 及要点？
A: **Regular / RRTerm / PPAC / Super**（详见十三节）
- Regular：无限制、7 大 check 最严
- RRTerm（Regular 子集）：所有 data field 来自同一 dataset → 放宽 letter test
- PPAC：≤ 3 fields + ≤ 8 operators，阈值降低
- Super：组合已提交 alpha（需 100 个已提交才开通）

### Q: /check 端点返回 SELF_CORRELATION 时最佳做法？
A: **信 /check 的结论**，不要去查 /alphas/{id} 的 status（那里的 SELF_CORRELATION 状态因缓存 bug 永远显示 PENDING）。

### Q: 顾问 self correlation 应控制在什么水平？
A: **< 0.6**。high value factor 用户每日提交 ~4 个 alpha 时收入最大化。

### Q: 500 个 alpha 的 operator 总数上限？
A: **不能超过 8000 个**（平均每个 alpha ≤ 16 operators）。

### Q: 交易日与季度天数？
A: 一年 **252 交易日**，一个季度约 **66 交易日**。

### Q: Neutralization 有哪些可选选项？各自含义？
A:
- **None**：不做任何中性化，方向暴露风险
- **Market**：市场中性（长短金额平衡）
- **Sector**：板块中性（每个 sector 内和为 0）
- **Industry**：行业中性
- **Sub-industry**：子行业中性，最细粒度
- **Statistical**：基于统计模型的中性
- **Crowding**：拥挤度中性（顾问级）
- **Risk model**：多因子风险模型中性（顾问级）

### Q: Truncation 参数含义？
A: 单只股票权重的**绝对值上限**（默认 0.08 = 8%），超过部分被截掉。防止个股集中风险。

### Q: Pasteurization 作用？
A: **异常值处理**——识别并处理 NaN、Inf、极端离群点，让权重向量数值稳定。

### Q: Decay = 3 时用 decay_linear 权重，今日、昨日、前日权重比例？
A: 分母 = 3 + 2 + 1 = 6。今日 = 3/6 = **1/2**，昨日 = 2/6 = **1/3**，前日 = 1/6。

### Q: Alpha 表达式最终经 Neutralization → Normalization → 得到什么？
A: 得到**每只股票的 Weight**（占 Book Size 的百分比），多头合计 +0.5、空头合计 -0.5，Book Size 恒定。

### Q: 数据字段结构分三类，各自使用要求？
A:
- **Matrix**：每（日期,股票）一个值，可直接入普通 operator
- **Vector**：每（日期,股票）多个值/事件，**必须先用 vec_* 聚合成 matrix**
- **Group**：分组标签，只能作为 group_* operator 的分组入参

### Q: 提交 alpha 后如何验证 ACTIVE？
A: 查 `/alphas/{id}` 的 `status` 字段 = **ACTIVE**。**不要**轮询 Location header——提交不是异步任务。

---

## 十八、Events / 活动入口（platform.worldquantbrain.com）

### Q: BRAIN 平台上活动/直播/webinar 从哪里查？
A: 走 API `GET /events`（需 auth），能看到全部 24 个近期活动：
- **IQC Global Research Webinar** 系列（2026 年英文，7 场 + 4 场）
- **《零基础学量化》AI 版** 系列（中文）
- 顾问培训 / Bronze-Silver-Gold 分级课
- 平台也在 platform.worldquantbrain.com 首页顶部 "Events" 卡片入口

### Q: IQC 是什么？
A: **International Quant Championship**——WorldQuant 每年一届的全球量化研究大赛，2026 已进行到 Global Research Webinar 第 2 轮（RmaLv7O 等 event ID 可查详情）。IQC 通过 BRAIN 平台参赛，冠军可获得直接的 Consultant 邀请或奖金。

## 十九、Competitions / 比赛体系（来自 GET /competitions API）

### Q: BRAIN 平台一共有多少个 competition？分几种打分方式？
A: 截至 2026-07-08 平台一共有 **277 个 competition**，分两种打分方式：
- **CHALLENGE 型 251 个**：只有 1 个 `ACCEPTED`（就是全年常驻的 Challenge），其余 250 个是历届被结算/exclude 的历史 Challenge 快照。
- **PERFORMANCE 型 26 个**：按季度/主题举办的限时竞赛（IQC / PAC / DCC / AIAC / Super Alpha / Osmosis 等），基本都已 `EXCLUDED`（结束），下一场未开放报名。

### Q: 目前正在进行的 competition（ACCEPTED 状态）有哪些？
A: 只有一个：
- **id=`challenge`**，name=`Challenge`，`scoring=CHALLENGE`，无起止日期（长期常驻），FAQ 链接：`https://support.worldquantbrain.com/hc/en-us/articles/21210168520855`
- 每天凌晨 3 AM EST 刷新积分，累积到 10000 触发 Consultant 邀请入口

### Q: 用户 REDACTED_UID 当前在 Challenge 榜单上的状态？
A:
- **Rank**: 11440（全球）
- **Level**: **GOLD** ✅（已达顾问邀请门槛 10000 分）
- **Score**: 13763 分（超过 Gold 阈值 3763 分）
- **Accepted Alphas**: 15 个
- **Country**: CN
- **Sign-up Date**: 2026-06-02
- **状态**: 顾问申请材料可发送

### Q: 2025-2026 年 BRAIN 上都办过哪些 PERFORMANCE 竞赛？
A: 按时间倒序（近 14 场）：
| 起止日期 | 竞赛名称 |
|---|---|
| 2026-06-01 → 2026-07-12 | Python Alphas Competition 2026（PAC 2026） |
| 2026-05-26 → 2026-06-22 | International Quant Championship 2026 Stage 2 |
| 2026-03-17 → 2026-05-18 | International Quant Championship 2026 Stage 1 |
| 2026-02-23 → 2026-04-05 | Data Creation Challenge 2026（DCC） |
| 2026-01-19 → 2026-02-15 | AI Alphas Competition 2.0（AIAC 2.0） |
| 2025-12-15 → 2026-01-04 | Osmosis Competition 2025 |
| 2025-10-13 → 2025-11-23 | AI Alphas Competition 2025 |
| 2025-09-08 → 2025-10-05 | Merged Alpha Performance Competition 2025 |
| 2025-07-22 → 2025-09-15 | International Quant Championship 2025 Stage 3 |
| 2025-06-02 → 2025-07-13 | Super Alpha Competition 2025 |
| 2025-05-27 → 2025-06-23 | International Quant Championship 2025 Stage 2 |
| 2025-03-24 → 2025-05-04 | Power Pool Alphas Competition 2025 |
| 2025-03-18 → 2025-05-19 | International Quant Championship 2025 Stage 1 |
| 2025-01-20 → 2025-02-23 | High Capacity Alphas Competition 2025 |

节奏规律：**IQC 每年 3 个 Stage（3/5/9 月）**，穿插 PAC/DCC/AIAC/Osmosis 等主题赛，每场持续 4-8 周。

### Q: BRAIN 竞赛体系里 CHALLENGE vs PERFORMANCE 有什么本质区别？
A:
- **CHALLENGE**：长期常驻，无起止日期，只按 Challenge 积分打分（cumulative，无负分），Gold 10000 分 → Consultant 邀请。这是主线。
- **PERFORMANCE**：限时（4-8 周），按提交 alpha 的实际 IS/OS 表现排名，通常有明确主题（Python、AI 生成、Super Alpha、高容量、数据创造等）。这是活动线，冠军多有奖金或直接顾问 offer。

### Q: 用户 REDACTED_UID 账号的注册与激活状态？
A:
- **User ID**: REDACTED_UID
- **Full Name**: REDACTED_NAME
- **Country**: CN
- **注册日期**: 2026-06-02
- **实名认证**: verified=true, approved=true (2026-06-02 当天完成)
- **Onboarding**: QUESTIONNAIRE_RECEIVED（问卷阶段）
- **推荐来源**: Individual referral (campaign="Brain")
- **University**: not applicable（非在校生路径）
- **登录方式**: HTTPBasicAuth (email + password)，API 根路径 `https://api.worldquantbrain.com/authentication`

