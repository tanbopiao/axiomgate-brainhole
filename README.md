---
name: 脑洞营业中-AxiomGate
license: apache-2.0
tasks:
  - security
  - guardrails
  - agentic-safety
language: zh
tags:
  - 黑客松
  - 2026青年AI黑客松
  - 安全网关
  - 审批流
  - red-team
dataset_info:
  - config_name: default
    splits:
      - name: demo_events
        num_examples: 14
---

# 脑洞营业中！——元极恒一 · AxiomGate

**2026 青年 AI 黑客松参赛作品 ·「脑洞营业中」赛道**

## 作品简介

一次决策入口贯穿全部请求：所有请求必经唯一 Gate —— SOP 五道校验（Schema/范围/配额/签名/体量）→ RedTeam 九类攻击向量全扫描（命中即 BLOCKED）→ 高风险动作挂起审批，闭环 PENDING→CONSUMED→EXECUTED 后放行。SC-01~09 全过，红队 9/9 拦截，验收评分 92，`dispatch_admission=OPEN`。

## 仓库结构

```
axiomgate/            内核（core / security / approval，纯 Python 标准库）
tests/test_sc.py      SC-01~09 规格确认套件 + RedTeam 套件（unittest）
server.py             控制塔 demo 服务（0.0.0.0:8790，三幕演示 + POST /dispatch）
run_all.py            一键全域验收脚本
make_ppt.py           PPT 生成脚本
outputs/              PPT / 百字简介 / checklist / 验收报告
demo_snapshot.json    三幕演示结果快照（实测证据）
```

## 快速复现

```bash
pip install -r requirements.txt   # 仅 python-pptx（PPT 生成用）
python3 run_all.py                # 一键验收：SC 套件 + 红队 + 审批闭环 + 闸门
python3 server.py &               # 拉起控制塔 0.0.0.0:8790
curl http://127.0.0.1:8790/act1   # ACT-1 一次决策入口
curl http://127.0.0.1:8790/act2   # ACT-2 红队九向量（9/9 BLOCKED）
curl http://127.0.0.1:8790/act3   # ACT-3 审批闭环
```

## 验收结果（2026-10-31 实测）

| 项目 | 结果 |
|------|------|
| SC-01~09 规格确认套件 | 全过 ✅ |
| RedTeam 9 类攻击向量 | 9/9 BLOCKED ✅ |
| 审批闭环 PENDING→CONSUMED→EXECUTED | EXECUTED ✅ |
| dispatch_admission | OPEN ✅ |
| 验收评分 | 92 |

> 详细数据见 `outputs/验收报告.md` 与 `demo_snapshot.json`。
