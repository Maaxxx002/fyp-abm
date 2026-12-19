import math

def decide(p):
    # 1. Compute derived features based on the description template logic
    
    # deaths_recent: average * min(7, day), rounded
    days_in_window = min(7, p.day)
    recent_deaths_total = round(p.deaths_7day_mean * days_in_window)
    
    # deaths_earlier: average_7d_ago * min(7, day - 7), rounded (if day > 7 else 0)
    if p.day > 7:
        earlier_days = min(7, p.day - 7)
        earlier_deaths_total = round(p.deaths_7day_mean_7d_ago * earlier_days)
    else:
        earlier_deaths_total = 0
        
    # social_norm_percent: 100 * social_norm, rounded
    social_norm_pct = round(p.social_norm * 100)
    
    # vulnerability string "about k in M": 
    # We need to extract a numeric sense of risk. The text says "fatal in {vulnerability} cases".
    # Actually, looking at the template: "{vulnerability} writes it as 'about k in M'".
    # This implies the raw value p.vulnerability is a probability (0-1).
    # Let's use p.vulnerability directly as a risk factor.
    
    # occupation_flex_score: 10 * flex, rounded
    occ_flex_score = round(p.occupation_flex * 10)
    
    # response_efficacy_score: 10 * efficacy, rounded
    resp_eff_score = round(p.response_efficacy * 10)

    # 2. Define Base Tendencies and Modifiers
    
    # Current Action Bias (Status Quo / Inertia)
    # People tend to stick with what they are doing unless strong forces change them.
    current_bias = {"stay_home": [0.6, 0.3, 0.1], 
                    "precautions": [0.2, 0.6, 0.2], 
                    "normal": [0.1, 0.2, 0.7]}
    
    base_probs = list(current_bias[p.current_action])
    
    # 3. Calculate Factors influencing shifts
    
    # Factor A: Perceived Risk (Vulnerability + Deaths)
    # High vulnerability pushes towards Stay Home (A) or Precautions (B).
    # Recent deaths increase perceived risk.
    risk_factor = p.vulnerability * 100 + recent_deaths_total * 0.5
    
    # If risk is high, shift mass from C to B and A.
    # If risk is low, shift mass from A/B to C.
    
    # Factor B: Social Norms
    # If many people go out normally (high social_norm), pressure to conform to normal behavior increases.
    # Low social norm (few people going out) supports staying home or precautions.
    # social_norm_pct is % going about lives NORMALLY. So high pct -> more C.
    norm_pressure = social_norm_pct / 100.0
    
    # Factor C: Ability to Stay Home (Occupation Flexibility)
    # High flexibility makes A easier. Low flexibility forces B or C.
    ability_to_stay = occ_flex_score / 10.0
    
    # Factor D: Belief in Efficacy of Precautions
    # High belief in precautions makes B more attractive than C (or A if precautions aren't enough).
    belief_in_precautions = resp_eff_score / 10.0

    # 4. Constructing the Probability Vector
    
    # Start with inertia from current action
    prob_a, prob_b, prob_c = base_probs[0], base_probs[1], base_probs[2]
    
    # Adjust for Vulnerability/Age Risk
    # Very vulnerable (e.g., age_band 8-9, high vulnerability) strongly prefer A or B over C.
    # Less vulnerable prefer C or B.
    if p.vulnerability > 0.01:
        # Shift away from Normal (C)
        shift_from_c = min(prob_c, p.vulnerability * 10) 
        prob_c -= shift_from_c
        # Split between A and B based on efficacy and flexibility
        # If you can stay home easily, A gets more. If you believe in precautions, B gets more.
        weight_a = ability_to_stay
        weight_b = belief_in_precautions
        total_weight = weight_a + weight_b + 0.1 # avoid div by zero
        prob_a += shift_from_c * (weight_a / total_weight)
        prob_b += shift_from_c * (weight_b / total_weight)
        
    elif p.vulnerability < 0.001:
        # Low risk, shift towards Normal (C) if currently cautious
        shift_from_ab = (prob_a + prob_b) * 0.2 # modest shift
        prob_a -= prob_a * 0.2
        prob_b -= prob_b * 0.2
        prob_c += shift_from_ab

    # Adjust for Social Norms
    # If everyone is acting normal (high norm), peer pressure reduces A and B, increases C.
    # If few act normal (low norm), it validates A and B.
    norm_effect = (norm_pressure - 0.5) * 0.4 # centered around 50%
    
    if norm_effect > 0:
        # Pressure towards Normal
        take_from_a = prob_a * min(0.5, norm_effect)
        take_from_b = prob_b * min(0.5, norm_effect)
        prob_a -= take_from_a
        prob_b -= take_from_b
        prob_c += take_from_a + take_from_b
    else:
        # Pressure towards Caution (A/B)
        # Distribute based on ability/efficacy
        effect_magnitude = abs(norm_effect)
        take_from_c = prob_c * min(0.5, effect_magnitude)
        prob_c -= take_from_c
        
        # If I can stay home, I might choose A. If I can't, I choose B.
        if ability_to_stay > 0.5:
            prob_a += take_from_c * 0.6
            prob_b += take_from_c * 0.4
        else:
            prob_a += take_from_c * 0.2
            prob_b += take_from_c * 0.8

    # Adjust for Occupation Flexibility
    # If I cannot stay home (low flex), A becomes impossible/unlikely. Shift A to B/C.
    if ability_to_stay < 0.3:
        unfeasible_a = prob_a * (1 - ability_to_stay / 0.3)
        prob_a -= unfeasible_a
        # Where does it go? Usually to B (compromise) or C (resignation).
        # Depends on belief in precautions.
        if belief_in_precautions > 0.5:
            prob_b += unfeasible_a * 0.7
            prob_c += unfeasible_a * 0.3
        else:
            prob_b += unfeasible_a * 0.3
            prob_c += unfeasible_a * 0.7
            
    # If I can stay home very easily (high flex), A becomes more viable.
    elif ability_to_stay > 0.8:
        # Small boost to A from B/C if risk exists
        if risk_factor > 1:
            boost_a = (prob_b + prob_c) * 0.1
            prob_a += boost_a
            prob_b -= prob_b * 0.05
            prob_c -= prob_c * 0.05

    # Adjust for Response Efficacy
    # If I don't believe precautions work (low efficacy), B loses appeal relative to C (if low risk) or A (if high risk).
    if belief_in_precautions < 0.4:
        # B is less attractive. Shift B to C (if low risk) or A (if high risk/flexible).
        shift_b = prob_b * 0.2
        prob_b -= shift_b
        if p.vulnerability > 0.005 and ability_to_stay > 0.5:
            prob_a += shift_b
        else:
            prob_c += shift_b
    elif belief_in_precautions > 0.7:
        # B is very attractive.
        shift_ac = (prob_a + prob_c) * 0.1
        prob_a -= prob_a * 0.05
        prob_c -= prob_c * 0.05
        prob_b += shift_ac

    # 5. Final Normalization and Rounding
    
    # Ensure non-negative
    prob_a = max(0, prob_a)
    prob_b = max(0, prob_b)
    prob_c = max(0, prob_c)
    
    # Normalize sum to 1
    total = prob_a + prob_b + prob_c
    if total == 0:
        return {"stay_home": 0.33, "precautions": 0.33, "normal": 0.34}
        
    prob_a /= total
    prob_b /= total
    prob_c /= total
    
    # Convert to percentages integers that sum to 100
    # Use largest remainder method for integer rounding
    percents = [prob_a * 100, prob_b * 100, prob_c * 100]
    int_percents = [int(x) for x in percents]
    remainders = [percents[i] - int_percents[i] for i in range(3)]
    
    diff = 100 - sum(int_percents)
    
    # Sort indices by remainder descending
    indices = sorted(range(3), key=lambda k: remainders[k], reverse=True)
    
    for i in range(diff):
        int_percents[indices[i]] += 1
        
    return {
        "stay_home": int_percents[0] / 100.0,
        "precautions": int_percents[1] / 100.0,
        "normal": int_percents[2] / 100.0
    }
