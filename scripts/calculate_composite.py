import argparse

def main():
    parser = argparse.ArgumentParser(description="Calculate Composite Routing Scores based on Spider dev set.")
    parser.add_argument("--model1_easy", type=float, required=True, help="Accuracy of Model 1 on Easy queries (0.0 to 1.0 or 0 to 100)")
    parser.add_argument("--model2_medium", type=float, required=True, help="Accuracy of Model 2 on Medium queries")
    parser.add_argument("--model2_hard", type=float, required=True, help="Accuracy of Model 2 on Hard queries")
    parser.add_argument("--model2_extra", type=float, required=True, help="Accuracy of Model 2 on Extra Hard queries")
    
    args = parser.parse_args()
    
    # Spider dev set counts
    counts = {
        "easy": 248,
        "medium": 446,
        "hard": 174,
        "extra": 166,
        "total": 1034
    }
    
    # Normalize percentages to decimals if necessary
    m1_e = args.model1_easy / 100 if args.model1_easy > 1.0 else args.model1_easy
    m2_m = args.model2_medium / 100 if args.model2_medium > 1.0 else args.model2_medium
    m2_h = args.model2_hard / 100 if args.model2_hard > 1.0 else args.model2_hard
    m2_ex = args.model2_extra / 100 if args.model2_extra > 1.0 else args.model2_extra
    
    # Calculate
    easy_correct = counts["easy"] * m1_e
    medium_correct = counts["medium"] * m2_m
    hard_correct = counts["hard"] * m2_h
    extra_correct = counts["extra"] * m2_ex
    
    total_correct = easy_correct + medium_correct + hard_correct + extra_correct
    composite_accuracy = (total_correct / counts["total"]) * 100
    
    print("\n==========================================")
    print("COMPOSITE ROUTING CALCULATION")
    print("==========================================")
    print(f"Easy Routing (Model 1): {m1_e * 100:.1f}%")
    print(f"Medium Routing (Model 2): {m2_m * 100:.1f}%")
    print(f"Hard Routing (Model 2): {m2_h * 100:.1f}%")
    print(f"Extra Hard Routing (Model 2): {m2_ex * 100:.1f}%")
    print("------------------------------------------")
    print(f"Total Correct: {total_correct:.2f} / {counts['total']}")
    print(f"OVERALL COMPOSITE ACCURACY: {composite_accuracy:.2f}%")
    print("==========================================\n")

if __name__ == "__main__":
    main()
