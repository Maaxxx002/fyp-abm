import math

def decide(p):
    # 1. Calculate Perceived Risk Factors
    
    # Mortality risk based on age/vulnerability
    # Vulnerability is the probability of death given infection.
    # We scale this to a "fear" factor. 
    # Using log(1+v) or similar to dampen extreme values, but simple linear scaling works for relative comparison.
    # Let's normalize vulnerability impact. Max vuln ~0.078 (80+), Min ~1e-5.
    # A simple heuristic: risk_score_vuln = min(1.0, p.vulnerability * 20) 
    # Actually, let's look at the examples. 
    # Age 9 (vuln 0.078) has high stay_home/precautions. Age 0 (vuln 1e-5) has low.
    # Let's use a logarithmic-like transformation or just direct scaling.
    # risk_age = p.vulnerability ** 0.3 might be too complex. 
    # Let's try: base_risk = p.vulnerability * 100. Cap at some value?
    
    # Recent deaths trend
    # deaths_7day_mean is avg deaths per day over last 7 days.
    # If it's 0, risk perception drops significantly unless cumulative is high.
    # If it's rising (current > past), risk perception increases.
    
    recent_avg = p.deaths_7day_mean
    past_avg = p.deaths_7day_mean_7d_ago
    
    # Trend factor: if recent > past, increasing threat.
    # If both are 0, trend is neutral/low.
    if past_avg == 0 and recent_avg == 0:
        trend_factor = 0.0
    elif past_avg == 0:
        trend_factor = 1.0 # Sudden appearance
    else:
        trend_factor = min(2.0, max(0.0, recent_avg / past_avg)) # Ratio capped
        
    # Absolute severity of current situation
    # Scale recent average to 0-1 range roughly. 
    # In examples, 0.5 deaths/day in 15k town is noticeable.
    severity_factor = min(1.0, recent_avg * 2.0) 
    
    # Cumulative history (memory effect)
    # High cumulative deaths even if current rate is low keeps fear somewhat elevated.
    cum_severity = min(1.0, p.deaths_cumulative / 100.0)
    
    # Combine into a general "Danger Perception"
    danger_perception = 0.4 * severity_factor + 0.3 * trend_factor + 0.3 * cum_severity
    # Normalize danger_perception to 0-1 roughly
    danger_perception = min(1.0, max(0.0, danger_perception))

    # 2. Personal Factors
    
    # Efficacy: Belief that precautions work. Higher efficacy -> more likely to choose B (precautions) or A (stay home).
    # Low efficacy -> more likely to choose C (normal) because "what's the point?".
    eff = p.response_efficacy
    
    # Flexibility: Ability to stay home. High flex -> easier to choose A.
    flex = p.occupation_flex
    
    # Social Norm: Percentage going about lives normally.
    # High social norm (people acting normal) -> Peer pressure to act normal (C).
    # Low social norm (people staying home/cautious) -> Peer pressure to be cautious (A/B).
    norm = p.social_norm # 0 to 1
    
    # 3. Current Action Bias (Inertia)
    # People tend to stick with what they are doing.
    inertia_weight = 0.35 # How much weight to give to previous action
    
    # Base probabilities before adjustment
    # Start with uniform-ish or logic-based priors
    
    # Logic:
    # P(A) increases with: Danger, Flex, Efficacy, Low Norm, Previous A
    # P(B) increases with: Danger, Efficacy, Low Norm, Previous B, Medium Flex
    # P(C) increases with: Low Danger, High Norm, Low Efficacy, Low Flex, Previous C
    
    # Let's define raw scores for each option
    
    # Score A (Stay Home)
    score_A = 0.0
    score_A += danger_perception * 0.5       # Fear drives isolation
    score_A += flex * 0.3                    # Ability enables isolation
    score_A += (1 - norm) * 0.2              # Social pressure to isolate
    score_A += eff * 0.1                     # Belief in protection helps justify isolation? Or maybe less relevant than B?
    # Age/Vuln specific boost for A? Older people might prefer strict isolation.
    score_A += p.vulnerability * 5.0          # Strong preference for A if vulnerable
    
    # Score B (Precautions)
    score_B = 0.0
    score_B += danger_perception * 0.4       # Fear drives caution
    score_B += eff * 0.5                     # Core driver for precautions
    score_B += (1 - norm) * 0.2              # Social pressure to be cautious
    score_B += (1 - abs(flex - 0.5)) * 0.1   # Precautions are often middle ground; very low/high flex might lean A/C?
    # Actually, if you can't stay home (low flex), you take precautions. If you can stay home (high flex), you might still take precautions if fear is moderate.
    # Let's say low flex boosts B relative to A? No, low flex kills A. So B becomes default alternative.
    score_B += (1 - flex) * 0.2              # If you can't stay home, you take precautions instead of normal?
    
    # Score C (Normal)
    score_C = 0.0
    score_C += (1 - danger_perception) * 0.5 # Safety perception
    score_C += norm * 0.4                    # Social conformity
    score_C += (1 - eff) * 0.3               # Fatalism / "It doesn't matter"
    score_C += (1 - flex) * 0.1              # If you can't stay home and don't trust precautions, you go out.
    score_C += (1 - p.vulnerability) * 0.2   # Young/Healthy feel invincible

    # Apply Inertia from Current Action
    if p.current_action == "stay_home":
        score_A += inertia_weight * 2.0
        score_B += inertia_weight * 0.5
        score_C -= inertia_weight * 0.5
    elif p.current_action == "precautions":
        score_B += inertia_weight * 2.0
        score_A += inertia_weight * 0.5
        score_C -= inertia_weight * 0.5
    else: # normal
        score_C += inertia_weight * 2.0
        score_A -= inertia_weight * 0.5
        score_B -= inertia_weight * 0.5

    # Ensure scores are positive for softmax/logistic conversion
    # Add a small baseline to prevent zero/negative issues
    min_score = 0.01
    score_A = max(min_score, score_A)
    score_B = max(min_score, score_B)
    score_C = max(min_score, score_C)
    
    # Convert scores to probabilities using Softmax
    # Temperature parameter to control sharpness
    temp = 0.5
    exp_A = math.exp(score_A / temp)
    exp_B = math.exp(score_B / temp)
    exp_C = math.exp(score_C / temp)
    
    total_exp = exp_A + exp_B + exp_C
    
    prob_A = exp_A / total_exp
    prob_B = exp_B / total_exp
    prob_C = exp_C / total_exp
    
    # Return as dictionary with keys matching requirements
    return {"stay_home": prob_A, "precautions": prob_B, "normal": prob_C}
