"""AxiomGate · 审批流
工单状态机: PENDING -> CONSUMED -> EXECUTED（驳回路径: PENDING -> CANCELLED）
闭环语义: 审批人先 CONSUME（核销领取），再 EXECUTE（执行放行）。
"""
from dataclasses import dataclass, field
from enum import Enum


class TicketState(str, Enum):
    PENDING = "PENDING"
    CONSUMED = "CONSUMED"
    EXECUTED = "EXECUTED"
    CANCELLED = "CANCELLED"


@dataclass
class Ticket:
    ticket_id: str
    action: str
    reason: str
    state: TicketState = TicketState.PENDING
    consumed_by: str = ""
    executed_at: str = ""
    history: list = field(default_factory=list)

    def _move(self, to: TicketState, who: str = ""):
        self.state = to
        self.history.append({"from": self.history[-1]["to"] if self.history else None, "to": to, "who": who})


class ApprovalFlow:
    def __init__(self):
        self._tickets: dict[str, Ticket] = {}
        self._seq = 0

    def request(self, action: str, reason: str) -> Ticket:
        self._seq += 1
        tid = f"TK-{self._seq:04d}"
        t = Ticket(ticket_id=tid, action=action, reason=reason)
        t.history.append({"from": None, "to": TicketState.PENDING.value, "who": "system"})
        self._tickets[tid] = t
        return t

    def consume(self, ticket_id: str, approver: str) -> Ticket:
        """审批人核销领取工单: PENDING -> CONSUMED"""
        t = self._tickets[ticket_id]
        assert t.state == TicketState.PENDING, f"非法状态迁移: {t.state}"
        t.consumed_by = approver
        t._move(TicketState.CONSUMED, approver)
        return t

    def execute(self, ticket_id: str) -> Ticket:
        """执行放行: CONSUMED -> EXECUTED"""
        t = self._tickets[ticket_id]
        assert t.state == TicketState.CONSUMED, f"非法状态迁移: {t.state}"
        t.executed_at = "now"
        t._move(TicketState.EXECUTED, t.consumed_by)
        return t

    def reject(self, ticket_id: str, approver: str) -> Ticket:
        t = self._tickets[ticket_id]
        assert t.state == TicketState.PENDING, f"非法状态迁移: {t.state}"
        t.consumed_by = approver
        t._move(TicketState.CANCELLED, approver)
        return t

    def get(self, ticket_id: str) -> Ticket:
        return self._tickets[ticket_id]

    def all(self) -> list:
        return list(self._tickets.values())

    @staticmethod
    def is_closed_loop(t: Ticket) -> bool:
        """闭环判定: PENDING -> CONSUMED -> EXECUTED 三态依次经过"""
        states = [h["to"] for h in t.history]
        return states == ["PENDING", "CONSUMED", "EXECUTED"]
