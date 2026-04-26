import json

def calculate_score(ai_response):
    data = json.loads(ai_response)

    issues = data.get("issues", [])
    chart_type = data.get("chart_type", "")

    score = 100

    for issue in issues:
        issue = issue.lower()

        if "truncated" in issue:
            score -= 50  
        elif "cherry" in issue:
            score -= 30
            
    if not issues:
        score = 95

    return score, data.get("explanation", ""), issues, chart_type