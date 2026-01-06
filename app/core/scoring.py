def calculate_score(results):
    score = 0
    if results["clamav"]:
        score += 60
    if results["smoothglue"]:
        score += 30
    if results["openshield"]:
        score += 20
    return min(score, 100)
