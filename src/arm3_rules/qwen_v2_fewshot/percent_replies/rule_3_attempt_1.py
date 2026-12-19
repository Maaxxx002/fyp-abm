import math

def decide(p):
    # 1. Compute derived features from the description template
    
    # Deaths in recent period (past 7 days)
    # deaths_recent shows average * min(7, day), rounded
    recent_days = min(7, p.day)
    deaths_recent_total = round(p.deaths_7day_mean * recent_days)
    
    # Deaths in earlier period (before past 7 days)
    # deaths_earlier shows average_7d_ago * max(0, day - 7), rounded
    if p.day > 7:
        earlier_days = p.day - 7
        deaths_earlier_total = round(p.deaths_7day_mean_7d_ago * earlier_days)
    else:
        deaths_earlier_total = 0
        
    # Cumulative deaths
    deaths_cum = round(p.deaths_cumulative)
    
    # Social norm percentage
    social_norm_pct = round(p.social_norm * 100)
    
    # Vulnerability phrasing "about k in M"
    # We don't strictly need the string for calculation, but we use the raw vulnerability value.
    # The prompt says {vulnerability} writes it as "about k in M". 
    # Usually this implies a low probability. Let's assume the raw float `p.vulnerability` is the key driver.
    
    # Occupation flex scale 0-10
    occ_flex_scale = round(p.occupation_flex * 10)
    
    # Response efficacy scale 0-10
    resp_eff_scale = round(p.response_efficacy * 10)
    
    # Age band 0-9
    age = p.age_band
    
    # Current action
    current = p.current_action

    # 2. Build a heuristic model based on observed examples and psychological drivers
    
    # Base probabilities before adjustments
    # Start with neutral or slightly precautionary bias due to disease presence
    prob_A = 0.33 # Stay home
    prob_B = 0.34 # Precautions
    prob_C = 0.33 # Normal
    
    # Factor 1: Perceived Risk (Deaths & Trend)
    # Higher recent deaths increase staying home/precautions.
    # If deaths are trending down (recent < earlier), risk perception might drop slightly less than absolute numbers suggest, 
    # but generally cumulative and recent counts matter.
    
    # Normalize death impact by population size roughly? Or just raw counts since town size is fixed in examples (15000).
    # Let's create a "risk_score"
    # Recent deaths per day is a strong signal.
    recent_rate = p.deaths_7day_mean
    total_deaths_signal = deaths_cum + deaths_recent_total
    
    # Risk increases A and B, decreases C
    if recent_rate > 0.5:
        prob_A += 0.15
        prob_B += 0.10
        prob_C -= 0.25
    elif recent_rate > 0.1:
        prob_A += 0.08
        prob_B += 0.05
        prob_C -= 0.13
    elif recent_rate > 0:
        prob_A += 0.03
        prob_B += 0.02
        prob_C -= 0.05
        
    if deaths_cum > 40:
        prob_A += 0.05
        prob_B += 0.03
        prob_C -= 0.08
    elif deaths_cum > 10:
        prob_A += 0.02
        prob_B += 0.01
        prob_C -= 0.03

    # Factor 2: Vulnerability (Age)
    # Older people (higher age_band) have higher vulnerability -> more likely to stay home or take precautions.
    # Younger people (low age_band) -> more likely to go out normally.
    
    if age >= 7: # 60s, 70s, 80+
        prob_A += 0.20
        prob_B += 0.10
        prob_C -= 0.30
    elif age >= 5: # 40s, 50s
        prob_A += 0.10
        prob_B += 0.05
        prob_C -= 0.15
    elif age <= 2: # Under 30
        prob_A -= 0.10
        prob_B -= 0.05
        prob_C += 0.15
    elif age == 3: # 25-29
        pass # Neutral-ish
        
    # Factor 3: Social Norms
    # High social norm (people going about lives normally) encourages option C.
    # Low social norm encourages A/B.
    
    if social_norm_pct > 70:
        prob_C += 0.15
        prob_A -= 0.10
        prob_B -= 0.05
    elif social_norm_pct > 50:
        prob_C += 0.08
        prob_A -= 0.05
        prob_B -= 0.03
    elif social_norm_pct < 30:
        prob_C -= 0.10
        prob_A += 0.05
        prob_B += 0.05
        
    # Factor 4: Ability to Stay Home (Occupation Flexibility)
    # High flexibility makes A easier/more attractive.
    # Low flexibility forces B or C.
    
    if occ_flex_scale >= 8:
        prob_A += 0.10
        prob_C -= 0.05
        prob_B -= 0.05
    elif occ_flex_scale <= 3:
        prob_A -= 0.15
        prob_C += 0.05
        prob_B += 0.10 # If you can't stay home, you might be forced to go out, possibly with precautions if you believe they work.

    # Factor 5: Response Efficacy (Belief that precautions work)
    # High belief boosts B. If very high and risk is present, might also boost A (if staying home is seen as ultimate precaution) or reduce C.
    # Low belief reduces B, potentially shifting to C (if fatalism) or A (if fear without trust in partial measures?).
    # Usually, high efficacy -> B. Low efficacy -> C (carry on) or A (extreme avoidance if scared).
    
    if resp_eff_scale >= 7:
        prob_B += 0.15
        prob_C -= 0.10
        prob_A -= 0.05 # Prefer targeted precautions over full lockdown if confident in them? Or maybe A stays same. Let's shift C to B.
    elif resp_eff_scale <= 3:
        prob_B -= 0.10
        prob_C += 0.10
        # If you don't believe precautions work, and you are scared, you might stay home (A). 
        # But often low efficacy leads to "nothing works, so I'll live my life" (C).
        # Let's look at example: day=108, eff=0.859 (high), action=stay_home -> A=50, B=45.
        # Example: day=1, eff=0.228 (low), action=normal -> A=3, B=17, C=80.
        # So low efficacy strongly correlates with C.
        
    # Factor 6: Status Quo Bias / Current Action
    # People tend to stick with what they are doing unless driven otherwise.
    
    if current == "stay_home":
        prob_A += 0.10
        prob_B -= 0.05
        prob_C -= 0.05
    elif current == "precautions":
        prob_B += 0.10
        prob_A -= 0.03
        prob_C -= 0.07
    elif current == "normal":
        prob_C += 0.10
        prob_A -= 0.05
        prob_B -= 0.05

    # 3. Post-processing and Normalization
    
    # Ensure non-negative
    prob_A = max(0.0, prob_A)
    prob_B = max(0.0, prob_B)
    prob_C = max(0.0, prob_C)
    
    # Normalize to sum to 1
    total = prob_A + prob_B + prob_C
    if total > 0:
        prob_A /= total
        prob_B /= total
        prob_C /= total
    else:
        # Fallback if all zeroed out
        prob_A, prob_B, prob_C = 0.33, 0.34, 0.33

    # Convert to integers summing to 100
    # Standard rounding method for percentages
    pcts = [prob_A * 100, prob_B * 100, prob_C * 100]
    rounded_pcts = [int(round(x)) for x in pcts]
    
    # Adjust to ensure sum is exactly 100
    diff = 100 - sum(rounded_pcts)
    
    # Distribute difference to the largest fractional parts or simply adjust the largest probability
    # To keep it simple and deterministic:
    if diff != 0:
        # Find index of largest probability to absorb error, or distribute
        # Simple approach: add/subtract 1 from the largest values until sum is 100
        # Sort indices by original float value descending
        indices = sorted(range(3), key=lambda i: pcts[i], reverse=True)
        
        for _ in range(abs(diff)):
            idx = indices[0] # Try adjusting the most probable one first
            if diff > 0:
                rounded_pcts[idx] += 1
                diff -= 1
            else:
                rounded_pcts[idx] -= 1
                diff += 1
                
            # Re-sort to see which is now largest/smallest for next iteration? 
            # Actually, just cycling through largest ones is fine for small diffs.
            # Update indices if necessary, but usually diff is small (-2 to 2).
            
    return {"stay_home": rounded_pcts[0], "precautions": rounded_pcts[1], "normal": rounded_pcts[2]}
