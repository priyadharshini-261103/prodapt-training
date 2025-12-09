def generate_ai_summary(report: dict) -> str:
    """
    Generate an AI-style executive summary from structured report data.
    This mimics what a GenAI model might produce in production.
    """

    summary_parts = []

    # --- Report type ---
    if "assessment" in report:
        summary_parts.append(f"Assessment '{report['assessment']}' conducted on {report.get('date','N/A')}.")
    elif "student" in report:
        summary_parts.append(f"Student Report for {report['student']} ({report.get('college','N/A')}).")
    elif "college" in report:
        summary_parts.append(f"College-level Report for {report['college']}.")
    else:
        summary_parts.append("General performance summary generated.")

    # --- Overall performance ---
    overall = report.get("overall_metrics") or report.get("section_scores") or {}
    if overall:
        score = overall.get("average_score") or overall.get("avg_score") or None
        if score is not None:
            if score >= 80:
                summary_parts.append(f"Strong performance overall with an average score of {score:.1f}%.")
            elif score >= 50:
                summary_parts.append(f"Moderate performance with an average score of {score:.1f}%.")
            else:
                summary_parts.append(f"Low performance with an average score of {score:.1f}%. Improvement required.")
    
    # --- Skill gaps & weaknesses ---
    skill_gaps = report.get("skill_gaps") or report.get("weaknesses") or {}
    if skill_gaps:
        if isinstance(skill_gaps, dict):
            weak_areas = [k for k,v in skill_gaps.items() if v]
        elif isinstance(skill_gaps, list):
            weak_areas = skill_gaps
        else:
            weak_areas = []
        if weak_areas:
            summary_parts.append(f"Identified weak areas include: {', '.join(weak_areas[:5])}.")
    
    # --- Strengths ---
    strengths = report.get("strengths") or {}
    if strengths:
        if isinstance(strengths, list):
            summary_parts.append(f"Key strengths: {', '.join(strengths[:5])}.")
    
    # --- Time analysis ---
    time_spent = report.get("section_time_spent_avg") or {}
    if time_spent:
        slow_sections = [sec for sec, t in time_spent.items() if t > 60]  # more than 1 min avg
        if slow_sections:
            summary_parts.append(f"Students are spending more time than average on: {', '.join(slow_sections)}.")
    
    # --- Trend analysis ---
    trends = report.get("trend_analysis") or []
    if trends:
        summary_parts.append("Trend analysis shows performance changes across multiple assessments.")

    # --- Executive message ---
    if not summary_parts:
        return "AI Summary: No sufficient data to analyze."
    
    return "AI Summary: " + " ".join(summary_parts)
