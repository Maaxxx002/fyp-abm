import math

def decide(p):
    """
    Returns a dictionary with probabilities for staying home (A), 
    taking precautions (B), and going out normally (C).
    The values sum to 1.0.
    """
    
    # Helper to clamp values between 0 and 1
    def clamp(val, min_val=0.0, max_val=1.0):
        return max(min_val, min(max_val, val))

    # 1. Analyze the situation based on description parameters
    
    # Perceived risk from deaths
    # deaths_recent is average * min(7, day)
    recent_days = min(7, p.day)
    deaths_recent_total = round(p.deaths_7day_mean * recent_days)
    
    # deaths_earlier is average_7d_ago * min(7, day-7) if day > 7 else 0
    if p.day > 7:
        earlier_days = min(7, p.day - 7)
        deaths_earlier_total = round(p.deaths_7day_mean_7d_ago * earlier_days)
    else:
        deaths_earlier_total = 0
        
    # Trend in deaths (increasing, decreasing, stable)
    if deaths_recent_total > deaths_earlier_total:
        trend_factor = 1.2  # Increasing deaths increases fear/risk perception
    elif deaths_recent_total < deaths_earlier_total:
        trend_factor = 0.8  # Decreasing deaths reduces fear
    else:
        trend_factor = 1.0  # Stable
        
    # Absolute death count impact (logarithmic scale relative to population or absolute)
    # Using cumulative deaths as a base signal of severity
    # Normalize by population to get mortality rate, but also consider raw numbers for psychological impact
    # Let's use a simple score based on recent deaths and trend
    death_score = (deaths_recent_total + 1) * trend_factor
    
    # Vulnerability factor: how likely this person dies if infected
    # Higher vulnerability -> higher preference for safety (A and B)
    vuln_factor = p.vulnerability
    
    # Social Norms: If most people are normal (high social_norm), pressure to go out?
    # Or does high social_norm mean it's safe? Usually, if everyone is normal, one might feel safer going out (herd behavior) OR feel left out.
    # However, in pandemic models, often "social norm" acts as a counter-weight to strict adherence.
    # If social_norm is high (people acting normal), individual might be more inclined to act normal (C) unless other factors dominate.
    # Let's assume high social_norm pushes towards C slightly, or reduces the efficacy of isolation norms.
    social_pressure_to_normal = p.social_norm 
    
    # Occupation Flexibility: Can they stay home?
    # High flexibility makes A easier. Low flexibility makes A harder, pushing towards B or C.
    flex = p.occupation_flex
    
    # Response Efficacy: Belief that precautions work.
    # High efficacy pushes towards B (precautions) and A (stay home).
    # Low efficacy might push towards C (give up) or just B if A is impossible.
    efficacy = p.response_efficacy
    
    # Current Action: Status quo bias. People tend to stick with what they are doing.
    current_bias_A = 0.0
    current_bias_B = 0.0
    current_bias_C = 0.0
    
    if p.current_action == "stay_home":
        current_bias_A = 0.3
    elif p.current_action == "precautions":
        current_bias_B = 0.3
    elif p.current_action == "normal":
        current_bias_C = 0.3

    # Age Band: Older people generally have higher vulnerability and potentially different risk aversion.
    # The vulnerability parameter already captures fatality risk. 
    # We can add a slight behavioral adjustment for age (older -> more cautious?)
    # But let's rely primarily on `vulnerability` which correlates with age.

    # 2. Construct scores for each option
    
    # Score for A (Stay Home):
    # Driven by: Fear of death (vuln, deaths), Ability to do so (flex), Belief it helps (efficacy), Habit.
    score_A = 0.0
    score_A += vuln_factor * 50.0       # Strong weight on personal risk
    score_A += math.log1p(death_score) * 10.0 # Impact of visible deaths
    score_A += flex * 40.0              # Ease of staying home
    score_A += efficacy * 20.0          # Belief that isolation/staying home works
    score_A += current_bias_A * 30.0    # Status quo
    # Social norm negative effect: if everyone is out, staying home feels less necessary/safe socially? 
    # Actually, usually peer effects reinforce behavior. If others are normal, you might feel pressured to be normal too.
    score_A -= social_pressure_to_normal * 15.0 

    # Score for B (Precautions):
    # Driven by: Moderate fear, ability to take measures (efficacy), compromise between A and C.
    # Often chosen when A is hard (low flex) but risk is present.
    score_B = 0.0
    score_B += vuln_factor * 30.0       # Still concerned about risk
    score_B += math.log1p(death_score) * 5.0  # Aware of danger
    score_B += efficacy * 60.0          # Key driver: belief that precautions help
    score_B += (1 - flex) * 10.0        # If can't stay home, precautions are next best
    score_B += current_bias_B * 30.0    # Status quo
    score_B -= social_pressure_to_normal * 5.0 # Slightly less affected than A?

    # Score for C (Normal):
    # Driven by: Low fear, low efficacy, high social norm, low flexibility for A/B?
    score_C = 0.0
    score_C += (1 - vuln_factor) * 20.0     # Not worried about dying
    score_C += (1 - math.log1p(death_score)/10) * 10.0 # Low death signals
    score_C += (1 - efficacy) * 30.0         # Don't believe precautions work
    score_C += social_pressure_to_normal * 40.0 # Everyone else is doing it
    score_C += current_bias_C * 30.0         # Status quo
    # Penalty if flex is very low? No, if you can't stay home, you might still take precautions (B) or go out normal (C).
    # If flex is low, A is penalized heavily already.

    # Adjustments for extreme cases to match examples roughly:
    # Example: High vuln, high flex, high eff -> High A.
    # Example: Low vuln, low eff, high social norm -> High C.
    
    # Normalization and Softmax-like conversion to probabilities
    # To ensure non-negative and sum to 1, we use exponentials of scaled scores.
    
    # Scale scores to prevent overflow/underflow and control sharpness
    temp = 0.05 # Temperature parameter
    
    # Shift scores to make them positive-ish before exp, or just use exp directly
    # Since scores can be negative, exp handles it fine.
    
    exp_A = math.exp(score_A * temp)
    exp_B = math.exp(score_B * temp)
    exp_C = math.exp(score_C * temp)
    
    total_exp = exp_A + exp_B + exp_C
    
    prob_A = exp_A / total_exp
    prob_B = exp_B / total_exp
    prob_C = exp_C / total_exp
    
    # Ensure they sum exactly to 1 due to floating point errors
    s = prob_A + prob_B + prob_C
    prob_A /= s
    prob_B /= s
    prob_C /= s

    return {
        "stay_home": prob_A,
        "precautions": prob_B,
        "normal": prob_C
    }
