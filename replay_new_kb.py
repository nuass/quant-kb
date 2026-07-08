"""测试新加入的 A/B/C/G/E 章节命中率。"""
import requests

BASE = "http://127.0.0.1:8500"

TESTS = [
    # A. Vector operators
    ("vec_ir(x) 在 BRAIN 中的定义是什么？", None, "Information Ratio"),
    ("vec_powersum 默认 constant 是多少？", None, "2"),
    # A. Group operators
    ("group_rank 与 rank 的区别？", None, "组内"),
    ("densify() 的作用？", None, "空组"),
    # B. Datasets
    ("BRAIN USA/TOP3000/delay=1 环境下一共有多少个可用 dataset？", None, "14"),
    ("fundamental6 数据集包含多少个字段？主要内容是什么？", None, "886"),
    ("analyst4 数据集覆盖率和字段数分别是多少？", None, "1324"),
    # C. Categories
    ("BRAIN 的 data category 分为哪 7 大类？哪一类的 valueScore 最高？", None, "model"),
    # G. 考纲
    ("BRAIN 上一个可提交的 alpha 需要通过的 7 大 check 是什么？", None, "Sharpe"),
    ("BRAIN Consultant 分为哪几个等级？分别对应多少 Challenge 积分？", None, "10000"),
    ("Consultant 顾问每天 base pay 上限是多少美元？由几部分组成？", None, "120"),
    ("Super Alpha 权限需要累计提交多少个 alpha 后才开通？turnover 要求？", None, "100"),
    # G. Overfitting
    ("BRAIN alpha 的 5 个 Grade 分别是什么？Excellent 的门槛？", None, "Excellent"),
    # E. Events
    ("BRAIN 平台的 IQC 是什么？", None, "Quant Championship"),
    # Single choice - operator
    (
        "以下哪个 operator 用于将 vector data field 聚合成 matrix 时取『元素绝对值之和』？",
        ["A. vec_avg", "B. vec_norm", "C. vec_ir", "D. vec_range"],
        "B",
    ),
    (
        "USA/TOP3000/delay=1 下字段数最多的 dataset 是？",
        ["A. fundamental6", "B. analyst4", "C. news12", "D. option8"],
        "B",
    ),
]


def ask_short(q):
    r = requests.post(
        f"{BASE}/api/v1/brain-kb/query",
        json={"question": q, "top_k": 3, "use_web": False},
        timeout=120,
    )
    return r.json()


def ask_single(q, opts):
    r = requests.post(
        f"{BASE}/api/v1/brain-kb/exam",
        json={"question": q, "options": opts, "type": "single", "include_rationale": True, "use_web": False},
        timeout=120,
    )
    return r.json()


def main():
    total = ok = 0
    for q, opts, keyword in TESTS:
        total += 1
        try:
            if opts:
                d = ask_single(q, opts)
                ans = (d.get("answer") or "").strip().upper()[:1]
                src = d.get("primary_source", "?")
                top_kb = d.get("kb_hits", [{}])[0]
                sim = top_kb.get("similarity", 0)
                title = top_kb.get("title", "")[:60]
                good = ans == keyword.upper()[:1]
                mark = "✅" if good else "❌"
                if good: ok += 1
                print(f"{mark} [SINGLE] gold={keyword}  KB={ans}  src={src}  top_sim={sim:.3f}  {title}")
                print(f"     Q: {q[:80]}")
            else:
                d = ask_short(q)
                src = d.get("source", "?")
                ans = (d.get("answer") or "")[:400]
                hits = d.get("sources", [])
                top = hits[0] if hits else {}
                sim = top.get("similarity", 0)
                title = top.get("title", "")[:60]
                good = keyword.lower() in ans.lower() or keyword in ans
                mark = "✅" if good else "❌"
                if good: ok += 1
                print(f"{mark} [SHORT ] keyword={keyword}  src={src}  top_sim={sim:.3f}  {title}")
                print(f"     Q: {q[:80]}")
                print(f"     A: {ans[:150]}")
        except Exception as e:
            print(f"❌ error: {e}")
        print()
    print("=" * 70)
    print(f"命中率: {ok}/{total} = {ok/total*100:.0f}%")


if __name__ == "__main__":
    main()
