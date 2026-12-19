import math

def decide(p):
    # Helper to clamp values
    def clamp(val, min_val=0.0, max_val=1.0):
        return max(min_val, min(max_val, val))

    # 1. Calculate Perceived Risk Factors
    
    # Vulnerability: Directly from p.vulnerability (probability of death if infected)
    vuln = p.vulnerability
    
    # Prevalence/Exposure: Based on recent deaths and social norm
    # deaths_7day_mean is avg deaths per day over last 7 days.
    # Total deaths in last 7 days approx: deaths_7day_mean * min(7, day)
    # But we want a rate relative to population or just an absolute magnitude factor.
    # Let's use the number of deaths in the last week as a proxy for current danger level.
    days_recent = min(7, p.day)
    recent_deaths_count = p.deaths_7day_mean * days_recent
    
    # Normalize recent deaths by population to get a "death rate" perception, 
    # but small towns might have high rates with few deaths. 
    # The description highlights total deaths cumulative too.
    # Let's combine recent activity and cumulative severity.
    
    # Factor A: Current Threat Level (Recent Deaths)
    # Scale: If 0 deaths, low threat. If many, high.
    # Given pop=15000, even 1-2 deaths/day is significant.
    # Let's use a saturating function for recent deaths.
    threat_recent = clamp(recent_deaths_count / 5.0) # 5+ deaths/week -> max threat contribution
    
    # Factor B: Cumulative Severity
    # High cumulative deaths imply the disease is persistent and dangerous.
    threat_cumulative = clamp(p.deaths_cumulative / 50.0) # 50+ deaths -> max contribution
    
    # Factor C: Social Norm (Inverse)
    # If everyone goes out normally (social_norm close to 1), peer pressure reduces fear?
    # Or does it increase exposure risk? Usually, in these models, seeing others act normally
    # lowers perceived personal risk or increases complacency.
    # However, if the disease is deadly, normal behavior implies higher transmission risk.
    # Let's look at examples:
    # Ex 1: social_norm=0.37 (low normalcy, high caution), age 9 (high vuln). A=14, B=28, C=58. Wait, C is highest?
    # Actually, let's re-read carefully.
    # "About {social_norm} of people... are going about their lives normally."
    # Example 1: social_norm=0.3726 (37% normal). Age 9 (vuln 0.078). Occupation flex 1. Efficacy 0.43. Current: Normal. Result: A=14, B=28, C=58.
    # This person stays mostly normal despite being old? Maybe because they are already doing it (current_action=normal) and inertia is strong.
    
    # Example 2: social_norm=0.24 (24% normal). Age 0 (vuln tiny). Flex 0.5. Eff 0.39. Current: Precautions. Result: A=16, B=72, C=12.
    # Low vulnerability, moderate efficacy, staying precautions.
    
    # Example 3: social_norm=0.67 (67% normal). Age 9 (vuln 0.078). Flex 1. Eff 0.27. Current: Normal. Result: A=5, B=18, C=77.
    # High social norm (everyone else normal), low efficacy, high flexibility, old. Still mostly normal.
    # It seems "Current Action" has a huge weight (inertia/status quo bias).
    
    # Let's model probabilities based on:
    # 1. Inertia (Current Action)
    # 2. Rational Assessment (Vulnerability, Efficacy, Threat)
    
    # Base Scores for each option (A=Stay, B=Precaution, C=Normal)
    
    # --- Component 1: Inertia / Status Quo Bias ---
    # People tend to stick with what they are doing.
    inertia_scores = {"stay_home": 0.0, "precautions": 0.0, "normal": 0.0}
    
    # Strong preference for current action
    if p.current_action == "stay_home":
        inertia_scores["stay_home"] += 0.4
    elif p.current_action == "precautions":
        inertia_scores["precautions"] += 0.4
    elif p.current_action == "normal":
        inertia_scores["normal"] += 0.4
        
    # Slight preference for adjacent actions? e.g. Stay <-> Precaution vs Stay <-> Normal
    # Let's keep it simple: only boost current.

    # --- Component 2: Perceived Benefit/Cost of Actions ---
    
    # Cost of Staying Home: Related to occupation_flex (higher flex = lower cost)
    # If flex is 0 (cannot stay home), P(A) should drop significantly.
    # If flex is 1 (can stay home easily), P(A) can be high if risk is high.
    cost_stay = 1.0 - p.occupation_flex
    
    # Benefit of Precautions: Related to response_efficacy
    # If efficacy is 0, precautions feel useless -> P(B) drops, P(C) might rise if inertia allows, or P(A) if fear drives full isolation.
    # If efficacy is 1, precautions work well.
    benefit_precaution = p.response_efficacy
    
    # Threat Level: Combination of vulnerability and prevalence
    # Vulnerability is key for older people.
    # Prevalence: Use recent deaths + cumulative deaths normalized.
    
    # Let's define a "Fear Score" F.
    # F increases with vulnerability and recent/cumulative deaths.
    # F decreases slightly with high social_norm? (If everyone is fine, maybe I am too? Or maybe I am exposed?)
    # Looking at Ex 1 vs Ex 3: Both age 9, vuln 0.078.
    # Ex 1: Day 118, recent ~3.5 deaths (0.5*7), cum 22.4. Norm 37%. Eff 0.43. Flex 1. Current Normal. -> C=58.
    # Ex 3: Day 439, recent 0 deaths, cum 40.6. Norm 67%. Eff 0.27. Flex 1. Current Normal. -> C=77.
    # Higher social norm and lower efficacy led to MORE normal behavior.
    # Lower social norm (more people cautious) might encourage caution? Or signal danger?
    # Usually, if others are cautious, you might follow suit (social proof for safety) OR feel safe because herd immunity/compliance.
    # Here, low social_norm (fewer people normal) -> more people are cautious/staying home.
    # In Ex 1, 37% normal means 63% are NOT normal (cautious/home). Result: 58% chose Normal.
    # In Ex 3, 67% normal means 33% are NOT normal. Result: 77% chose Normal.
    # So higher social_norm (more people acting normal) -> higher probability of choosing Normal.
    # This suggests conformity.
    
    # Let's refine scores.
    
    # Score for C (Normal):
    # + Conformity: p.social_norm
    # + Inertia if current is Normal
    # - Fear: proportional to vulnerability and recent deaths
    # - Efficacy belief? If you believe precautions work, you might choose B over C.
    
    # Score for B (Precautions):
    # + Efficacy: p.response_efficacy
    # + Inertia if current is Precautions
    # + Moderate Fear (enough to not go normal, but not enough to isolate?)
    # - Cost? Precautions usually have some cost, but less than staying home. Assume fixed medium cost or ignore for now.
    
    # Score for A (Stay Home):
    # + High Fear (Vulnerability + Deaths)
    # + Flexibility: p.occupation_flex (if you CAN stay home, you might)
    # + Inertia if current is Stay Home
    # - Social Norm? If everyone is out, staying home feels lonely/wrong? Or safer?
    
    # Let's construct linear weights for each option based on features.
    
    # Feature Normalization
    v = p.vulnerability
    eff = p.response_efficacy
    flex = p.occupation_flex
    norm = p.social_norm
    cur = p.current_action
    
    # Threat Metric T
    # Weighted sum of recent deaths intensity and cumulative history
    # Recent deaths count was calculated earlier: recent_deaths_count
    # Let's normalize recent_deaths_count against population size roughly? 
    # For pop 15k, 1 death/week is low, 10 is high.
    t_recent = clamp(recent_deaths_count / 10.0)
    t_cum = clamp(p.deaths_cumulative / 100.0)
    # Trend: if deaths increasing, threat higher.
    # deaths_7day_mean vs deaths_7day_mean_7d_ago
    trend_factor = 0.0
    if p.deaths_7day_mean > p.deaths_7day_mean_7d_ago:
        trend_factor = 0.1
    elif p.deaths_7day_mean < p.deaths_7day_mean_7d_ago:
        trend_factor = -0.1
        
    T = 0.5 * t_recent + 0.3 * t_cum + 0.2 * trend_factor
    T = clamp(T, 0.0, 1.0)
    
    # Personal Danger D = T * V
    # But V is already a probability. High V makes T matter more.
    # Let's say D = T * (0.5 + 0.5 * V_scaled)? No, just multiply.
    # Vulnerability ranges from 1e-5 to 0.08. 
    # To make it comparable to other 0-1 scales, log-scale or sqrt?
    # Let's use sqrt(V) to dampen the extreme differences but keep order.
    v_scale = math.sqrt(v) 
    
    D = T * v_scale * 10.0 # Amplify so it hits 0-1 range effectively
    D = clamp(D, 0.0, 1.0)

    # Now assign scores
    
    # Option A (Stay Home)
    score_A = 0.0
    # Driven by Danger D
    score_A += 0.6 * D
    # Driven by Ability to do it (Flex)
    score_A += 0.2 * flex
    # Driven by Inertia
    if cur == "stay_home": score_A += 0.5
    elif cur == "precautions": score_A += 0.1 # Adjacent
    # Penalized by Social Norm (Conformity to going out)
    score_A -= 0.2 * norm
    
    # Option B (Precautions)
    score_B = 0.0
    # Driven by Efficacy
    score_B += 0.5 * eff
    # Driven by Moderate Danger (High danger pushes to A, Low danger pushes to C)
    # Peak B at medium D?
    # Let's add a component that favors B when D is moderate and Eff is high.
    score_B += 0.3 * D * (1.0 - abs(D - 0.5)*2) # Peaks at D=0.5
    # Simpler: Just add partial danger credit
    score_B += 0.2 * D
    # Driven by Inertia
    if cur == "precautions": score_B += 0.5
    elif cur == "stay_home": score_B += 0.2 # Adjacent
    elif cur == "normal": score_B += 0.1 # Adjacent
    # Less penalized by social norm than A?
    score_B -= 0.1 * norm
    
    # Option C (Normal)
    score_C = 0.0
    # Driven by Conformity/Social Norm
    score_C += 0.5 * norm
    # Driven by Low Danger
    score_C += 0.4 * (1.0 - D)
    # Driven by Low Efficacy (If precautions don't work, why bother? Go normal.)
    score_C += 0.2 * (1.0 - eff)
    # Driven by Inertia
    if cur == "normal": score_C += 0.5
    elif cur == "precautions": score_C += 0.1
    # Penalized by Flexibility? If you CAN stay home, you might, reducing C.
    score_C -= 0.1 * flex

    # Normalize scores to probabilities using Softmax
    # Temperature parameter to control sharpness
    temp = 0.5
    
    exp_A = math.exp(score_A / temp)
    exp_B = math.exp(score_B / temp)
    exp_C = math.exp(score_C / temp)
    
    total_exp = exp_A + exp_B + exp_C
    
    prob_A = exp_A / total_exp
    prob_B = exp_B / total_exp
    prob_C = exp_C / total_exp
    
    # Convert to integers adding up to 100
    # Round first
    r_A = round(prob_A * 100)
    r_B = round(prob_B * 100)
    r_C = round(prob_C * 100)
    
    diff = 100 - (r_A + r_B + r_C)
    
    # Adjust to ensure sum is 100
    if diff != 0:
        # Add/subtract from the largest probability to minimize relative error impact?
        # Or distribute remainder.
        # Simple fix: adjust the one with the largest fractional part before rounding?
        # Since we rounded, we just tweak the max.
        
        # Find which one had the biggest rounding loss/gain?
        # Easier: Just add diff to the largest value.
        if r_A >= r_B and r_A >= r_C:
            r_A += diff
        elif r_B >= r_A and r_B >= r_C:
            r_B += diff
        else:
            r_C += diff
            
    # Ensure non-negative (unlikely with softmax but possible if diff negative and value small)
    r_A = max(0, r_A)
    r_B = max(0, r_B)
    r_C = max(0, r_C)
    
    # Final check sum
    s = r_A + r_B + r_C
    if s != 100:
        # Rare edge case correction
        if s > 100:
            excess = s - 100
            # Subtract from largest
            if r_A >= r_B and r_A >= r_C: r_A -= excess
            elif r_B >= r_A and r_B >= r_C: r_B -= excess
            else: r_C -= excess
        else:
            deficit = 100 - s
            if r_A >= r_B and r_A >= r_C: r_A += deficit
            elif r_B >= r_A and r_B >= r_C: r_B += deficit
            else: r_C += deficit

    return {"stay_home": r_A, "precautions": r_B, "normal": r_C}
