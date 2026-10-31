"""元规则真值加载与校验（META-RULE-018 / META-RULE-022）"""
import json
import os

RULES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules")

META_RULE_FILES = {
    "META-RULE-018": "META-RULE-018.json",
    "META-RULE-022": "META-RULE-022.json",
}


class MetaRuleRegistry:
    """元规则注册表：真值唯一、不可覆盖、不可稀释"""

    def __init__(self, rules: dict):
        self.rules = rules
        self._verify()

    def _verify(self):
        for rid, r in self.rules.items():
            assert r.get("rule_id") == rid, f"规则ID不一致: {rid}"
            assert r.get("rule_type") == "meta_law", f"非元法则: {rid}"
            if r.get("disable_override") is not True:
                assert r.get("priority") in ("HIGHEST", "HIGH"), f"优先级不足: {rid}"

    def get(self, rule_id: str) -> dict:
        return self.rules[rule_id]

    def is_hard(self, rule_id: str) -> bool:
        return self.rules[rule_id].get("disable_override") is True

    def ids(self) -> list:
        return list(self.rules.keys())


def load_meta_rules(rules_dir: str = RULES_DIR) -> MetaRuleRegistry:
    rules = {}
    for rid, fname in META_RULE_FILES.items():
        with open(os.path.join(rules_dir, fname), encoding="utf-8") as f:
            rules[rid] = json.load(f)
    return MetaRuleRegistry(rules)
