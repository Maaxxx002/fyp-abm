import math

def decide(p):
    """
    Calculates the probability distribution for choosing options A (Stay home), 
    B (Precautions), and C (Normal) based on the provided attributes.
    
    The model uses a logistic regression-like approach where features are transformed
    into log-odds scores, then converted to probabilities via softmax.
    """
    
    # Helper to safely handle division by zero or invalid logs
    def safe_log(x):
        if x <= 0:
            return -10.0 # Very low score
        return math.log(x)

    # --- Feature Engineering ---
    
    # 1. Perceived Risk / Severity
    # Vulnerability is the primary driver of risk perception.
    # We scale it up because raw vulnerability values can be very small.
    vuln_score = p.vulnerability * 1000  # Scale factor
    
    # Deaths context: Recent deaths increase perceived risk.
    # Using the rounded total as described in the prompt logic roughly.
    days_recent = min(7, p.day)
    recent_deaths_total = round(p.deaths_7day_mean * days_recent)
    
    days_earlier = max(0, p.day - 7)
    earlier_deaths_total = round(p.deaths_7day_mean_7d_ago * days_earlier) if days_earlier > 0 else 0
    
    # Trend: Is the situation getting worse?
    trend_factor = 0
    if earlier_deaths_total > 0:
        trend_factor = (recent_deaths_total - earlier_deaths_total) / max(1, earlier_deaths_total)
    elif recent_deaths_total > 0:
        trend_factor = 1.0
        
    # Cumulative deaths normalized by population size
    pop_norm_cumulative = p.deaths_cumulative / max(1, p.population)
    
    # Overall Risk Score
    # High vulnerability + high recent deaths + increasing trend -> High Risk
    risk_score = (vuln_score * 2.0) + \
                 (recent_deaths_total * 0.5) + \
                 (trend_factor * 5.0) + \
                 (pop_norm_cumulative * 10000 * 0.1) # Small weight for cumulative relative to pop
    
    # 2. Efficacy of Action
    # Response efficacy drives the choice between Precautions and Normal/Stay Home.
    # High efficacy makes precautions more attractive than doing nothing (normal).
    # It also slightly reduces the need for extreme stay-home if precautions work well.
    eff_score = p.response_efficacy * 10.0
    
    # 3. Social Norms
    # If most people are going about their lives normally, there is social pressure to do so.
    # Low social norm (people staying away) increases the likelihood of staying away.
    # Here, social_norm is fraction going about lives NORMALLY.
    # So high social_norm -> higher probability of C (Normal).
    # Low social_norm -> lower probability of C, higher probability of A/B.
    norm_pressure = p.social_norm * 10.0
    
    # 4. Occupation Flexibility
    # High flexibility makes Stay Home easier.
    flex_score = p.occupation_flex * 10.0
    
    # 5. Current Behavior (Inertia/Habit)
    # People tend to stick with what they are currently doing.
    current_bias_A = 0
    current_bias_B = 0
    current_bias_C = 0
    
    if p.current_action == "stay_home":
        current_bias_A = 8.0
        current_bias_B = 2.0
        current_bias_C = -5.0
    elif p.current_action == "precautions":
        current_bias_A = 2.0
        current_bias_B = 8.0
        current_bias_C = -5.0
    else: # normal
        current_bias_A = -5.0
        current_bias_B = 2.0
        current_bias_C = 8.0

    # 6. Age Band Specifics
    # Older age bands generally have higher vulnerability already captured in p.vulnerability.
    # However, psychological factors might differ. We rely mostly on vulnerability here.
    # Younger people might underestimate risk despite data, but we assume rational response to presented stats.
    
    # --- Logit Scores Calculation ---
    
    # Option A: Stay at Home
    # Driven by: High Risk, Low Social Norm (pressure to isolate), High Flexibility, Current Habit A.
    # Inhibited by: High Efficacy of Precautions (if precautions work, why stay home?), Low Flexibility.
    logit_A = (risk_score * 1.5) + \
              ((1.0 - p.social_norm) * 10.0) + \
              (flex_score * 1.0) + \
              current_bias_A - \
              (eff_score * 0.5) 
    
    # Option B: Go out, take precautions
    # Driven by: Moderate-High Risk, High Efficacy, Social Norms (middle ground), Current Habit B.
    # This is often the default "rational" compromise when risk is present but not overwhelming or life is possible.
    logit_B = (risk_score * 1.0) + \
              (eff_score * 2.0) + \
              current_bias_B + \
              (p.social_norm * 2.0) # Slight boost from norms if not extreme isolation? Actually norms usually pull towards C. Let's adjust.
              
    # Re-evaluating Norms for B:
    # If everyone is acting normal (high social_norm), B is less likely than C, but more likely than A?
    # If everyone is isolating (low social_norm), B is less likely than A?
    # Let's treat Norms primarily as a push towards C.
    # So for B, norms don't help much unless risk is high enough to prevent C but low enough to allow going out.
    
    logit_B = (risk_score * 1.2) + \
              (eff_score * 2.5) + \
              current_bias_B + \
              (1.0 - abs(risk_score - 5)) * 0.5 # Peak around moderate risk? No, let's keep it simple.
              
    # Let's refine the weights based on examples.
    # Example 1: Old, High Vuln, Low Eff, High Flex, Current Normal -> A=14, B=28, C=58.
    #   Risk is high. But C is highest. Why? Social Norm is 0.37 (moderate). Current action Normal.
    #   Wait, if current is Normal, bias pushes C.
    #   If vuln is high (0.078), risk is high.
    #   But eff is low (0.43).
    #   Result favors C.
    
    # Example 2: Young, Low Vuln, Med Eff, Current Precautions -> A=16, B=72, C=12.
    #   Current bias B is strong.
    #   Vuln is tiny. Risk is low.
    #   But B is chosen. Because current action was B.
    
    # Example 3: Old, High Vuln, Low Eff, Current Normal, Late Day, Low Recent Deaths -> A=5, B=18, C=77.
    #   High vuln, but recent deaths 0. Cumulative deaths exist.
    #   Current Normal dominates.
    
    # Example 4: Middle Age, Low Vuln, Low Eff, Current Normal -> A=5, B=30, C=65.
    #   Similar.
    
    # Example 5: Middle Age, Low Vuln, High Eff, Current Precautions -> A=10, B=75, C=15.
    #   High Eff boosts B. Current Bias B boosts B.
    
    # Example 6: Middle Age, Low Vuln, Very High Eff, Current Precautions -> A=13, B=82, C=5.
    #   Even higher B.
    
    # Example 7: Old, Med Vuln, Med Eff, Current Precautions -> A=37, B=57, C=6.
    #   Higher A than previous due to older age/vuln?
    
    # Let's construct logits carefully.
    
    # Base scores
    s_A = 0
    s_B = 0
    s_C = 0
    
    # 1. Vulnerability/Risk Impact
    # High vulnerability increases A and B, decreases C.
    # Use log(vuln+epsilon) to spread out the small values? Or linear scaled?
    # Given the range 1e-5 to 0.078, linear scaling might make young people seem identical.
    # Let's use a sigmoid-like transform or just scaled linearly with a cap.
    risk_factor = min(1.0, p.vulnerability * 10) # Caps at 0.1 vuln
    
    s_A += risk_factor * 20
    s_B += risk_factor * 15
    s_C -= risk_factor * 10
    
    # 2. Recent Death Activity
    # Increases perception of danger.
    death_activity = min(1.0, recent_deaths_total / 10.0) # 10+ deaths in week is max effect
    
    s_A += death_activity * 10
    s_B += death_activity * 5
    s_C -= death_activity * 5
    
    # 3. Social Norm (Fraction acting normally)
    # High norm -> High C, Low A.
    s_C += p.social_norm * 30
    s_A -= p.social_norm * 15
    s_B -= p.social_norm * 5
    
    # 4. Response Efficacy
    # High efficacy -> Makes precautions effective, so B becomes very attractive compared to C.
    # Also reduces need for A if B works.
    s_B += p.response_efficacy * 25
    s_C -= p.response_efficacy * 10
    s_A -= p.response_efficacy * 5
    
    # 5. Occupation Flexibility
    # High flex -> Easier to stay home.
    s_A += p.occupation_flex * 15
    s_B += p.occupation_flex * 5 # Can still go out with precautions easily? Maybe neutral.
    s_C -= p.occupation_flex * 5 # Less reason to force oneself out if can stay? Or irrelevant.
    
    # 6. Current Action Bias (Strongest predictor usually)
    if p.current_action == "stay_home":
        s_A += 40
        s_B += 10
        s_C -= 20
    elif p.current_action == "precautions":
        s_A += 10
        s_B += 40
        s_C -= 20
    else: # normal
        s_A -= 20
        s_B += 10
        s_C += 40
        
    # 7. Age Band Adjustment (Psychological)
    # Younger people might discount risk more heavily unless forced by social norms.
    # Older people might be more compliant.
    # This is subtle. Let's add a small term.
    if p.age_band >= 6: # 50s+
        s_A += 5
        s_B += 5
        s_C -= 5
    elif p.age_band <= 2: # Under 25
        s_A -= 5
        s_B -= 5
        s_C += 5

    # Combine and Softmax
    # Shift scores to avoid overflow
    max_s = max(s_A, s_B, s_C)
    e_A = math.exp(s_A - max_s)
    e_B = math.exp(s_B - max_s)
    e_C = math.exp(s_C - max_s)
    
    sum_e = e_A + e_B + e_C
    
    prob_A = e_A / sum_e
    prob_B = e_B / sum_e
    prob_C = e_C / sum_e
    
    # Convert to percentages, whole numbers, summing to 100
    # Standard rounding might break sum=100. Use largest remainder method.
    percents = [prob_A * 100, prob_B * 100, prob_C * 100]
    ints = [int(x) for x in percents]
    remainders = [percents[i] - ints[i] for i in range(3)]
    
    diff = 100 - sum(ints)
    
    # Sort indices by remainder descending
    indices = sorted(range(3), key=lambda k: remainders[k], reverse=True)
    
    for i in range(diff):
        ints[indices[i % 3]] += 1
        
    return {
        "stay_home": ints[0],
        "precautions": ints[1],
        "normal": ints[2]
    }
