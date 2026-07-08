# 考试速查手册 — kb_server on :8500

**服务状态**（生成于本次开机）
- 进程 PID: `37221`
- 端口: `8500`
- 网页 UI: **http://127.0.0.1:8500/**  ← 打开就能用（有搜索答案 + 浏览知识库两个 Tab）
- 索引: 438 条自建 + 263 条 BRAIN 官方 = **701 条向量**
- 检索兜底级联: KB → BRAIN 官方 cache → Bing

---

## 一、直接开网页考

http://127.0.0.1:8500/ 打开，左边输入题目，右边"获取答案"。

---

## 二、命令行秒答（多选/填空/单选）

**单选**：
```bash
curl -s -X POST http://127.0.0.1:8500/api/v1/brain-kb/exam \
  -H 'Content-Type: application/json' \
  -d '{"question":"题干","options":["A. xxx","B. xxx","C. xxx","D. xxx"],"type":"single"}' \
  | python3 -c "import sys,json;print(json.load(sys.stdin)['answer'])"
```

**多选**（返回 "BC" 这种）：改 `"type":"multi"`

**判断题**（返回"正确"/"错误"）：改 `"type":"truefalse"`，去掉 options

**填空**（返回纯值）：改 `"type":"fill"`，去掉 options

**表达式**（返回 `ts_mean(volume,10)` 这种）：改 `"type":"expression"`

**要看推理理由**：加 `"include_rationale":true`

---

## 三、如果服务挂了怎么重启

```bash
# 检查是否活着
lsof -iTCP:8500 -sTCP:LISTEN

# 起服务
cd ~/dev/wq-brain/knowledge
ARK_API_KEY=ark-cd9575e3-5232-41c9-897c-574dba63e8c8-5d13e \
ARK_EMB_KEY=ark-cd9575e3-5232-41c9-897c-574dba63e8c8-5d13e \
nohup python3 kb_server.py > /tmp/kb_server.log 2>&1 &

# 看日志
tail -f /tmp/kb_server.log
```

---

## 四、常见故障

- **500 Internal Server Error** → 看 `/tmp/kb_server.log`，多半是 DNS 抖动，重试即可
- **答案是"知识库中未找到..."** → top-1 相似度低于 0.30，服务已经自动 fallback 到 BRAIN 官方 + Bing。答案照用，但记得复核
- **答案带"答案部分依赖模型自身知识，未经官方文档验证"** → 官方文档没覆盖，是 Bing 兜底 + 豆包总结，可信度打折

---

## 五、覆盖范围提醒（哪些考点会命中率高）

高命中率（命中相似度 > 0.7 常见）：
- Consultant / Super Alpha 通过阈值（Sharpe / Fitness / turnover / correlation）
- 平台设置（neutralization、universe、delay、truncation）
- FASTEXPR 常见 operator 用法
- 顾问收入结构、Base Pay、multiplier
- 数据字段大类（fnd6 / vector / matrix / options / analyst / sentiment）

中低命中率（可能要靠 Bing 兜底）：
- 具体 fnd6_* 字段的英文全名与业务含义（未抓 data field 详情页）
- 最新一个月的规则变动（官方 cache 未更新时间不明）
- 具体某位讲师的口头补充但没进蒸馏

---

**考试期间关掉这个 Claude 窗口没关系，服务是独立后台进程。**
