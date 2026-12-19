import math

def decide(p):
    # Helper to clamp values between 0 and 1
    def clamp(val, min_val=0.0, max_val=1.0):
        return max(min_val, min(max_val, val))

    # 1. Perceived Risk / Severity Factors
    
    # Vulnerability factor: How likely death is for this age group.
    # The examples show high vulnerability (e.g., age_band 9) leads to higher caution.
    # We normalize vulnerability against the max in the dataset (~0.078).
    # Using a log scale or simple linear scaling might work. Let's try linear scaled by a factor.
    # In example 1: vuln=0.078 -> A=14, B=28, C=58 (with other factors)
    # In example 3: vuln=0.078 -> A=5, B=18, C=77 (low social norm? No, social norm 0.67. High day count.)
    
    # Let's build a "Threat Score" based on deaths and vulnerability.
    
    # Recent deaths trend: deaths_7day_mean vs deaths_7day_mean_7d_ago
    # If recent > earlier, threat is increasing.
    # If recent == 0 and cumulative is low, threat is low.
    
    # Normalize population impact
    pop = p.population if p.population > 0 else 1
    
    # Calculate death rates relative to population
    cum_rate = p.deaths_cumulative / pop
    recent_rate = (p.deaths_7day_mean * min(7, p.day)) / pop if p.day > 0 else 0
    
    # Trend factor: 1 if stable/decreasing, >1 if increasing
    # Use smoothed difference
    diff = p.deaths_7day_mean - p.deaths_7day_mean_7d_ago
    trend_factor = 1 + clamp(diff * 10, -0.5, 0.5) 
    
    # Base Threat from Cumulative Deaths
    # Example: Day 1, 0 deaths -> Low threat. Day 439, 40 deaths -> Moderate/Low threat due to time decay?
    # Actually, long duration with no new deaths reduces perceived immediate risk.
    
    # Time Decay Factor: As days pass without new deaths, fear subsides unless current rate is high.
    time_decay = 1.0
    if p.day > 30:
        # If deaths are currently zero, reduce threat significantly over time
        if p.deaths_7day_mean == 0:
            time_decay = max(0.2, 1.0 - (p.day - 30) / 500.0)
            
    threat_score = (cum_rate * 1000 + recent_rate * 1000) * trend_factor * time_decay
    threat_score += p.vulnerability * 10 # Add personal vulnerability weight
    
    # 2. Behavioral Constraints & Efficacy
    
    # Occupation Flexibility: Can they stay home?
    # If flex is low, probability of staying home drops, precautions/normal rise.
    flex = p.occupation_flex
    
    # Response Efficacy: Do they believe precautions work?
    # If efficacy is low, they might give up (Normal) or just do minimal precautions.
    # If efficacy is high, they prefer Precautions or Stay Home.
    efficacy = p.response_efficacy
    
    # Social Norm: What are others doing?
    # If social_norm is high (many people going about lives normally), peer pressure might push towards Normal.
    # However, in early stages with high deaths, high social norm might mean everyone is cautious? 
    # Wait, description says "{social_norm} of people ... are going about their lives normally."
    # So high social_norm = many people acting normal. This creates a "herd mentality" to act normal.
    social_pressure_normal = p.social_norm
    
    # Current Action: Status Quo Bias
    # People tend to stick with what they are already doing.
    status_quo_bonus = {
        "stay_home": {"A": 1.5, "B": 1.0, "C": 0.5},
        "precautions": {"A": 1.0, "B": 1.5, "C": 1.0},
        "normal": {"A": 0.5, "B": 1.0, "C": 1.5}
    }[p.current_action]

    # 3. Calculating Raw Scores for each option
    
    # Option A: Stay at Home
    # Driven by: High Threat, High Vulnerability, High Flexibility, Low Social Pressure to go out.
    score_A = 0
    score_A += threat_score * 2.0
    score_A += p.vulnerability * 50.0
    score_A += flex * 10.0
    score_A -= social_pressure_normal * 15.0 # High social norm reduces desire to isolate
    score_A += efficacy * 5.0 # Believing protection works helps justify isolation? Or maybe less so than precautions.
    score_A *= status_quo_bonus["A"]
    
    # Option B: Go out, but take precautions
    # Driven by: Moderate Threat, High Efficacy, Medium Flexibility.
    score_B = 0
    score_B += threat_score * 1.0
    score_B += efficacy * 20.0 # Strong driver for precautions
    score_B += flex * 5.0 # Need some flexibility to implement precautions easily?
    score_B -= social_pressure_normal * 5.0 # Less affected by peers than A?
    score_B += (1 - abs(flex - 0.5)) * 5.0 # Peak at medium flexibility? No, usually easier if flexible.
    score_B *= status_quo_bonus["B"]
    
    # Option C: Go out and carry on as normal
    # Driven by: Low Threat, Low Vulnerability, Low Efficacy (don't believe it helps), High Social Norm.
    score_C = 0
    score_C += (10 - threat_score) * 2.0 # Inverse threat
    score_C += (1 - p.vulnerability) * 10.0
    score_C += social_pressure_normal * 20.0 # Strong driver
    score_C += (1 - efficacy) * 10.0 # If you don't think precautions help, you won't take them.
    score_C += (1 - flex) * 5.0 # If you can't stay home, you go out.
    score_C *= status_quo_bonus["C"]

    # Ensure scores are positive
    score_A = max(0.01, score_A)
    score_B = max(0.01, score_B)
    score_C = max(0.01, score_C)
    
    total = score_A + score_B + score_C
    
    prob_A = score_A / total
    prob_B = score_B / total
    prob_C = score_C / total
    
    # Convert to percentages
    pct_A = round(prob_A * 100)
    pct_B = round(prob_B * 100)
    pct_C = round(prob_C * 100)
    
    # Adjust to ensure sum is exactly 100
    diff = 100 - (pct_A + pct_B + pct_C)
    if diff != 0:
        # Add/subtract from the largest probability to minimize relative error
        max_idx = [pct_A, pct_B, pct_C].index(max(pct_A, pct_B, pct_C))
        if max_idx == 0:
            pct_A += diff
        elif max_idx == 1:
            pct_B += diff
        else:
            pct_C += diff
            
    # Final safety check for negative values due to rounding adjustments
    if pct_A < 0: 
        excess = -pct_A
        pct_A = 0
        pct_B += excess // 2
        pct_C += excess - (excess // 2)
    if pct_B < 0:
        excess = -pct_B
        pct_B = 0
        pct_A += excess // 2
        pct_C += excess - (excess // 2)
    if pct_C < 0:
        excess = -pct_C
        pct_C = 0
        pct_A += excess // 2
        pct_B += excess - (excess // 2)
        
    # Re-normalize if needed after fixes (rare edge case)
    s = pct_A + pct_B + pct_C
    if s != 100:
         # Just force adjust A
         pct_A += 100 - s

    return {"stay_home": pct_A, "precautions": pct_B, "normal": pct_C}
