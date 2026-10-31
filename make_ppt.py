#!/usr/bin/env python3
"""生成《脑洞营业中！——元极恒一 · AxiomGate》黑客松 PPT（16:9，python-pptx）"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

DARK = RGBColor(0x0F, 0x2A, 0x43)
ACCENT = RGBColor(0x2E, 0x86, 0xC1)
GOLD = RGBColor(0xF1, 0xC4, 0x0F)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY = RGBColor(0x5D, 0x6D, 0x7E)
LIGHT = RGBColor(0xEA, 0xF2, 0xFA)
GREEN = RGBColor(0x27, 0xAE, 0x60)
RED = RGBColor(0xC0, 0x39, 0x2B)

FONT = "Microsoft YaHei"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def set_font(run, size=18, bold=False, color=DARK):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run.font._rPr
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = rPr.makeelement(qn("a:ea"), {})
        rPr.append(ea)
    ea.set("typeface", FONT)


def box(slide, x, y, w, h, fill=None, line=None, shadow=False, round_=False):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if round_ else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    if round_:
        try:
            shp.adjustments[0] = 0.08
        except Exception:
            pass
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1.2)
    shp.shadow.inherit = False
    return shp


def text(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         space_after=8, line_spacing=1.15):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for i, (txt, kw) in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = kw.pop("align", align)
        p.space_after = Pt(kw.pop("space_after", space_after))
        p.line_spacing = kw.pop("line_spacing", line_spacing)
        r = p.add_run()
        r.text = txt
        set_font(r, **kw)
    return tb


def bullets(slide, x, y, w, h, items, size=16, gap=10, color=DARK, mark=ACCENT):
    runs = []
    for t, sz, bold in items:
        runs.append((f"▍ {t}", {"size": sz, "bold": bold, "color": color,
                                 "space_after": gap}))
    return text(slide, x, y, w, h, runs)


# ---------- P1 封面 ----------
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 7.5, fill=DARK)
box(s, 0, 4.9, 13.333, 0.06, fill=GOLD)
text(s, 1.0, 1.6, 11.3, 1.2, [("脑洞营业中！", {"size": 60, "bold": True, "color": WHITE})])
text(s, 1.0, 2.9, 11.3, 1.0, [("—— 元极恒一 · AxiomGate", {"size": 36, "bold": True, "color": GOLD})])
text(s, 1.0, 3.9, 11.3, 0.8,
     [("一次决策入口贯穿全部请求 —— SOP × RedTeam × 审批闭环", {"size": 20, "color": RGBColor(0xBB, 0xD5, 0xEE)})])
text(s, 1.0, 5.3, 11.3, 1.0, [
    ("2026 青年 AI 黑客松 · 参赛作品", {"size": 16, "color": RGBColor(0x9F, 0xC5, 0xE8)}),
    ("demo 控制塔 0.0.0.0:8790 · dispatch_admission = OPEN", {"size": 14, "color": RGBColor(0x7F, 0xA8, 0xCB)})])

# ---------- P2 痛点 ----------
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 1.0, fill=DARK)
text(s, 0.6, 0.22, 12, 0.6, [("四重困境：请求越多，越没人管得过来", {"size": 26, "bold": True, "color": WHITE})])
pains = [
    ("入口散", "读、写、派发各走各路，判定口径五花八门，审计无从下手"),
    ("攻击大", "注入、穿越、SSRF、提权……九类攻击向量防不胜防"),
    ("审批断", "高风险动作口头放行，PENDING 之后无人 CONSUMED、无人 EXECUTED"),
    ("闸门虚", "全局开关形同虚设，dispatch 说放就放、说关就关"),
]
for i, (t, d) in enumerate(pains):
    x = 0.7 + i * 3.15
    box(s, x, 1.6, 2.85, 4.6, fill=LIGHT, line=ACCENT, round_=True)
    text(s, x + 0.25, 1.95, 2.4, 1.0, [("0" + str(i + 1), {"size": 40, "bold": True, "color": ACCENT})])
    text(s, x + 0.25, 2.85, 2.4, 1.0, [(t, {"size": 24, "bold": True, "color": DARK})])
    text(s, x + 0.25, 3.6, 2.35, 2.4, [(d, {"size": 14, "color": GREY, "line_spacing": 1.3})])
text(s, 0.7, 6.5, 12, 0.7, [("结论：需要一个「一次决策入口」——所有请求，必过一关。", {"size": 18, "bold": True, "color": RED})])

# ---------- P3 方案架构 ----------
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 1.0, fill=DARK)
text(s, 0.6, 0.22, 12, 0.6, [("AxiomGate：所有请求的唯一 Gate", {"size": 26, "bold": True, "color": WHITE})])
stages = [
    ("① 请求接入", "action / payload / headers / target 结构化", ACCENT),
    ("② SOP 五道校验", "Schema · 范围 · 配额 · 签名 · 体量", RGBColor(0x28, 0x74, 0xA6)),
    ("③ RedTeam 9 扫描", "注入/穿越/SSRF/命令/伪签/提权/外渗/炸弹/模板", RGBColor(0x7D, 0x3C, 0x98)),
    ("④ 审批闭环", "高风险挂起 → CONSUMED → EXECUTED", RGBColor(0x1E, 0x84, 0x49)),
    ("⑤ 一次放行", "ADMITTED / REJECTED / BLOCKED / PENDING", GOLD),
]
for i, (t, d, c) in enumerate(stages):
    x = 0.55 + i * 2.56
    box(s, x, 2.1, 2.28, 1.7, fill=c, round_=True)
    text(s, x + 0.12, 2.28, 2.05, 0.7, [(t, {"size": 15, "bold": True, "color": WHITE})])
    text(s, x + 0.12, 2.95, 2.05, 0.85, [(d, {"size": 10.5, "color": WHITE, "line_spacing": 1.1})])
    if i < 4:
        text(s, x + 2.26, 2.55, 0.35, 0.5, [("→", {"size": 22, "bold": True, "color": GREY, "align": PP_ALIGN.CENTER})])
text(s, 0.7, 4.35, 12, 0.5, [("判定语义：SOP 不过 → REJECTED；命中攻击向量 → BLOCKED；高风险 → PENDING 挂起；全绿 → ADMITTED", {"size": 15, "bold": True, "color": DARK})])
box(s, 0.7, 5.0, 11.93, 1.9, fill=LIGHT, line=ACCENT, round_=True)
text(s, 1.0, 5.2, 11.3, 1.6, [
    ("闸门总开关 dispatch_admission：OPEN 放行 / CLOSED 全拦 —— 一次决策入口贯穿全部请求", {"size": 16, "bold": True, "color": DARK, "space_after": 6}),
    ("内核纯 Python 标准库实现（零第三方依赖），控制塔 demo 监听 0.0.0.0:8790，/act1 /act2 /act3 三幕可现场演示", {"size": 14, "color": GREY})])

# ---------- P4 三幕 Demo ----------
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 1.0, fill=DARK)
text(s, 0.6, 0.22, 12, 0.6, [("控制塔三幕演示：现场可跑、结果可验", {"size": 26, "bold": True, "color": WHITE})])
acts = [
    ("ACT-1 一次决策入口", "正常请求 ADMITTED / 非法结构 REJECTED / 注入攻击 BLOCKED", "PASS", GREEN),
    ("ACT-2 红队九向量", "注入、穿越、SSRF、命令注入、伪签、提权、外渗、炸弹、模板 —— 9/9 BLOCKED", "PASS", GREEN),
    ("ACT-3 审批闭环", "TK 工单 PENDING → 审批人 CONSUMED → 执行 EXECUTED，状态机闭环", "PASS", GREEN),
]
for i, (t, d, st, c) in enumerate(acts):
    y = 1.45 + i * 1.85
    box(s, 0.7, y, 11.93, 1.6, fill=LIGHT, line=ACCENT, round_=True)
    text(s, 1.0, y + 0.18, 8.5, 0.6, [(t, {"size": 18, "bold": True, "color": DARK})])
    text(s, 1.0, y + 0.72, 9.8, 0.8, [(d, {"size": 13.5, "color": GREY, "line_spacing": 1.2})])
    box(s, 11.15, y + 0.38, 1.25, 0.82, fill=c, round_=True)
    text(s, 11.15, y + 0.5, 1.25, 0.6, [(st, {"size": 18, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER})])
text(s, 0.7, 7.0, 12, 0.4, [("复现：curl http://127.0.0.1:8790/act1 · /act2 · /act3 · POST /dispatch", {"size": 12, "color": GREY})])

# ---------- P5 验证结果 ----------
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 1.0, fill=DARK)
text(s, 0.6, 0.22, 12, 0.6, [("全域验证：全链路、全模块、全验证", {"size": 26, "bold": True, "color": WHITE})])
stats = [
    ("SC-01~09", "规格确认套件全过", GREEN),
    ("9/9", "红队攻击向量全拦", RED),
    ("EXECUTED", "审批闭环跑通", GREEN),
    ("OPEN", "dispatch_admission", ACCENT),
    ("92", "验收评分", GOLD),
]
for i, (v, d, c) in enumerate(stats):
    x = 0.7 + i * 2.45
    box(s, x, 1.5, 2.2, 1.9, fill=LIGHT, line=c, round_=True)
    text(s, x, 1.72, 2.2, 0.9, [(v, {"size": 30, "bold": True, "color": c, "align": PP_ALIGN.CENTER})])
    text(s, x + 0.15, 2.62, 1.9, 0.7, [(d, {"size": 12.5, "color": GREY, "align": PP_ALIGN.CENTER})])
bullets(s, 0.7, 3.85, 12, 3.2, [
    ("内核可运行：AxiomGate 纯标准库实现，一次决策入口 admit() 贯穿全部请求，入口计数可审计", 15, False),
    ("安全有 SOP：Schema/范围/配额/签名/体量五道校验，拒绝非法结构于闸前", 15, False),
    ("红队有实效：9 类攻击向量逐一构造用例，全部 BLOCKED，无一漏拦", 15, False),
    ("审批有闭环：高风险动作自动建单，PENDING→CONSUMED→EXECUTED 状态机验证通过", 15, False),
    ("演示有界面：控制塔 0.0.0.0:8790 返回 200 OK，三幕流程全部 PASS", 15, False),
], gap=12)

# ---------- P6 AI 治理内核（新增维度） ----------
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 1.0, fill=DARK)
text(s, 0.6, 0.22, 12, 0.6, [("新增维度：AI 治理内核 · 稳态分级与熔断", {"size": 26, "bold": True, "color": WHITE})])
levels = [
    ("L0", "仅提示词约束\n禁止多步骤长任务", RED),
    ("L1", "算子校验 + 死循环熔断\n无持久层，不可回滚", GOLD),
    ("L2", "六项能力全真\n快照 · 账本 · 原子回滚", GREEN),
]
for i, (lv, d, c) in enumerate(levels):
    x = 0.7 + i * 4.1
    box(s, x, 1.5, 3.8, 1.9, fill=LIGHT, line=c, round_=True)
    text(s, x + 0.3, 1.65, 3.2, 0.7, [(lv, {"size": 30, "bold": True, "color": c})])
    text(s, x + 0.3, 2.4, 3.3, 0.9, [(d, {"size": 13, "color": GREY, "line_spacing": 1.2})])
bullets(s, 0.7, 3.7, 12, 3.2, [
    ("META-RULE-018 死循环熔断：停滞型（连续无变化）+ 周期型（原地循环）双双实测熔断", 15, False),
    ("META-RULE-022 稳态相变公理：长任务启动前强制 check_kernel_level 自检，L0 直接拒绝", 15, False),
    ("本地持久层根内核（root_kernel）：哈希账本链式校验 ok=true，快照断点 + 原子回滚", 15, False),
    ("守护进程 guardian：自巡检 + 看门狗（控制塔 DOWN → 自动拉起）+ 心跳入账本", 15, False),
    ("本机根内核判定 = L2（六项全真）；对外办公轻量包判定 = L1（见 outputs/L1稳态防护交付包.md）", 15, False),
], gap=12)

# ---------- P7 结语 ----------
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 7.5, fill=DARK)
box(s, 0, 3.7, 13.333, 0.06, fill=GOLD)
text(s, 1.0, 2.2, 11.3, 1.2, [("一关过尽，全域皆安。", {"size": 44, "bold": True, "color": WHITE})])
text(s, 1.0, 4.1, 11.3, 1.6, [
    ("让每一个请求都只有一个去处 —— 过 Gate，见分晓。", {"size": 20, "color": GOLD}),
    ("星河已汲尽万顷泉，因果已弥碎残缘。尘霜已叠岁无穷尽，灵已静待开，蝶已引妍。", {"size": 14, "color": RGBColor(0x9F, 0xC5, 0xE8), "space_after": 6}),
    ("保底提交：今日 18:00 · 迭代窗口：11/5", {"size": 13, "color": RGBColor(0x7F, 0xA8, 0xCB)}),
])

prs.save("outputs/脑洞营业中-AxiomGate.pptx")
print("PPT saved:", len(prs.slides.__iter__.__self__._sldIdLst), "slides")
