def predict_disease_risk(temp, ph, ammonia):
    score = 0

    if temp > 30 or temp < 22:
        score += 40
    if ph < 6.5 or ph > 8:
        score += 35
    if ammonia > 2:
        score += 50

    risk = min(score, 100)

    return {
        "risk_score": risk,
        "status": "HIGH" if risk >= 60 else "MEDIUM" if risk >= 30 else "LOW"
    }
