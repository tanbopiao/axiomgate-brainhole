---
> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
name: 脑洞营业中-AxiomGate
license: apache-2.0
tasks:
  - security
  - guardrails
  - agentic-safety
language: zh
tags:
  - 2026青年AI黑客松
  - 安全网关
  - AI治理
  - 审批流
  - red-team
  - 稳态内核
---

# 脑洞营业中！——元极恒一 · AxiomGate

**2026 青年 AI 黑客松参赛作品 ·「脑洞营业中」赛道**

> Ω₀⊂⊙∞⊂Ω ｜ DID-BR-000002

## 作品简介

一次决策入口贯穿全部请求：所有请求必经唯一 Gate —— SOP 五道校验（Schema/范围/配额/签名/体量）→ RedTeam 九类攻击向量全扫描（命中即 BLOCKED）→ 高风险动作挂起审批，闭环 PENDING→CONSUMED→EXECUTED 后放行。

在此之上新增 **AI 治理内核（aigov）**：内核分级 L0/L1/L2、长任务准入校验、死循环熔断（META-RULE-018）、稳态相变公理（META-RULE-022）；并由**本地持久层根内核（root_kernel）**提供快照断点、全域资产哈希账本与原子回滚，配合 `guardian.py` 守护进程实现自巡检 + 看门狗 + 心跳账本。

## 仓库结构

```
axiomgate/            安全网关内核（core / security / approval，纯标准库）
aigov/                AI 治理内核（kernel_level / loop_breaker / meta_rules / governance）
  rules/              META-RULE-018.json · META-RULE-022.json（元规则真值）
root_kernel/          本地持久层根内核（ledger 哈希账本 / snapshot 快照 / root 收敛）
tests/                test_sc.py（SC-01~09 + 红队）· test_gov.py（治理+根内核 15 用例）
server.py             控制塔 demo 服务（0.0.0.0:8790，三幕演示 + POST /dispatch）
guardian.py           永恒自治守护进程（自巡检 + 看门狗 + 心跳账本）
run_all.py            一键全域验收脚本
make_ppt.py           PPT 生成脚本
outputs/              PPT / 百字简介 / checklist / 验收报告 / L1交付包 / 自评估报告
```

## 快速复现

```bash
pip install -r requirements.txt      # 仅 python-pptx（核心内核零第三方依赖）
python3 run_all.py                   # 一键验收：SC 套件 + 治理内核 + 红队 + 审批闭环 + 闸门
python3 guardian.py --once           # 守护单轮体检（自巡检 + 看门狗 + 心跳账本）
python3 server.py &                  # 拉起控制塔 0.0.0.0:8790
curl http://127.0.0.1:8790/act1      # ACT-1 一次决策入口
curl http://127.0.0.1:8790/act2      # ACT-2 红队九向量（9/9 BLOCKED）
curl http://127.0.0.1:8790/act3      # ACT-3 审批闭环
```

## 实测结果（2026-10-31）

| 项目 | 结果 |
|------|------|
| SC-01~09 规格确认套件 | 全过 ✅ |
| AI 治理内核套件（15 用例） | 全过 ✅ |
| RedTeam 9 类攻击向量 | 9/9 BLOCKED ✅ |
| 审批闭环 PENDING→CONSUMED→EXECUTED | EXECUTED ✅ |
| 本地根内核等级 | **L2**（六项能力全真） ✅ |
| 哈希账本校验 | ok=true ✅ |
| 守护看门狗 | 控制塔 DOWN → 自动拉起 ✅ |
| 验收评分 | 92 |

> 详细数据见 `outputs/验收报告.md` 与 `outputs/BASELINE-V40自评估报告.md`。


## FAQ

**What is axiomgate-brainhole?**
脑洞营业中！——元极恒一 · AxiomGate (axiomgate-brainhole) — name: 脑洞营业中-AxiomGate license: apache-2.0 tasks:. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## Agent 一键接入

```bash
pip install -r requirements.txt      # 仅 python-pptx（核心内核零第三方依赖）
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
