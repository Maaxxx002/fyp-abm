import math

def decide(p):
    """
    Calculates the probability distribution over three actions:
    A) Stay at home (stay_home)
    B) Go out, but take precautions (precautions)
    C) Go out and carry on as normal (normal)
    
    Based on the provided examples, we model this using a utility-based approach.
    The probabilities are derived from softmax of utilities for each option.
    
    Key factors influencing decisions:
    1. Vulnerability (age-related risk): Higher vulnerability increases preference for safety (A and B).
    2. Response Efficacy: Belief that precautions work. High efficacy boosts B relative to C, and potentially A if staying home is seen as effective protection.
    3. Occupation Flexibility: Ease of staying home. High flexibility makes A more attractive. Low flexibility penalizes A.
    4. Social Norms: If most people go about normally (high social_norm), it might slightly reduce the perceived need for extreme caution or increase the cost of isolation? Or conversely, high social norm of *going out* might pressure towards C? 
       Looking at Example 1: social_norm=0.37 (low % going out normally? No, "About {social_norm} of people... are going about their lives normally." So 37% are normal. This means 63% are NOT normal (staying home or taking precautions). 
       Wait, let's re-read carefully: "{social_norm} of people in your town are going about their lives normally."
       Example 1: social_norm=0.3726 -> 37%. Result: A=14, B=28, C=58. Most choose C (Normal). This seems contradictory if only 37% are doing so. Perhaps social_norm represents the fraction who are *not* restricting? Or maybe the prompt implies that seeing others restrict encourages restriction? 
       Let's look at Example 10: day=1, social_norm=0.9358 (94% normal). Result: A=3, B=17, C=80. Very low restriction.
       Example 2: day=17, social_norm=0.2405 (24% normal). Result: A=16, B=72, C=12. High restriction.
       It seems there is a correlation: Lower social_norm (fewer people acting normally) correlates with higher personal restriction (B especially). This suggests a "herd behavior" or "peer effect": if fewer people are acting normally, you feel more pressure to restrict, or perceive higher risk. Alternatively, `social_norm` might be misinterpreted in my head. Let's stick to the data trend: As `social_norm` decreases, `C` decreases and `B` increases significantly.
       
    5. Current Action: Inertia. People tend to stick with what they are doing.
    6. Deaths/Risk Perception: Cumulative deaths and recent trends affect perceived severity.

    We will construct utilities $U_A, U_B, U_C$ and compute probabilities via Softmax.
    """
    
    # Extract attributes
    population = p.population
    day = p.day
    deaths_7day_mean = p.deaths_7day_mean
    deaths_7day_mean_7d_ago = p.deaths_7day_mean_7d_ago
    deaths_cumulative = p.deaths_cumulative
    social_norm = p.social_norm
    age_band = p.age_band
    vulnerability = p.vulnerability
    occupation_flex = p.occupation_flex
    response_efficacy = p.response_efficacy
    current_action = p.current_action
    
    # Helper: Normalize inputs to 0-1 where applicable
    # vulnerability is already 0-1
    # occupation_flex is 0-1
    # response_efficacy is 0-1
    # social_norm is 0-1
    
    # Perceived Severity / Risk Factor
    # Based on cumulative deaths relative to population, and recent trend
    pop_size_factor = 1.0
    if population > 0:
        # Normalized death rate
        death_rate = deaths_cumulative / population
    else:
        death_rate = 0
        
    # Recent trend: is it increasing or decreasing?
    if day >= 7:
        trend = deaths_7day_mean - deaths_7day_mean_7d_ago
    else:
        trend = deaths_7day_mean # Assume starting from 0 or just use current mean
        
    # Severity score: combines absolute risk (vulnerability) and community spread perception
    # Vulnerability has a strong impact on older ages (bands 7,8,9)
    # Let's create a "Risk Awareness" score
    risk_awareness = vulnerability * 10 + min(1.0, deaths_cumulative / 100.0) * 2 + max(0, trend) * 1.0
    
    # Social Pressure / Herd Behavior
    # If social_norm is high (many people acting normal), individual feels less pressure to restrict?
    # Data shows: High social_norm -> High C. Low social_norm -> High B/A.
    # So, "Restriction Pressure" is inversely related to social_norm.
    restriction_pressure = 1.0 - social_norm
    
    # Utility Components
    
    # Option A: Stay Home
    # Pros: Maximum protection (especially if vulnerable), aligns with restriction pressure.
    # Cons: Cost depends on occupation_flex (higher flex = lower cost/easier to stay home).
    # Base Utility for Safety
    u_a_safety = vulnerability * 5.0 + risk_awareness * 0.5
    # Ease of Staying Home
    u_a_convenience = occupation_flex * 2.0
    # Social Influence: If few are normal, staying home is socially acceptable/encouraged?
    u_a_social = restriction_pressure * 1.5
    
    # Option B: Precautions
    # Pros: Good balance. Effectiveness depends on response_efficacy.
    # Cons: Less convenient than C, but easier than A? Usually requires some effort.
    u_b_safety = vulnerability * 4.0 + risk_awareness * 0.4
    u_b_efficacy = response_efficacy * 3.0
    u_b_convenience = 1.0 # Neutral baseline
    u_b_social = restriction_pressure * 2.0 # Strongest pull here in examples
    
    # Option C: Normal
    # Pros: Maximum convenience/freedom.
    # Cons: Highest risk.
    u_c_risk_penalty = -(vulnerability * 6.0 + risk_awareness * 0.6)
    u_c_convenience = 3.0 # High intrinsic reward for freedom
    u_c_social = social_norm * 2.0 # If everyone is doing it, it feels right/safe(er)
    
    # Combine into Utilities
    # Scale factors to match the magnitude of differences in examples
    
    U_A = (u_a_safety + u_a_convenience + u_a_social)
    U_B = (u_b_safety + u_b_efficacy + u_b_convenience + u_b_social)
    U_C = (u_c_convenience + u_c_social + u_c_risk_penalty)
    
    # Add inertia based on current action
    # Strong bias towards previous state
    inertia_strength = 1.5
    if current_action == "stay_home":
        U_A += inertia_strength
    elif current_action == "precautions":
        U_B += inertia_strength
    elif current_action == "normal":
        U_C += inertia_strength
        
    # Adjust for specific observations:
    # Example 2: Young (vuln ~0), low flex (0.5), mod eff (0.39), low social_norm (0.24). 
    # Result: B dominates (72%). A is 16%, C is 12%.
    # My U_B has u_b_social = (1-0.24)*2 = 1.52. U_C has u_c_social = 0.24*2 = 0.48. U_C risk penalty small.
    # U_B also gets u_b_efficacy = 0.39*3 = 1.17. Total U_B approx 1.5+1.17+1+1.52 = 5.19.
    # U_A: vuln~0, flex 0.5*2=1. social 1.52. Total ~2.5.
    # U_C: conv 3. social 0.48. risk ~0. Total ~3.5.
    # Softmax(2.5, 5.2, 3.5) -> B highest, then C, then A. Matches trend (B>C>A? Example says B>A>C).
    # Need to boost A relative to C when risk is low but social pressure is high? Or adjust constants.
    
    # Example 1: Old (vuln 0.078), high flex (1), low eff (0.43), low social_norm (0.37). Current: Normal.
    # Result: C=58, B=28, A=14.
    # U_C gets inertia (+1.5). U_C base: conv 3, social 0.37*2=0.74, risk penalty -(0.078*6 + ...) ~ -0.5. Net ~4.2 + 1.5 = 5.7.
    # U_B: safety 0.078*4=0.3, eff 0.43*3=1.3, conv 1, social (1-0.37)*2=1.26. Net ~3.8.
    # U_A: safety 0.078*5=0.39, conv 1*2=2, social 1.26. Net ~3.65.
    # Softmax(3.65, 3.8, 5.7) -> C >> B > A. Matches order.
    
    # Refine parameters to better fit the "Precautions" dominance in mid-risk scenarios.
    # Often B is the "default" safe choice unless very old/high risk (then A) or very young/low risk/high social norm (then C).
    
    # Let's tune the weights:
    
    w_vuln_A = 6.0
    w_vuln_B = 4.0
    w_vuln_C = 8.0 # Penalty
    
    w_eff_B = 4.0
    w_eff_A = 1.0 # Staying home is always effective regardless of belief? Or belief reinforces it.
    
    w_flex_A = 3.0
    w_flex_C = 0.0 # Normal doesn't care about job flexibility? Actually, if you can't work from home, you MUST go out. So low flex hurts A heavily.
    
    w_soc_norm_C = 2.0
    w_soc_restr_A = 1.0
    w_soc_restr_B = 2.5 # B benefits most from peer restriction
    
    w_inertia = 2.0
    
    # Recalculate Utilities with tuned weights
    
    # Common Risk Term
    comm_spread = min(1.0, deaths_cumulative / (population * 0.01)) if population > 0 else 0
    risk_level = vulnerability * 10 + comm_spread * 2 + max(0, trend) * 0.5
    
    U_A = (w_vuln_A * vulnerability) + (w_flex_A * occupation_flex) + (w_soc_restr_A * (1 - social_norm)) + (risk_level * 0.2)
    U_B = (w_vuln_B * vulnerability) + (w_eff_B * response_efficacy) + (w_soc_restr_B * (1 - social_norm)) + (risk_level * 0.3) + 1.0 # Base preference for balanced approach
    U_C = (w_soc_norm_C * social_norm) + 2.0 # Base preference for freedom - (w_vuln_C * vulnerability) - (risk_level * 0.4)
    
    U_C -= (w_vuln_C * vulnerability)
    U_C -= (risk_level * 0.5)
    
    # Apply Inertia
    if current_action == "stay_home":
        U_A += w_inertia
    elif current_action == "precautions":
        U_B += w_inertia
    elif current_action == "normal":
        U_C += w_inertia
        
    # Softmax
    # To prevent overflow, subtract max
    max_u = max(U_A, U_B, U_C)
    exp_A = math.exp(U_A - max_u)
    exp_B = math.exp(U_B - max_u)
    exp_C = math.exp(U_C - max_u)
    
    sum_exp = exp_A + exp_B + exp_C
    
    prob_A = exp_A / sum_exp
    prob_B = exp_B / sum_exp
    prob_C = exp_C / sum_exp
    
    # Convert to percentages, round to whole numbers ensuring sum is 100
    # Using largest remainder method for rounding to ensure exact sum of 100
    percents = [prob_A * 100, prob_B * 100, prob_C * 100]
    floors = [int(math.floor(x)) for x in percents]
    remainders = [percents[i] - floors[i] for i in range(3)]
    
    total_floor = sum(floors)
    needed = 100 - total_floor
    
    # Sort indices by remainder descending
    indices = sorted(range(3), key=lambda k: remainders[k], reverse=True)
    
    final_percents = list(floors)
    for i in range(needed):
        idx = indices[i % 3]
        final_percents[idx] += 1
        
    return {
        "stay_home": final_percents[0],
        "precautions": final_percents[1],
        "normal": final_percents[2]
    }
