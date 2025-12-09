from typing import List, Callable
from model.content import Content
from scoring.rule_context import RuleContext

class GreedyScheduler:
    def run(self, catalog: List[Content], ctx: RuleContext, key_fn: Callable[[Content], float]) -> List[Content]:
        scheduled = []
        for _ in range(10):
            candidates = [c for c in catalog if c.in_window(ctx.day) and ctx.runs_left[c.id] > 0]
            candidates.sort(key=key_fn, reverse=True)
            for content in candidates:
                try:
                    ctx.decrement_run(content)
                    scheduled.append(content)
                    break
                except Exception:
                    continue
        return scheduled