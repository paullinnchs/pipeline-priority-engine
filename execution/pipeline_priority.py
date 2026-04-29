import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "sample-pipeline.json"
OUTPUT_FILE = ROOT / "outputs" / "sample-pipeline-priority.md"


def score_opportunity(opp):
    score = 0
    reasons = []

    if opp["deal_size"] >= 100000:
        score += 30
        reasons.append("Large enterprise-sized opportunity")
    elif opp["deal_size"] >= 50000:
        score += 20
        reasons.append("Meaningful mid-market opportunity")
    else:
        score += 10
        reasons.append("Smaller but still active opportunity")

    if opp["stage"] in ["Negotiation", "Proposal"]:
        score += 25
        reasons.append("Late-stage opportunity")
    elif opp["stage"] == "Evaluation":
        score += 15
        reasons.append("Active evaluation stage")
    else:
        score += 10
        reasons.append("Earlier-stage opportunity")

    if opp["risk_level"] == "high":
        score += 20
        reasons.append("High-risk deal requiring attention")
    elif opp["risk_level"] == "medium":
        score += 10
        reasons.append("Moderate risk to monitor")

    if opp["days_since_activity"] >= 10:
        score += 15
        reasons.append("Stalled activity risk")
    elif opp["days_since_activity"] <= 3:
        score += 10
        reasons.append("Recent engagement")

    if not opp["next_step_defined"]:
        score += 15
        reasons.append("No clear next step defined")

    return score, reasons


def recommended_action(opp):
    if not opp["next_step_defined"]:
        return "Define next step immediately and confirm mutual action plan."
    if opp["risk_level"] == "high":
        return "Escalate deal review and identify risk mitigation plan."
    if opp["stage"] in ["Proposal", "Negotiation"]:
        return "Confirm decision process, timeline, and executive alignment."
    return "Continue discovery and validate business impact."


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        opportunities = json.load(file)

    ranked = []

    for opp in opportunities:
        score, reasons = score_opportunity(opp)
        ranked.append({
            "opportunity": opp["opportunity"],
            "deal_size": opp["deal_size"],
            "stage": opp["stage"],
            "score": score,
            "reasons": reasons,
            "recommended_action": recommended_action(opp)
        })

    ranked.sort(key=lambda item: item["score"], reverse=True)

    lines = ["# Pipeline Priority Report", ""]

    for index, opp in enumerate(ranked, start=1):
        lines.append(f"## {index}. {opp['opportunity']} — Priority Score: {opp['score']}")
        lines.append(f"**Deal Size:** ${opp['deal_size']:,}")
        lines.append(f"**Stage:** {opp['stage']}")
        lines.append("")
        lines.append("**Why this is prioritized:**")

        for reason in opp["reasons"]:
            lines.append(f"- {reason}")

        lines.append("")
        lines.append(f"**Recommended Action:** {opp['recommended_action']}")
        lines.append("")

    OUTPUT_FILE.parent.mkdir(exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        file.write("\n".join(lines))

    print(f"Pipeline priority report saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()