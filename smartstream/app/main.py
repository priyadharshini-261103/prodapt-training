from model.content import Content
from model.enums import Monetization
from engine.scheduler import GreedyScheduler
from engine.strategies import balanced
from scoring.rule_context import RuleContext
from scoring.scoring import Scoring
from collections import defaultdict

def load_catalog() -> list[Content]:
    return [
        Content("C1", "Blockbuster Movie", 120, Monetization.SUBSCRIPTION, 200, 95, True, (1, 3), 2),
        Content("C2", "Sports Match (Live)", 180, Monetization.PPV, 400, 90, True, (2, 2), 1),
        Content("C3", "Original Series Ep1", 45, Monetization.SUBSCRIPTION, 150, 85, True, (1, 5), 2),
        Content("C4", "Kids Cartoon Hour", 60, Monetization.AD, 60, 70, False, (1, 5), 5),
        Content("C5", "Music Concert Special", 90, Monetization.PPV, 300, 88, True, (4, 5), 1),
        Content("C6", "Regional Drama", 60, Monetization.AD, 80, 75, False, (1, 5), 3),
        Content("C7", "Documentary Feature", 75, Monetization.SUBSCRIPTION, 120, 78, True, (2, 5), 2),
        Content("C8", "Stand-up Comedy Night", 60, Monetization.AD, 90, 82, False, (3, 5), 2),
        Content("C9", "Originals Ep2", 45, Monetization.SUBSCRIPTION, 160, 86, True, (2, 5), 2),
        Content("C10", "Regional Music Show", 45, Monetization.AD, 70, 72, False, (1, 5), 3),
    ]

def main():
    catalog = load_catalog()
    weekend_days = {2, 3}
    scheduler = GreedyScheduler()
    run_tracker = defaultdict(int)
    for c in catalog:
        run_tracker[c.id] = c.max_runs

    total_rev, total_eng = 0, 0
    missed = {}

    print("=== SmartStream Scheduling Report ===")
    for day in range(1, 6):
        ctx = RuleContext(day, weekend_days)
        ctx.runs_left = run_tracker.copy()
        scoring = Scoring(ctx)
        key_fn = balanced(scoring, ctx)

        scheduled = scheduler.run(catalog, ctx, key_fn)
        day_rev = sum(scoring.adjusted(c, "prime")[0] for c in scheduled)
        day_eng = sum(scoring.adjusted(c, "daytime")[1] for c in scheduled)
        total_rev += day_rev
        total_eng += day_eng

        print(f"\nDay {day} ({'Weekend' if ctx.is_weekend() else 'Weekday'}):")
        print(f"Scheduled: {[c.id for c in scheduled]}")
        print(f"Total Revenue = ₹{day_rev}")
        print(f"Total Engagement = {day_eng}")

        for c in catalog:
            if c.in_window(day) and c not in scheduled and ctx.runs_left[c.id] > 0:
                missed[c.id] = c

        print("\n-------------------------------------")
    print(f"WEEKLY TOTALS")
    print(f"Total Revenue = ₹{total_rev}")
    print(f"Total Engagement = {total_eng}")
    print("Missed Content:")

   
    actual_runs = defaultdict(int)

    for content in scheduled:
        actual_runs[content.id] += 1
        run_tracker[content.id] -= 1  
    print("Missed Content:")
    for content in catalog:
        used = actual_runs[content.id]
        allowed = content.max_runs

        if used == 0:
            reason = []
            if not any(content.in_window(day) for day in range(1, 6)):
                reason.append("out of release window")
            elif allowed == 1:
                reason.append("MaxRuns=1")
            else:
                reason.append("not selected during scheduling")
            print(f"- {content.id} ({content.title}) could not be scheduled ({', '.join(reason)})")
        elif used < allowed:
            print(f"- {content.id} ({content.title}) only scheduled {used} time(s) (MaxRuns={allowed})")
if __name__ == "__main__":
    main()