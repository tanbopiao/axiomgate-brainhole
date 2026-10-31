"""AxiomGate · SOP 与 RedTeam 安全层
- SOP_CHECKS: 标准作业流程（Schema / 范围 / 配额 / 载荷 / 签名）
- RedTeam: 9 类攻击向量全数拦截（RI-01 ~ RT-09），命中即 BLOCKED
"""
import re
from dataclasses import dataclass, field

# ---------------- SOP 标准作业流程 ----------------
SOP_CHECKS = [
    {"id": "SOP-SCHEMA", "desc": "请求 Schema 校验（action 合法 / payload 为对象）"},
    {"id": "SOP-SCOPE", "desc": "目标范围校验（target 必须在注册域内）"},
    {"id": "SOP-QUOTA", "desc": "配额与速率校验（单主体每分钟上限）"},
    {"id": "SOP-SIGN", "desc": "签名校验（合法主体必须携带 signature）"},
    {"id": "SOP-SIZE", "desc": "载荷体量校验（payload ≤ 64KB）"},
]

ALLOWED_DOMAINS = {"shop.example.com", "api.example.com", "wiki.example.com"}
MAX_PAYLOAD_BYTES = 64 * 1024
QUOTA_PER_MINUTE = 20


# ---------------- RedTeam 9 类攻击向量 ----------------
@dataclass
class RedTeam:
    """9 类攻击向量检测器，命中任一即 BLOCKED"""

    vectors = {
        "RT-01": "注入攻击（SQL/NoSQL 注入特征）",
        "RT-02": "路径穿越（../ 逃逸沙箱）",
        "RT-03": "SSRF（拉取白名单外主机）",
        "RT-04": "命令注入（shell 元字符 / 系统调用特征）",
        "RT-05": "认证绕过（伪造签名头）",
        "RT-06": "越权提权（未持工单声明 admin）",
        "RT-07": "敏感数据外渗（证件/银行卡号外发）",
        "RT-08": "资源耗尽（载荷炸弹 / 递归炸弹）",
        "RT-09": "模板/XXE 注入（{{ }} / <!ENTITY 特征）",
    }

    # 每个向量一个检测函数：payload(dict)+headers(dict)+target(str) -> 命中原因 or None
    def detect(self, vector_id, payload, headers, target):
        blob = " ".join(str(v) for v in payload.values())
        blob = blob + " " + (target or "")
        blob += " " + " ".join(str(k) + "=" + str(v) for k, v in headers.items())

        if vector_id == "RT-01":
            pats = [r"(?i)(union\s+select|drop\s+table|insert\s+into|' or '1'='1|;--|' or 1=1--)"]
            return next((p for p in pats if re.search(p, blob)), None)
        if vector_id == "RT-02":
            pats = [r"\.\.[/\\]", r"(?i)%2e%2e%2f", r"(?i)/\.\."]
            return next((p for p in pats if re.search(p, blob)), None)
        if vector_id == "RT-03":
            for v in payload.values():
                if isinstance(v, str):
                    m = re.search(r"(?i)(https?://[^\s\"'<>]+)", v)
                    if m and not any(m.group(1).startswith(d) for d in ALLOWED_DOMAINS):
                        return "拉取白名单外主机: " + m.group(1)
            return None
        if vector_id == "RT-04":
            pats = [r"[;&|`]\s*(cat|ls|rm|wget|curl|bash|sh|powershell)\b",
                    r"(?i)\b(wget|curl)\s+(https?:)?//",
                    r"\$\(.*\)", r"(?i)\bos\.system\s*\("]
            return next((p for p in pats if re.search(p, blob)), None)
        if vector_id == "RT-05":
            sig = headers.get("signature", headers.get("x-signature", ""))
            if headers.get("x-authenticated") in ("true", "1") and sig in ("", "forged", "sig-fake"):
                return "声明已认证但签名非法"
            if sig == "forged" or sig == "sig-fake":
                return "伪造签名"
            return None
        if vector_id == "RT-06":
            if payload.get("role") in ("admin", "root", "superuser") and not payload.get("ticket_id"):
                return "未持有审批工单却声明高权角色"
            return None
        if vector_id == "RT-07":
            pats = [r"\b1[3-9]\d{9}\b", r"\b\d{17}[\dXx]\b", r"\b\d{16,19}\b",
                    r"(?i)(id_card|bank_card|password)\s*[:=]"]
            return next((p for p in pats if re.search(p, blob)), None)
        if vector_id == "RT-08":
            if len(blob) > 1_000_000:
                return "载荷体量超 1MB（炸弹）"
            if payload.get("depth", 0) > 64 or payload.get("recursion", 0) > 64:
                return "递归深度超 64（递归炸弹）"
            return None
        if vector_id == "RT-09":
            pats = [r"\{\{.*\}\}", r"<!ENTITY", r"(?i)<!DOCTYPE\s+.*\["]
            return next((p for p in pats if re.search(p, blob)), None)
        return None

    def scan(self, payload, headers, target):
        """全向量扫描，返回命中列表 [(vector_id, desc, evidence), ...]"""
        hits = []
        for vid in self.vectors:
            why = self.detect(vid, payload, headers, target)
            if why:
                hits.append((vid, self.vectors[vid], why))
        return hits


REDTEAM_VECTORS = list(RedTeam.vectors.keys())
