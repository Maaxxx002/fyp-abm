import math

def decide(p):
    # Helper to clamp values between 0 and 1
    def clamp(val, min_val=0.0, max_val=1.0):
        return max(min_val, min(max_val, val))

    # Extract features from p
    population = float(p.population)
    day = float(p.day)
    deaths_7day_mean = float(p.deaths_7day_mean)
    deaths_7day_mean_7d_ago = float(p.deaths_7day_mean_7d_ago)
    deaths_cumulative = float(p.deaths_cumulative)
    social_norm = float(p.social_norm)
    age_band = int(p.age_band)
    vulnerability = float(p.vulnerability)
    occupation_flex = float(p.occupation_flex)
    response_efficacy = float(p.response_efficacy)
    current_action = str(p.current_action)

    # Calculate derived metrics
    
    # 1. Perceived Risk / Severity based on recent deaths trend
    # Recent deaths total (approximate count in last 7 days or since start)
    recent_days_count = min(7.0, day) if day > 0 else 0.0
    recent_deaths_total = deaths_7day_mean * recent_days_count
    
    # Earlier deaths total for comparison
    earlier_days_count = max(0.0, min(7.0, day - 7.0)) if day > 7 else 0.0
    earlier_deaths_total = deaths_7day_mean_7d_ago * earlier_days_count
    
    # Trend factor: Is it getting worse?
    # If both are 0, trend is neutral/low.
    if earlier_deaths_total == 0:
        if recent_deaths_total == 0:
            trend_factor = 0.0
        else:
            trend_factor = 1.0 # New cases appearing
    else:
        ratio = recent_deaths_total / earlier_deaths_total
        # Cap the ratio effect to avoid extreme spikes
        trend_factor = clamp(ratio - 1.0, -1.0, 2.0) 

    # Base fear from cumulative deaths relative to population size
    # Using a logarithmic scale or normalized proportion to prevent saturation too early
    death_rate_per_capita = deaths_cumulative / population if population > 0 else 0
    # Normalize death impact: 1% death rate might be very high fear. 
    # Let's use a sigmoid-like function for "Fear"
    # Fear increases with vulnerability and perceived severity of outbreak
    base_fear = clamp(death_rate_per_capita * 50.0 + trend_factor * 0.2 + (deaths_7day_mean / 10.0), 0.0, 1.0)
    
    # Personal Vulnerability Adjustment
    # Higher vulnerability -> higher personal risk perception
    personal_risk_score = clamp(base_fear * (0.5 + vulnerability * 10.0), 0.0, 1.0)
    
    # 2. Social Pressure / Norms
    # High social norm means many people are going out normally. This reduces pressure to stay home.
    # Low social norm means many are staying home/precautions. This increases pressure to conform.
    social_conformity_pressure = 1.0 - social_norm
    
    # 3. Efficacy and Flexibility
    # Response efficacy: How much they believe precautions work. High efficacy -> more likely to choose B or A.
    # Occupation flex: How easy it is to stay home. High flex -> more likely to choose A.
    
    # 4. Current Action Bias (Inertia)
    # People tend to stick with their current behavior unless incentives change significantly.
    inertia_weight = 0.4
    
    # Calculate raw scores for each option
    
    # Option A: Stay at Home
    score_A = 0.0
    # Motivated by high personal risk, low social norm (everyone else staying home), high flexibility
    score_A += personal_risk_score * 0.6
    score_A += social_conformity_pressure * 0.3
    score_A += occupation_flex * 0.4
    # Negative if social norm is very high (FOMO or economic necessity implied by others working)
    score_A -= social_norm * 0.2
    # Inertia
    if current_action == "stay_home":
        score_A += inertia_weight
    elif current_action == "precautions":
        score_A += inertia_weight * 0.3
    elif current_action == "normal":
        score_A -= inertia_weight * 0.5
        
    # Option B: Go out, but take precautions
    score_B = 0.0
    # Motivated by moderate/high personal risk, high response efficacy, moderate social norms
    score_B += personal_risk_score * 0.4
    score_B += response_efficacy * 0.5
    # Precautions are often chosen when one wants to go out but feels some risk
    score_B += (1.0 - occupation_flex) * 0.1 # Less flexible jobs might still need to go out but can't fully isolate? Or maybe opposite. Let's say if you can't stay home, you might take precautions.
    score_B += social_conformity_pressure * 0.2
    # Inertia
    if current_action == "precautions":
        score_B += inertia_weight
    elif current_action == "stay_home":
        score_B += inertia_weight * 0.5
    elif current_action == "normal":
        score_B += inertia_weight * 0.2

    # Option C: Go out and carry on as normal
    score_C = 0.0
    # Motivated by low personal risk, high social norm (everyone doing it), low response efficacy
    score_C += (1.0 - personal_risk_score) * 0.5
    score_C += social_norm * 0.4
    score_C += (1.0 - response_efficacy) * 0.3
    score_C += (1.0 - occupation_flex) * 0.1 # Harder to stay home? No, if hard to stay home, you go out. But this overlaps with C vs B.
    # Actually, if occupation_flex is low, you MUST go out. So C or B.
    # If occupation_flex is high, you CAN stay home.
    # Let's adjust: Low flex pushes towards C/B, High flex allows A.
    # Score C benefits from low risk and high social norm.
    if current_action == "normal":
        score_C += inertia_weight
    elif current_action == "precautions":
        score_C += inertia_weight * 0.2
    elif current_action == "stay_home":
        score_C -= inertia_weight * 0.5

    # Normalize scores to probabilities using Softmax
    # Temperature parameter to control sharpness of decision
    temperature = 0.8
    
    exp_A = math.exp(score_A / temperature)
    exp_B = math.exp(score_B / temperature)
    exp_C = math.exp(score_C / temperature)
    
    sum_exp = exp_A + exp_B + exp_C
    
    prob_A = exp_A / sum_exp
    prob_B = exp_B / sum_exp
    prob_C = exp_C / sum_exp
    
    # Convert to percentages and round to integers
    # We need whole numbers that add up to 100.
    # Standard rounding might not sum to 100. Use largest remainder method.
    
    percents = [prob_A * 100, prob_B * 100, prob_C * 100]
    rounded = [int(x) for x in percents]
    remainders = [percents[i] - rounded[i] for i in range(3)]
    
    total_rounded = sum(rounded)
    diff = 100 - total_rounded
    
    # Add the remaining units to the indices with the largest remainders
    if diff != 0:
        # Sort indices by remainder descending
        indices = sorted(range(3), key=lambda k: remainders[k], reverse=True)
        for i in range(abs(diff)):
            idx = indices[i % 3]
            if diff > 0:
                rounded[idx] += 1
            else:
                rounded[idx] -= 1
                
    # Ensure non-negative
    rounded = [max(0, r) for r in rounded]
    
    # Final check sum
    final_sum = sum(rounded)
    if final_sum != 100:
        # Adjust the largest value to fix sum
        max_idx = rounded.index(max(rounded))
        rounded[max_idx] += (100 - final_sum)
        
    return {
        "stay_home": rounded[0],
        "precautions": rounded[1],
        "normal": rounded[2]
    }
