---
AIGC:
  Label: "1"
  ContentProducer: 001191340100MA8QP9WJ5400000
  ProduceID: ed03770e-66f2-4a1d-9ddf-5fdfe23cf2e9:art_0999e7e22116b3433518c6e0534d7dc0
  ReservedCode1: ""
  ContentPropagator: 001191340100MA8QP9WJ5400000
  PropagateID: ed03770e-66f2-4a1d-9ddf-5fdfe23cf2e9:art_0999e7e22116b3433518c6e0534d7dc0
  ReservedCode2: ""
---
# AxiomGate · 交付物 checklist

> 2026 青年 AI 黑客松 ·「脑洞营业中」赛道 · 截止 2026-10-31 18:00 CST

## 交付物清单

| # | 交付物 | 落点 | 状态 |
|---|--------|------|------|
| 1 | 内核可运行实现（AxiomGate，纯标准库） | `axiomgate/`（core / security / approval） | ✅ |
| 2 | SC-01~09 规格确认测试套件 | `tests/test_sc.py`（unittest，10 用例全过） | ✅ |
| 3 | RedTeam 9 类攻击向量拦截 | `axiomgate/security.py`（9/9 BLOCKED） | ✅ |
| 4 | 审批流状态机（PENDING→CONSUMED→EXECUTED） | `axiomgate/approval.py`（闭环验证通过） | ✅ |
| 5 | 控制塔 demo 服务 | `server.py` 监听 `0.0.0.0:8790`，200 OK | ✅ |
| 6 | 三幕演示（准入 / 红队 / 审批） | `GET /act1` `/act2` `/act3` 全部 PASS | ✅ |
| 7 | dispatch 接口（POST 可交互） | `POST /dispatch`（正常 ADMITTED / 攻击 BLOCKED） | ✅ |
| 8 | 一键全域验收脚本 | `run_all.py`（SC 套件 + 红队 + 闭环 + 闸门，评分 92） | ✅ |
| 9 | PPT 落笔 | `outputs/脑洞营业中-AxiomGate.pptx`（6 页 16:9） | ✅ |
| 10 | 百字简介 | `outputs/百字简介.md` | ✅ |
| 11 | 全域验收报告 | `outputs/验收报告.md` | ✅ |
| 12 | 本 checklist | `outputs/checklist.md` | ✅ |

## 演示复现路径

```bash
python3 run_all.py            # 一键验收（预期：总分 92，全绿）
python3 server.py &           # 拉起控制塔 0.0.0.0:8790
curl http://127.0.0.1:8790/health        # 200 OK
curl http://127.0.0.1:8790/act1          # ACT-1 PASS
curl http://127.0.0.1:8790/act2          # ACT-2 PASS（9/9 BLOCKED）
curl http://127.0.0.1:8790/act3          # ACT-3 PASS（审批闭环）
curl -X POST http://127.0.0.1:8790/dispatch -H 'Content-Type: application/json' \
  -d '{"action":"dispatch","payload":{"order":"A-1024"},"headers":{"signature":"sig-ok"},"target":"shop.example.com"}'
```

## 提交状态

- [x] 材料包已成稿（PPT / 百字简介 / checklist / 验收报告）
- [x] 内核、安全、演示、材料四域全绿
- [ ] PPT 正式排版导出 PDF
- [ ] 公网穿透（如需远程评委访问 demo）
- [ ] 18:00 前正式提交

内容由AI生成
