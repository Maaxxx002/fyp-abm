import math

def decide(p):
    """
    Calculates the probability of choosing each option (Stay Home, Precautions, Normal)
    based on the person's attributes and the disease context.
    
    The model uses a utility-based approach where utilities for each action are computed
    from risk perception, social norms, personal vulnerability, efficacy beliefs, 
    occupation flexibility, and status quo bias.
    """
    
    # 1. Extract raw values
    population = p.population
    day = p.day
    deaths_7day_mean = p.deaths_7day_mean
    deaths_7day_mean_7d_ago = p.deaths_7day_mean_7d_ago
    deaths_cumulative = p.deaths_cumulative
    social_norm = p.social_norm  # Fraction of people going about lives normally
    age_band = p.age_band
    vulnerability = p.vulnerability
    occupation_flex = p.occupation_flex
    response_efficacy = p.response_efficacy
    current_action = p.current_action
    
    # 2. Compute derived features used in the description text logic (for consistency/context)
    
    # Recent deaths total shown: avg * min(7, day) rounded
    recent_days_count = min(7, day) if day > 0 else 0
    deaths_recent_total = round(deaths_7day_mean * recent_days_count)
    
    # Earlier deaths total shown: avg_7d_ago * min(7, day - 7) rounded
    earlier_days_count = max(0, min(7, day - 7))
    deaths_earlier_total = round(deaths_7day_mean_7d_ago * earlier_days_count)
    
    # Cumulative deaths rounded
    deaths_cum_rounded = round(deaths_cumulative)
    
    # Social norm percentage
    social_norm_pct = round(social_norm * 100)
    
    # Occupation flex scale 0-10
    occ_flex_scale = round(occupation_flex * 10)
    
    # Response efficacy scale 0-10
    resp_eff_scale = round(response_efficacy * 10)
    
    # Vulnerability representation "about k in M" is complex to invert perfectly without exact formatting rules,
    # but we use the raw `vulnerability` float directly for calculations as it represents the fatal chance.

    # 3. Define Utilities for Actions A (Stay Home), B (Precautions), C (Normal)
    
    # Base Risk Perception
    # Higher cumulative deaths relative to population increases perceived threat.
    # Logarithmic scaling to prevent extreme sensitivity at high death counts.
    if population > 0:
        death_rate_per_capita = deaths_cumulative / population
    else:
        death_rate_per_capita = 0
        
    # Threat level factor: combines absolute severity (cumulative) and trend (recent vs earlier)
    # If recent > earlier, trend is increasing -> higher threat
    trend_factor = 1.0
    if deaths_7day_mean > deaths_7day_mean_7d_ago:
        trend_factor = 1.2
    elif deaths_7day_mean < deaths_7day_mean_7d_ago:
        trend_factor = 0.8
        
    # Personal Vulnerability Factor: High for elderly/immunocompromised bands
    # Age band 9 (80+) has highest vulnerability, 0 (under 10) lowest in this specific dataset context usually, 
    # but here vulnerability is given explicitly. We use it directly.
    # However, psychological impact might be non-linear. Let's use sqrt or linear. Linear seems reasonable for risk aversion.
    vuln_impact = vulnerability * 100  # Scale up to make it significant against other factors
    
    # Social Pressure Factor
    # If most people are normal (high social_norm), there is pressure to go out (reduce A, increase C).
    # If few people are normal (low social_norm), there is support for staying home/precautions.
    # social_norm is fraction acting normally.
    # Pressure_to_conform_normal = social_norm
    # Support_for_precaution = 1 - social_norm
    
    # Efficacy Belief
    # High response_efficacy means precautions work well. This boosts B and A relative to C.
    # Low response_efficacy makes people feel helpless or that precautions don't matter, potentially boosting C (fatalism) or just lowering B/A utility.
    # Usually, high self-efficacy/response-efficacy promotes protective behavior.
    
    # Occupation Flexibility
    # High occupation_flex means easy to stay home. Boosts A.
    # Low occupation_flex means hard to stay home. Penalizes A heavily.
    
    # Status Quo Bias
    # People tend to stick with their current action.
    
    # --- Utility Calculations ---
    
    # Common components
    base_utility = 0.5
    
    # Utility for A: Stay Home
    # Benefits: Safety (reduced risk exposure), aligned with low social norm (if everyone stays home).
    # Costs: Loss of freedom/social interaction, job difficulty (low flex).
    
    u_A = 0.0
    # Safety benefit: proportional to vulnerability and threat
    safety_gain_A = vuln_impact * trend_factor * (death_rate_per_capita + 0.001)**0.5 * 10
    u_A += safety_gain_A
    
    # Job cost: High flex reduces cost. Low flex increases penalty.
    # If flex is 1 (easy), penalty is 0. If flex is 0 (impossible), penalty is high.
    job_penalty_A = (1 - occupation_flex) * 50
    u_A -= job_penalty_A
    
    # Social alignment: If social_norm is low (people staying home), A is socially rewarded.
    social_reward_A = (1 - social_norm) * 20
    u_A += social_reward_A
    
    # Efficacy: Staying home is the ultimate precaution. High efficacy belief reinforces this choice's value.
    efficacy_boost_A = response_efficacy * 10
    u_A += efficacy_boost_A
    
    # Status Quo
    if current_action == "stay_home":
        u_A += 15
    elif current_action == "precautions":
        u_A += 5
    elif current_action == "normal":
        u_A -= 5


    # Utility for B: Go out, take precautions
    # Benefits: Moderate safety, maintains some social/economic activity.
    # Costs: Effort of precautions, partial risk.
    
    u_B = 0.0
    # Safety benefit: Less than A, but scaled by efficacy.
    # If efficacy is high, B is very safe. If low, B is not much safer than C.
    safety_gain_B = vuln_impact * trend_factor * (death_rate_per_capita + 0.001)**0.5 * 10 * (0.5 + 0.5 * response_efficacy)
    u_B += safety_gain_B
    
    # Job cost: Lower than A because you can still work mostly.
    # Assumes working while taking precautions is feasible for most, unless flex is extremely low? 
    # Actually, precautions allow going out. So job penalty is minimal compared to A.
    job_penalty_B = (1 - occupation_flex) * 5
    u_B -= job_penalty_B
    
    # Social alignment: Neutral to slightly positive if social_norm is mixed.
    # Often B is the "rational middle ground".
    social_reward_B = 10  # Baseline social acceptability
    u_B += social_reward_B
    
    # Efficacy: Directly boosts B since B is defined by precautions.
    efficacy_boost_B = response_efficacy * 40
    u_B += efficacy_boost_B
    
    # Status Quo
    if current_action == "precautions":
        u_B += 15
    elif current_action == "stay_home":
        u_B += 5
    elif current_action == "normal":
        u_B -= 5


    # Utility for C: Go out, carry on as normal
    # Benefits: Freedom, economic ease, social conformity (if others do it).
    # Costs: High risk, especially if vulnerable/threat is high.
    
    u_C = 0.0
    # Safety benefit: None (or negative due to risk).
    # Risk penalty: Proportional to vulnerability and threat.
    risk_penalty_C = vuln_impact * trend_factor * (death_rate_per_capita + 0.001)**0.5 * 10
    u_C -= risk_penalty_C
    
    # Job cost: Zero. Easy to carry on.
    job_penalty_C = 0
    u_C -= job_penalty_C
    
    # Social alignment: If social_norm is high (everyone is normal), C is strongly rewarded.
    social_reward_C = social_norm * 30
    u_C += social_reward_C
    
    # Efficacy: Low efficacy might lead to fatalism ("why bother?"), which could boost C relative to B/A if they feel useless.
    # However, typically high efficacy suppresses C.
    efficacy_suppression_C = response_efficacy * 20
    u_C -= efficacy_suppression_C
    
    # Status Quo
    if current_action == "normal":
        u_C += 15
    elif current_action == "precautions":
        u_C += 5
    elif current_action == "stay_home":
        u_C -= 5

    # 4. Convert Utilities to Probabilities using Softmax
    
    # Adjust temperature to control spread. 
    # Looking at examples:
    # Ex 1: Old, high vuln, normal action, moderate deaths -> C=58, B=28, A=14. 
    #       High C suggests status quo and social norm dominance despite risk? Or maybe risk isn't perceived high enough.
    # Ex 2: Young, low vuln, precautions action -> B=72. Strong status quo + efficacy.
    # Ex 3: Old, high vuln, normal action, no recent deaths -> C=77. Risk perception low due to 0 recent deaths?
    #       My formula uses cumulative deaths. If cum=40.6 but recent=0, trend_factor=0.8 (if prev was >0?) 
    #       In Ex 3: deaths_7day_mean=0, deaths_7day_mean_7d_ago=0. Trend neutral. 
    #       But deaths_cumulative=40.6. 
    #       Wait, if recent is 0, the "lately" part of the description says 0 deaths. 
    #       The prompt says "{deaths_recent} {deaths_earlier}". If both are 0, the user sees "0 deaths recently".
    #       This drastically lowers perceived immediate threat.
    
    # Let's refine the "Threat" calculation to weigh RECENT deaths more heavily than cumulative, 
    # as per the description structure highlighting recent stats first.
    
    # Recalculate threat based primarily on recent activity
    recent_threat_score = deaths_recent_total / max(1, recent_days_count) if recent_days_count > 0 else 0
    earlier_threat_score = deaths_earlier_total / max(1, earlier_days_count) if earlier_days_count > 0 else 0
    
    # Immediate danger signal
    if recent_days_count > 0:
        danger_signal = recent_threat_score
    else:
        danger_signal = 0
        
    # Trend adjustment
    if earlier_days_count > 0 and recent_days_count > 0:
        if recent_threat_score > earlier_threat_score:
            trend_mult = 1.3
        elif recent_threat_score < earlier_threat_score:
            trend_mult = 0.7
        else:
            trend_mult = 1.0
    else:
        trend_mult = 1.0
        
    effective_danger = danger_signal * trend_mult
    
    # Re-compute utilities with refined danger signal
    
    # Helper to calculate risk component
    def calc_risk_component():
        # Normalize danger. Town pop 15k. 1 death/day is small. 10 deaths/day is large.
        # Using log scale for saturation
        if effective_danger <= 0:
            return 0
        return math.log1p(effective_danger) * 10

    risk_factor = calc_risk_component()
    
    # Reset Utilities
    u_A = 0.0
    u_B = 0.0
    u_C = 0.0
    
    # 1. Risk/Vulnerability Impact
    # A avoids risk entirely. B mitigates risk based on efficacy. C accepts full risk.
    personal_risk_cost = vulnerability * 1000  # Scale vulnerability
    
    # Perceived Risk = Personal Risk Cost * Danger Signal
    perceived_risk = personal_risk_cost * (risk_factor / 10.0) # Normalize risk_factor roughly 0-10 range
    
    u_A += 0 # No risk cost
    u_B += -perceived_risk * (1 - response_efficacy) # Only suffer remaining risk
    u_C += -perceived_risk # Suffer all risk
    
    # 2. Occupational/Economic Impact
    # A: Hard if inflexible.
    u_A -= (1 - occupation_flex) * 40
    # B: Easy to work with precautions? Assume minor friction.
    u_B -= (1 - occupation_flex) * 5
    # C: No friction.
    u_C -= 0
    
    # 3. Social Norm Impact
    # Conforming to what others do.
    # If social_norm is high (people are normal), C gets bonus, A/B get penalty.
    # If social_norm is low, A/B get bonus.
    social_pressure = (social_norm - 0.5) * 40  # Range -20 to +20
    u_C += social_pressure
    u_A -= social_pressure * 0.5 # Partially penalized
    u_B -= social_pressure * 0.2 # Slightly penalized
    
    # 4. Efficacy Impact
    # High efficacy makes A and B look more attractive/rewarding.
    u_A += response_efficacy * 15
    u_B += response_efficacy * 25
    u_C -= response_efficacy * 10
    
    # 5. Status Quo Bias
    sq_bonus = 20
    if current_action == "stay_home":
        u_A += sq_bonus
        u_B += sq_bonus * 0.3
        u_C -= sq_bonus * 0.3
    elif current_action == "precautions":
        u_B += sq_bonus
        u_A += sq_bonus * 0.3
        u_C -= sq_bonus * 0.3
    elif current_action == "normal":
        u_C += sq_bonus
        u_A -= sq_bonus * 0.3
        u_B -= sq_bonus * 0.3
        
    # Add small baseline preferences to break ties and reflect general tendency towards caution vs freedom
    # In many simulations, 'Normal' has a slight baseline attraction due to comfort, 'Stay Home' repulsion.
    u_C += 5
    u_A -= 5
    u_B += 0
    
    # 6. Softmax
    # Temperature T controls sharpness. 
    # Examples show distinct choices (e.g., 85% one option). Need moderate temperature.
    T = 10.0 
    
    exp_u_A = math.exp(u_A / T)
    exp_u_B = math.exp(u_B / T)
    exp_u_C = math.exp(u_C / T)
    
    sum_exp = exp_u_A + exp_u_B + exp_u_C
    
    prob_A = exp_u_A / sum_exp
    prob_B = exp_u_B / sum_exp
    prob_C = exp_u_C / sum_exp
    
    # Return probabilities as floats between 0 and 1
    return {
        "stay_home": prob_A,
        "precautions": prob_B,
        "normal": prob_C
    }
