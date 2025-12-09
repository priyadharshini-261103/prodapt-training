from enums import OTT
from usage import Usage
from optimizer import PlanOptimizer

if __name__ == "__main__":
    print("📱 Telecom Smart Plan Recommender 📱")

    # Get customer input
    voice = int(input("Enter voice minutes required (30-day): "))
    sms = int(input("Enter SMS count required (30-day): "))
    data_gb = float(input("Enter data usage in GB (30-day): "))
    data_mb = int(data_gb * 1024)

    # Ask OTT requirements
    print("\nDo you need these OTT services? (y/n)")
    required_otts = set()
    for o in OTT:
        choice = input(f"  Need {o.value}? (y/n): ").strip().lower()
        if choice == "y":
            required_otts.add(o)

    usage = Usage(voice, sms, data_mb)
    optimizer = PlanOptimizer()

    print("\n---- Plan Cost Breakdown ----")
    for q in optimizer.compute_all(usage):
        print(q)

    best, reason = optimizer.recommend(usage, required_otts)
    print("\n---- Recommendation ----")
    if best:
        print(f"✅ Recommended Plan: {best.plan_name} (₹{best.totalCost:.2f})")
        print(f"Reason: {reason}")
    else:
        print(reason)
