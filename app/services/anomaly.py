def detect_anomaly(current_spend, prev_spends):
    if len(prev_spends) < 3:
        return None

    avg = float(sum(prev_spends) / len(prev_spends))
    current_spend = float(current_spend)

    # Spike
    if avg > 0 and current_spend > 2 * avg:
        return "spike", "high"

    # Drop
    if avg > 0 and current_spend < 0.3 * avg:
        return "drop", "medium"

    # Zero spend
    if current_spend == 0 and all(s > 0 for s in prev_spends[-3:]):
        return "zero_spend", "medium"

    return None