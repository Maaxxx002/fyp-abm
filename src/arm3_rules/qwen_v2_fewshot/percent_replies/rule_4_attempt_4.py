import math

def decide(p):
    # Helper to calculate perceived threat from recent deaths
    def get_threat(deaths_recent, deaths_earlier, day, population):
        if day <= 0:
            return 0.0
        
        # Calculate the number of days in the "recent" window
        recent_days = min(7, day)
        
        # If there are no earlier days (day < 7), we just look at the rate relative to population
        # The description shows totals. We want a sense of danger.
        # Let's normalize by population and time to get an intensity metric.
        
        # Total deaths shown in recent period
        total_recent_deaths = round(deaths_recent * recent_days)
        
        # Base threat level based on absolute numbers is weak, better to use rate.
        # However, the prompt implies people react to the description text.
        # Let's derive a "panic" or "awareness" factor.
        
        # Simple heuristic: 
        # Threat increases with death rate per capita.
        # deaths_cumulative / population is a good baseline for overall severity.
        # But current action depends more on recent trends.
        
        # Let's use the ratio of recent deaths to population as a primary driver.
        # Scale it up because small numbers might feel less real unless contextualized.
        
        # Also consider trend: if deaths_earlier was 0 and now > 0, it's new/scary.
        
        return total_recent_deaths / max(population, 1)

    # 1. Compute Basic Inputs normalized to 0-1 scales where appropriate
    
    # Vulnerability: p.vulnerability is already 0-1 probability of death.
    vuln = p.vulnerability
    
    # Occupation Flexibility: p.occupation_flex is 0-1. Higher means easier to stay home.
    flex = p.occupation_flex
    
    # Response Efficacy: p.response_efficacy is 0-1. Higher means belief that precautions work.
    efficacy = p.response_efficacy
    
    # Social Norm: p.social_norm is 0-1. Proportion going about normal lives.
    # High social norm -> pressure to go out? Or visibility of disease?
    # Usually, if everyone is out, you feel safer to be out (herd behavior).
    # If everyone is staying home, you might feel pressured to stay home too.
    # Let's assume high social_norm (people acting normal) pushes towards C (Normal).
    social_norm = p.social_norm
    
    # Current Action Bias: People tend to stick with what they are doing (status quo bias).
    current_action = p.current_action
    
    # Threat Assessment
    # Recent deaths magnitude
    recent_days = min(7, p.day)
    total_recent_deaths = round(p.deaths_7day_mean * recent_days)
    
    # Earlier deaths magnitude
    earlier_days = min(7, max(0, p.day - 7))
    total_earlier_deaths = round(p.deaths_7day_mean_7d_ago * earlier_days) if p.day >= 7 else 0
    
    # Cumulative deaths
    total_cumulative_deaths = round(p.deaths_cumulative)
    
    # Death Rate Proxy (per capita)
    # Using cumulative deaths over population gives long-term risk perception
    cum_rate = total_cumulative_deaths / max(p.population, 1)
    
    # Recent Trend Factor
    # If recent > earlier, rising panic. If equal/stable, steady state.
    trend_factor = 0
    if total_earlier_deaths == 0:
        if total_recent_deaths > 0:
            trend_factor = 1.0 # New outbreak spike
        else:
            trend_factor = 0.0
    else:
        trend_factor = (total_recent_deaths - total_earlier_deaths) / max(total_earlier_deaths, 1)
        # Cap trend influence
        trend_factor = max(-1.0, min(1.0, trend_factor))

    # Perceived Danger Score (D)
    # Combines vulnerability, cumulative rate, and recent trend
    # Weighting: Vulnerability is personal. Cumulative is town-wide context. Trend is urgency.
    D = (vuln * 2.0) + (cum_rate * 50.0) + (trend_factor * 0.5)
    D = max(0.0, D)

    # 2. Determine Probabilities using a Logistic-like model or Weighted Scores
    
    # Scores for each option A (Stay Home), B (Precautions), C (Normal)
    
    # --- Option C: Go out and carry on as normal ---
    # Driven by: Low Danger, High Social Norm, Low Efficacy (don't believe in protection), 
    #            Low Flexibility (can't stay home anyway?), Status Quo (currently normal)
    
    score_C = 0.0
    
    # Inverse danger: Less danger -> higher C
    score_C += (1.0 - min(D, 1.0)) * 2.0
    
    # Social Norm: If others are normal, I am normal.
    score_C += social_norm * 3.0
    
    # Efficacy: If I don't think precautions help, why bother? Stick to normal.
    # Note: Low efficacy boosts C relative to B.
    score_C += (1.0 - efficacy) * 1.5
    
    # Flexibility: If I can't stay home (low flex), I must go out. 
    # Does this push to Normal or Precautions? Usually Normal if forced.
    score_C += (1.0 - flex) * 1.0
    
    # Status Quo
    if current_action == "normal":
        score_C += 4.0
    elif current_action == "precautions":
        score_C -= 1.0
    elif current_action == "stay_home":
        score_C -= 2.0
        
    # Age/Vulnerability specific: Young/Low Vuln prefer Normal more strongly than Old/High Vuln
    # Already captured in D via vulnerability, but let's add explicit age band weight if needed.
    # Age bands 0-3 are generally lower risk. 8-9 high.
    # If vuln is very low, C gets a boost.
    if vuln < 0.001:
        score_C += 1.0


    # --- Option A: Stay at home ---
    # Driven by: High Danger, High Flexibility, High Efficacy (if they think isolation works? 
    #            Actually, response efficacy usually refers to precautions like masks/distancing.
    #            Staying home is a precaution. So high efficacy supports A and B.)
    #            Low Social Norm (everyone else is hiding, so I should too?)
    #            Status Quo
    
    score_A = 0.0
    
    # Direct Danger: High danger -> Stay Home
    score_A += min(D, 1.5) * 3.0
    
    # Flexibility: Can I do it?
    score_A += flex * 2.0
    
    # Efficacy: Do I believe protective actions work? Yes -> Supports A and B.
    score_A += efficacy * 1.0
    
    # Social Norm: If few people are going out (low social_norm), it feels safer/normative to stay home.
    score_A += (1.0 - social_norm) * 1.5
    
    # Status Quo
    if current_action == "stay_home":
        score_A += 4.0
    elif current_action == "precautions":
        score_A += 1.0 # Moving from precautions to full lock-down is plausible if scared
    elif current_action == "normal":
        score_A -= 1.0
        
    # Vulnerability Specifics: High vuln pushes to A strongly.
    if vuln > 0.05:
        score_A += 2.0


    # --- Option B: Go out, but take precautions ---
    # Driven by: Moderate Danger, High Efficacy, Medium/Low Flexibility (Can't fully stay home but can mitigate),
    #            Status Quo
    
    score_B = 0.0
    
    # Moderate Danger: Too dangerous for Normal, not enough for Full Lockdown (or can't afford it).
    # Peak preference often around medium D.
    # Let's use a bell curve-ish shape or just linear components.
    
    # Efficacy: Strongly drives B. "I believe precautions protect me."
    score_B += efficacy * 3.0
    
    # Flexibility: If flexibility is low, I *must* go out, so I choose B instead of A.
    # If flexibility is high, I might choose A. So B is preferred when flex is moderate-low?
    # Actually, if I can stay home (high flex) AND I'm scared (high D), I pick A.
    # If I can't stay home (low flex) AND I'm scared (high D), I pick B.
    # So B is boosted by LOW flex and HIGH danger/efficacy.
    
    score_B += (1.0 - flex) * 1.5
    
    # Danger: Needs some danger to justify precautions over normal.
    score_B += min(D, 1.0) * 1.5
    
    # Social Norm: Neutral or slight negative if everyone is normal (peer pressure to drop precautions?)
    # Or positive if norms are mixed? Let's say low social norm (others cautious) supports B/A.
    score_B += (1.0 - social_norm) * 0.5
    
    # Status Quo
    if current_action == "precautions":
        score_B += 4.0
    elif current_action == "stay_home":
        score_B += 1.0 # Relaxing restrictions
    elif current_action == "normal":
        score_B += 1.0 # Adding restrictions due to fear
    
    # Interaction: If D is very high and Flex is very low, B is the only viable safe option.
    if D > 1.0 and flex < 0.3:
        score_B += 2.0


    # 3. Normalize scores to probabilities
    
    # Ensure scores are non-negative for softmax/exp approach, or just use raw scores if we map them.
    # Using exponential weighting (Softmax) is standard for choice models.
    
    # Shift scores to make them comparable. 
    # We want relative differences to matter.
    
    # To prevent overflow, subtract max score before exp
    max_score = max(score_A, score_B, score_C)
    
    exp_A = math.exp(score_A - max_score)
    exp_B = math.exp(score_B - max_score)
    exp_C = math.exp(score_C - max_score)
    
    sum_exp = exp_A + exp_B + exp_C
    
    prob_A = exp_A / sum_exp
    prob_B = exp_B / sum_exp
    prob_C = exp_C / sum_exp
    
    # Convert to percentages and round to whole numbers
    pct_A = int(round(prob_A * 100))
    pct_B = int(round(prob_B * 100))
    pct_C = int(round(prob_C * 100))
    
    # Adjust rounding errors to ensure sum is 100
    diff = 100 - (pct_A + pct_B + pct_C)
    
    # Add/subtract difference to the largest component to minimize distortion
    if diff != 0:
        if pct_A >= pct_B and pct_A >= pct_C:
            pct_A += diff
        elif pct_B >= pct_A and pct_B >= pct_C:
            pct_B += diff
        else:
            pct_C += diff
            
    # Final sanity check: ensure non-negative
    pct_A = max(0, pct_A)
    pct_B = max(0, pct_B)
    pct_C = max(0, pct_C)
    
    # Re-adjust if clamping broke the sum (unlikely with these ranges but possible)
    total = pct_A + pct_B + pct_C
    if total != 100:
        # Force adjust largest again
        if pct_A >= pct_B and pct_A >= pct_C:
            pct_A += (100 - total)
        elif pct_B >= pct_A and pct_B >= pct_C:
            pct_B += (100 - total)
        else:
            pct_C += (100 - total)

    return {"stay_home": pct_A, "precautions": pct_B, "normal": pct_C}
