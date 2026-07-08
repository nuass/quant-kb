"""Replay the 2026-06-29 exam questions against local kb_server."""
import json
import requests

BASE = "http://127.0.0.1:8500"

SINGLES = [
    {
        "q": "BRAIN 处理盈亏时对利润与亏损分别如何处理（恒定 booksize）?",
        "opts": ["A. 利润复利再投资", "B. 盈亏都不影响下一日", "C. 亏损直接缩减 booksize", "D. 利润不再投资，亏损由注入现金补足"],
        "gold": "B",
    },
    {
        "q": "Challenge 分数刷新时间与负分规则是?",
        "opts": ["A. 每小时刷新；可能扣分", "B. 实时刷新；分数会衰减", "C. 每日 3 AM EST 刷新；没有负分，分数不会下降", "D. 每周刷新；可能扣分"],
        "gold": "C",
    },
    {
        "q": "BRAIN 的 In-Sample（IS）模拟周期及其滚动方式是?",
        "opts": ["A. 5 年 IS，从 7 年前开始到 2 年前结束", "B. 10 年且对所有用户开放", "C. 仅最近 1 年", "D. 固定 2016-2021，不更新"],
        "gold": "A",
    },
    {
        "q": "对于普通用户，BRAIN 的 In-Sample（IS）模拟窗口为:",
        "opts": ["A. 5 年", "B. 10 年", "C. 3 年", "D. 7 年"],
        "gold": "A",
    },
    {
        "q": "zscore(x) 与 ts_zscore(x, d) 的核心区别在于:",
        "opts": [
            "A. zscore 内部应用了排名变换；ts_zscore 没有",
            "B. zscore 仅适用于价格数据；ts_zscore 适用于任意数据",
            "C. zscore 默认使用 252 天窗口；ts_zscore 默认使用 60 天窗口",
            "D. zscore 是截面操作（对某一天内所有股票标准化）；ts_zscore 是时序操作（对某只股票跨 d 天标准化）",
        ],
        "gold": "D",
    },
    {
        "q": "以下哪种 Alpha 构造方式最容易导致过拟合（Overfitting）?",
        "opts": [
            "A. 使用简单的价格动量信号",
            "B. 使用市场中性化",
            "C. 设置 Decay = 10",
            "D. 在 IS 期内反复调整参数直到 Sharpe 达到最高",
        ],
        "gold": "D",
    },
    {
        "q": "以下哪种修改最有可能在不显著改变 Alpha 逻辑的情况下降低换手率?",
        "opts": [
            "A. 增大 Truncation 参数",
            "B. 将 Neutralization 改为 None",
            "C. 将 Delay-1 改为 Delay-0",
            "D. 增大 Decay 参数",
        ],
        "gold": "D",
    },
    {
        "q": "在 BRAIN 中，以下哪种做法属于违规行为?",
        "opts": [
            "A. 使用 BRAIN 提供的示例 Alpha 作为起点加以改进",
            "B. 与其他平台用户私下共享自己的 Alpha 代码",
            "C. 参考公开的量化金融论文构建 Alpha",
            "D. 在不同参数设置下测试同一 Alpha 思路",
        ],
        "gold": "B",
    },
]

SHORTS = [
    {
        "q": "结合《How BRAIN platform works》的知识, 用一句话概括 Alpha 在 BRAIN 中把输入数据转换成了什么?",
        "gold": "经过 Neutralization → Normalization 最终转换成决定每只股票投资金额的权重（Weight）",
    },
    {
        "q": "BRAIN 的数据字段分为哪几种类别？逐一说明其结构差异及在表达式中的使用要求。",
        "gold": "Data Set（数据集）/ Data Field（数据字段）/ Group Data Field（分组数据字段）",
    },
    {
        "q": "设 Decay=3，用 decay_linear 权重写出今天、昨天、前天三日权重各占的比例。",
        "gold": "今 3/6=1/2，昨 2/6=1/3，前 1/6",
    },
    {
        "q": "为什么平台会鼓励大家提交所有 data field 来自同一个 data set 的 alpha?",
        "gold": "同 data set 内字段相关度高、过拟合概率低；平台给这种 alpha 新 label 并放宽 letter testing 要求",
    },
]


def ask_single(q, opts):
    r = requests.post(
        f"{BASE}/api/v1/brain-kb/exam",
        json={"question": q, "options": opts, "type": "single", "include_rationale": True, "use_web": True},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()


def ask_short(q):
    r = requests.post(
        f"{BASE}/api/v1/brain-kb/query",
        json={"question": q, "top_k": 3, "use_web": True},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()


def main():
    single_hits = 0
    print("=" * 70)
    print("单选 8 道")
    print("=" * 70)
    for i, item in enumerate(SINGLES, 1):
        try:
            d = ask_single(item["q"], item["opts"])
            ans = d.get("answer", "").strip().upper()[:1]
            ok = "✅" if ans == item["gold"] else "❌"
            if ans == item["gold"]:
                single_hits += 1
            src = d.get("primary_source", "?")
            top_kb = d.get("kb_hits", [{}])[0].get("similarity", 0)
            rat = d.get("parsed", {}).get("rationale", "")[:200]
            print(f"{ok} 第{i}题  预期={item['gold']}  KB={ans}  primary={src}  top_kb_sim={top_kb}")
            print(f"   Q: {item['q'][:80]}")
            print(f"   理由: {rat}")
            print()
        except Exception as e:
            print(f"❌ 第{i}题 error: {e}")

    print("=" * 70)
    print(f"单选正确率: {single_hits}/8 = {single_hits/8*100:.0f}%")
    print("=" * 70)
    print()
    print("=" * 70)
    print("问答 4 道")
    print("=" * 70)
    for i, item in enumerate(SHORTS, 1):
        try:
            d = ask_short(item["q"])
            src = d.get("source", "?")
            ans = (d.get("answer") or "")[:600]
            hits = d.get("sources", [])
            top = hits[0] if hits else {}
            print(f"— 第{i}题  primary={src}  top_kb={top.get('title','')[:60]} sim={top.get('similarity','')}")
            print(f"   Q: {item['q'][:80]}")
            print(f"   官方答案要点: {item['gold']}")
            print(f"   KB 答案:")
            for line in ans.split("\n"):
                print(f"     {line}")
            print()
        except Exception as e:
            print(f"— 第{i}题 error: {e}")


if __name__ == "__main__":
    main()
