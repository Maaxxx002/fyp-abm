# Decision register — FYP CCDS26-0406

Running record from the start of the sourcing phase. Kept so the eventual progress report can be
assembled without reconstruction. **This is the register, not the report.**

Every entry is either **[Settled]**, **[Measured]** (an empirical result with the number),
or **[Open]**. Where a decision reversed an earlier one, both are shown.

Last updated: after the shape-metric investigation and the N decision.

---

## A. Settled decisions

| # | Decision | Basis |
|---|---|---|
| A1 | Disease model: Weitz model B (SEIR + H compartment) | Minimal variant producing plateau, shoulder and oscillation |
| A2 | Disease parameters: Weitz Table 1 (R₀=3, 2 d latent, 6 d infectious, f_D=0.01) | Weitz supplies the referent, so his parameterisation governs |
| A3 | Arm 1 rule: Gozzi's **CBF**, not EFB | Agent-native; best performer in Gozzi's evaluation; sources `r`; avoids circularity |
| A4 | Weitz's rule is **simulator validation, not an arm** | Prevents "arm 1 reproduces Weitz" being tautological |
| A5 | One location, well-mixed | Both source papers are single well-mixed populations |
| A6 | Three-level action: stay home / precautions / normal | Maps onto Weitz's continuous β reduction; sourced by CBF's `r` and PMT response cost |
| A7 | **N = 3,000** | Revised up from 1,000 — see D3. Reaffirmed after C13's small-N/small-count viability concern was resolved (not the operative mechanism) — see D13/C20. **Reaffirmed again (A30)** after N=1,000 failed the pre-set C26/C27 decision rule |
| A8 | Perception signal: **28-day rolling mean** of reported deaths | C7 — a 7-day window leaves the response ungraded at N ≤ 3,000. Smoothing itself is sourced to Weitz Methods; the 28-day length is a stated finite-population correction, not a behavioural claim. *Correction 13 Dec 2026 (the text before it is unchanged):* the smoothing is **not** sourced to Weitz Methods. Weitz Methods does not source the smoothing: Weitz's agents react to the current death rate, δ(t) = γ_H·H(t) (D10), and the paper's 7-day average is applied to mobility data. That reading of the paper is still to be checked against the PDF. Gozzi's `D_rep` is yesterday's deaths, not a mean (A24); the Sourcing Pack prints `D_rep(t−1)` (line 107). The smoothing is a modelling choice made on measured grounds (C2, C7), not a sourced one. The same holds for the 7-day window of A71. [Max, 13 Dec 2026] |
| A9 | Deaths, not cases, as the awareness driver | Urmi et al. lag-0 correlation; Weitz mechanism is fatality-driven *Note 16 Dec 2026 (Max; the text before it is unchanged):* on 16 Dec 2026 the planning chat checked the published main texts of Weitz et al. 2020 (PMC7768772) and Gozzi et al. 2025 (doi 10.1073/pnas.2421993122). Both tie behaviour to deaths only (Weitz: death rate, cumulative deaths and fatigue; Gozzi: CBF and EFB use reported deaths, DDB uses mobility). Neither gives a reason for deaths over cases. Weitz notes that alternatives linked to cases, hospitalisations, deaths or a combination could be explored, and that the severity-behaviour link depends on how outcomes are reported. The supplements were not checked. |
| A10 | Population: New York age structure, quota-drawn, frozen | Mean IFR 0.9718% vs Weitz's 1.000%; see B2 |
| A11 | Vulnerability derived from age via `IFR_10age` | Zero free parameters |
| A12 | `days_since_last_outing` **deleted** | No source; replaced by CBF's relaxation mechanism |
| A13 | `response_efficacy` **added** — **implemented**, wired into CBF's `r` (`r_i = 1 - response_efficacy_i`). **The wiring into `r` is superseded by A29**; the field itself is retained | PMT β=+0.251, second-strongest determinant; wiring and its unsourced-mapping caveat recorded in C21 |
| A14 | `self_efficacy` deliberately excluded | Strongest determinant (β=+0.270) but no meaningful barrier in a single-venue three-level act |
| A15 | Disease is **not named** in the arm-2 prompt | Arm 1 has no disease identity; naming it creates an input asymmetry, not a function difference |
| A16 | Scenarios vary only R₀ and T_H | δ_c, k, r, β_B live inside arm 1's rule; varying them varies the object under test |
| A17 | S1 baseline (R₀=3, T_H=14); S2 milder (R₀=2); S3 delayed (T_H=28) | S2 stresses signal magnitude, S3 stresses timing |
| A18 | Arm 4 distils on **S1 only**, evaluated on S2/S3 held out | Turns arm 4 from a fit check into a generalisation test |
| A19 | **[SUPERSEDED by A33]** Shape metric: **Weitz symmetry coefficient computed on incidence** | See D2. Failed C29's known-case validation (P2) in both implementations |
| A20 | Integration: **48 sub-steps per day** (revised from 12 — see C9) | Gozzi's own default (`daily_steps=12` — verified in their source: `compartment_model_age_deaths.py`, `function_model_age_deaths.py`, `mobility_model_age.py`, all `dt=1/12`) is insufficient for this model's precision; see C9 |
| A21 | Initial infected: **10 agents** (0.33% at N=3,000) | D8 — a 1% seed removes the exponential growth phase entirely |
| A22 | Repo `fyp-abm` is the build artefact; `docs/` holds the four specs and is authoritative | Claude Code sessions read `CLAUDE.md` + `docs/` |
| A23 | "Stay home" is **two-sided**: an agent who stays home neither catches nor spreads that day, so the population multiplier is (1−q)² | Formalises the assumption already baked into `q = 1 − (1+(δ/δ_c)^k)^(−1/2)` (CLAUDE.md Test 2 / Sourcing_Pack_v3.md's "Test 3" open point) — recorded as decided, not just assumed. **Scope note (A39):** in the shared world (A37) its "does not spread" half never acts, because ill agents do not decide (A38); A23 still governs Weitz-rule validation (Test 2) |
| A24 | Awareness signal **stays the 28-day rolling mean** (A8 reaffirmed). Gozzi's literal one-day (yesterday's deaths) signal is **rejected** | [Decision, planning chat (Max), C23] With the real CBF mechanism at N=3,000 the one-day signal fails mean-field agreement: 17.07% relative error, −9.13 SEM (90 seeds). Supersedes C16's `direct-g`-based evidence for the same question |
| A25 | Death reporting: **detection_rate = 0.7 applied as a plain multiplier on realised deaths, NO integer truncation** | [Decision, planning chat (Max), C23] Deliberate deviation from Gozzi's code (`compartment_model_age_deaths.py:152`, `.astype(int)` per age group per day). At N=3,000 the truncation leaves agents seeing 6.7% of realised deaths instead of 70%, peak S^B falls from ~567 to 89, and behaviour fails pass mark (a). Treated as a city-scale bookkeeping artefact, not mechanism. Sourcing Pack v3 (observation-model section) records the formula as detection_rate x Binomial(...) without truncation; this has not been checked against the paper's text. Detection affects only what agents perceive, never recorded deaths. No Δ delay added (H/T_H already supplies it) |
| A26 | Mortality: **per-agent f_D = IFR_10age[age_band]** (population mean 0.009718), replacing A2's flat 0.01 for the model runs | [Decision, planning chat (Max), C23] Gozzi's age-based IFR adopted; the DDE reference uses the population-weighted mean, exact in expectation while r is shared (C23) |
| A27 | **[SUPERSEDED by A31]** **Pass mark (b) rule, fixed for all future steps:** FAIL only if relative error > 6% AND gap > 2 SEM. Relative error > 6% with gap ≤ 2 SEM is **INCONCLUSIVE** → re-run that config at 90 seeds and apply the same rule. Applies identically to every config | [Decision, planning chat (Max), C23] At N=3,000 / 30 seeds, 1 SEM of final S is ~6.8% of the reference, wider than the 6% band itself (C23: config 2 read 13.12% / +1.93 SEM at 30 seeds, 1.52% / +0.47 SEM at 90) |
| A28 | **Pass mark (a), unchanged:** lower peak I and higher final S than the config's own no-behaviour control, each by > 2 SEM of the paired (same-seed) difference | [Decision, planning chat (Max), C23] |
| A29 | **Arm-level physics uses flat r = 0.5 for all agents** (Gozzi). `response_efficacy` is **retained as a Perception field** available to all arms as a decision input; arm 1 (CBF) ignores it, as Gozzi's original does. Applies to arms 2–4 too: Act must be identical across arms | [Decision, planning chat (Max), C24] The PMT construct is sourced as a determinant of protective-behaviour ADOPTION (Think), not of protective EFFECTIVENESS (Act); the C21 mapping `r_i = 1 − response_efficacy_i` is unsourced and conflated the two. C24 measured that mapping's effect as +0.0101 final S (+9.47 SEM, n=90) at N=3,000 — recorded as the measured cost of the removed modification. Supersedes A13's wiring and C21's mapping |
| A30 | **N stays 3,000** (A7 reaffirmed); N=1,000 rejected | [Decision, planning chat (Max), C26/C27] N=1,000 fails the pre-set C26/C27 decision rule on pass mark (a): at γ_beh=0.5 and in S3 the peak-I reduction is not detectable at 30 seeds (−1.92 and −1.75 SEM). Detecting the effect at N=1,000 would need ~3× the seeds, which removes the arm-2 cost saving (N=1,000 × 90 seeds ≈ N=3,000 × 30 seeds in agent-days). This also closes the gap that N was originally chosen under the old 7-day window (C5/C7/D3): it is now re-checked with the real CBF mechanism and the 28-day window. Limitation: the 7-day window itself was not re-tested under CBF (section F) |
| A31 | **Pass mark (b) rule, REVISED (supersedes A27):** the 30-seed run is a SCREEN only. A config at ≤ 6% relative error at 30 seeds PASSES. Any config > 6% at 30 seeds (whether A27 would have called it FAIL or INCONCLUSIVE) is re-run at 90 seeds, and the 90-seed result is the verdict: FAIL if relative error > 6% AND gap > 2 SEM at 90 seeds, otherwise PASS | [Decision, planning chat (Max), C26/C27] **This rule was revised AFTER observing the pattern below, not fixed in advance.** Under A27 both C26/C27 FAILs were borderline (~2.1 SEM) and vanished at 90 seeds. All five N=3,000 points re-run at 90 seeds moved toward the DDE: seeds 0–29 run high, and the configs share seeds, so their 30-seed errors are correlated, not independent. With 20+ configs per step, false FAILs at a 2-SEM line are expected. Re-scored in C28 |
| A32 | **Run length stays 600 days for production** runs, pending C28's day-600 check. **900 days remains the convention for mean-field (DDE) reference comparisons** | [Decision, planning chat (Max)] C23–C27 ran at 900 days for comparability with C18 |
| A33 | **Frozen shape-metric list**, fixed from C29's known-case validation BEFORE any arm was scored. **PRIMARY:** M3, duration T10–90 (per-run, and on the aligned averaged curve with bootstrap CI). **SECONDARY:** M1, EpidemicKabu wave count (kernel 18); it over-counts on long, low curves (8.6 vs 4 waves, K2 vs K1). **SAFETY NET:** peak-I reduction and final-S increase vs own control | [Decision, planning chat (Max), C29] M3 and M1 are the only candidates that passed P1–P4 on the known cases; M2, M4 and both symmetry versions failed |
| A34 | **Reporting scale: STRETCH FACTOR** = arm duration ÷ own-control duration (same scenario, same seeds). ×1 = no flattening. Weitz's plateau (K1/K2) is a reference marker of **≥ ×20** (a lower bound, truncated at 600 days), NOT the top of the scale. Always reported alongside peak reduction: longer + lower = flattening; longer + same peak = likely separate waves. **No pass/fail threshold** | [Decision, planning chat (Max), C29] K1 ODE T10–90 23 → 461 d; K2 averaged 23 → 477 d, both truncated at day 600 |
| A35 | **Truncation rule:** M3 is valid for a config only if every run has E+I = 0 by day 600. Otherwise the config is flagged **TRUNCATED** and its M3 is not reported as a duration | [Decision, planning chat (Max), C29] C29's behaviour cases were all still active at day 600, so M3 there partly measures the window |
| A36 | **Stretch-factor reporting rule:** the stretch factor (A34) is always reported with its **median per-seed ratio** and the **share of runs with stretch > ×1.5**, alongside the mean | [Decision, planning chat (Max), C30] C30's S2 mean (×1.24) was driven by 4/30 runs (one at 311 d vs a control maximum of 52 d); its median per-seed ratio was ×0.964 |
| A37 | **One shared world for all arms (B1, option 2).** Three actions — stay home / precautions / normal — with the same physics for every arm. Arm 1 = CBF unchanged: S^B = "precautions", S = "normal"; arm 1 never chooses "stay home" | [Decision, planning chat (Max), 7 Oct 2026] In CBF's own two-state world the lowest transmission multiplier is r = 0.5, so at R₀ = 3 no decision rule can hold effective R near 1 while most people are susceptible (3 × 0.5 = 1.5): the Weitz signature would be unreachable in S1/S3 for every arm. Implemented as `src/shared_world.py` `run_shared_world` (C31) |
| A38 | **Who decides (variant "B"):** agents with own_health = `currently_ill` do NOT decide in ANY arm; they act "normal", as in Gozzi (infected agents have no behavioural state). H and D agents do not decide (Design_Spec §2a, unchanged). The only remaining difference between arm 1 and arms 2–4 in what is available: stay home exists and arm 1 never uses it. **Planned measured extension (not now):** arm 3 run with and without ill agents deciding | [Decision, planning chat (Max), 7 Oct 2026] Whether **recovered** agents decide is NOT decided here (reported, E20) |
| A39 | **Action physics (B2).** "Precautions" = CBF's S^B effect: one-sided (reduces the agent's own infection risk only), flat r = 0.5, consistent with A29. "Stay home" = the agent cannot be infected while staying home. Susceptible hazard per sub-step = β·(I/N)·m, m = 1 / 0.5 / 0 for normal / precautions / stay home. **Relationship to A23 (not overwritten):** A23 defines stay home as two-sided (neither catches nor spreads). Because ill agents do not decide (A38), no infectious agent ever stays home in the shared world, so A23's "does not spread" half never acts there; in practice stay home is one-sided for every agent who can choose it. A23 continues to govern Weitz-rule simulator validation (`run_weitz_behaviour`, Test 2), where every agent draws stay-home. If the A38 extension lets ill agents decide, whether their stay-home blocks transmission (A23) must be decided then | [Decision, planning chat (Max), 7 Oct 2026] r = 0.5: Gozzi demo value (C13), flat per A29 |
| A40 | **New Perception field `current_action`** (the agent's current action: stay_home / precautions / normal), offered to all arms. Arm 1 ignores it (CBF keeps its S/S^B state internally) | [Decision, planning chat (Max), 7 Oct 2026] Without it a re-asked LLM has no memory of its current choice. Added to `src/perception.py` (shape only; no renderer yet) |
| A41 | **Re-decision cadence (B3): p = 0.3/day kept PROVISIONALLY for arms 2–4, still UNSOURCED** (Sourcing_Pack_v3 Part 4 lists it as unsourced). Arm 1 keeps CBF's continuous per-sub-step rates. The cadence sweep (E2) will use **arm 3** once built, not a stand-in rule | [Decision, planning chat (Max), 7 Oct 2026] Stand-in rules misled this project three times (δ(t) definition, CBF lag, direct-g vs real S/S^B; CLAUDE.md) |
| A42 | **Recovered agents do not decide; they act "normal"** (E20 resolved, option (i)). Together with A38, only agents whose own_health is `never_ill` (true S or E) ever decide | [Decision, planning chat (Max), 10 Oct 2026] Matches CBF, whose relaxation term μ_B·(S+R)/N counts R as normal. A recovered agent's action has no physical effect (immune, not infectious) and would cost arm-2 calls |
| A43 | **`own_health` is dropped from the main-design Perception vector, but kept in the code.** Consequence of A38 + A42: every deciding agent is `never_ill`, so the field is constant and carries no information. Kept: the observation model (`shared_world.own_health_of`, used by the world for eligibility) and the `OwnHealth` type in `src/perception.py`, because the field is needed again if ill agents are later allowed to decide (E21). The main-design vector now has 12 fields: 10 decision fields (own_health out, current_action in) + population, day. What this changes in docs/ is listed in C31's report; the specs are NOT yet edited | [Decision, planning chat (Max), 10 Oct 2026] Ablation = removing a field from the dataclass (CLAUDE.md constraint 3), so the field is removed from the dataclass rather than hidden from one arm |
| A44 | **`social_norm` = CBF's exact relaxation term (S_normal + R) / N.** Denominator N (the dead stay in it); susceptibles acting normal count; staying home does NOT count as normal; recovered count as normal. Arm 1's relaxation rate is μ_B × this same quantity, so arm 1's one social input and the field arms 2–4 see are identical. Implemented in `run_shared_world` (start-of-day value, `social_norm` series) | [Decision, planning chat (Max), 10 Oct 2026] **Flagged, not resolved:** (1) the value is a share of people NOT taking precautions, the opposite of the current wording "fraction taking precautions" (Design_Spec §2, Sourcing_Pack 3e, the §4 sketch "About 34% of people are currently taking precautions"); (2) 1 − value is not "the share taking precautions" either: it also contains E, I, H, D and stay-home agents; (3) it leaves out E and I agents, who mostly act normal (I always, A38), so "X% are going about normally" undercounts by E+I_normal, largest near the peak; (4) it depends on the S/E split, a latent-compartment quantity no real person could observe (allowed by P4's wording, since CBF publishes it, but in tension with the spirit of constraint 5); (5) an accurate one-line LLM wording does not exist yet — the renderer must choose one deliberately (E6) |
| A45 | **A38 stays the MAIN design** (ill agents do not decide in any arm). **Considered and NOT adopted:** a fixed ill-isolation rule as part of the WORLD (identical in all arms and in the control). Reason: no sourced isolation probability was found; it would change the no-behaviour baseline; and it departs from Gozzi, whose behaviour applies to healthy agents only. The variant where ill agents may decide is a planned measured extension (E21); the limitation is recorded in section F | [Decision, planning discussion (Max), 10 Oct 2026] |
| A46 | **`local_deaths_7d` dropped from the Perception vector.** The model is well-mixed (A5): agents have no contacts, so "deaths among this agent's contacts" has no meaning. **Cost recorded:** this removes the free global-vs-local A/B inside arm 1 (Design_Spec §3; Gozzi's CBF has both mechanisms) | [Decision, planning chat (Max), Oct 2026] C15 had already omitted it for the same reason |
| A47 | **E13 resolved: `deaths_prev_period` is replaced by `deaths_28day_mean_7d_ago`** — the same 28-day mean of reported deaths as it stood 7 days earlier. Purpose: show the LLM the direction of change with low noise and a one-week lag. **The 7-day horizon is UNSOURCED**; motivation: S1's T10–90 is about 23 days (C30: control 23.10 d), so a 28-day lag (reaching back 56 days) is too blunt. **No normal-times death-rate baseline is added** | [Decision, planning chat (Max), Oct 2026] |
| A48 | **E22 resolved: `social_norm` keeps CBF's exact value (A44).** LLM-facing wording: **"About X% of people in your town are going about their lives normally."** **Recorded limitation:** this undercounts — agents who are infected (E, I) and act normally are excluded from CBF's term (S_normal + R)/N, and so are hospitalised and dead agents, who remain in the denominator | [Decision, planning chat (Max), Oct 2026] Option (1) of E22 |
| A49 | **Arm 3 input:** arm 3 gets the SAME description as arm 2 — the arm-2 prompt template with a placeholder for each Perception field — plus an instruction to write a Python function. No simulation data or results are shown. The disease is not named (A15). Deaths are given as counts | [Decision, planning chat (Max), Oct 2026] Keeps "arms differ only in the decision function": arm 3 sees what arm 2 sees, as a template rather than filled in |
| A50 | **Arm 3 uses the same LLM model as arm 2.** The model is not chosen yet | [Decision, planning chat (Max), Oct 2026] |
| A51 | **Arm 3 = K = 5 independently generated rules, all five together.** Report the mean and spread over the five. No rule is selected or discarded on simulation results. A rule is regenerated only if it fails a mechanical check (A53), and every regeneration is logged | [Decision, planning chat (Max), Oct 2026] K = 5 is a design choice, not sourced |
| A52 | **Each arm-3 rule returns probabilities for the three actions;** the simulator draws the action from the decision random stream (`run_shared_world`'s separate stream, seeded (seed, 1)) | [Decision, planning chat (Max), Oct 2026] |
| A53 | **Mechanical checks before an arm-3 rule is used:** (1) runs without error; (2) returns valid probabilities (non-negative, summing to 1) on a grid of extreme and typical inputs; (3) reads only Perception fields — no imports beyond `math`, no I/O, no internal randomness; (4) deterministic for a given input | [Decision, planning chat (Max), Oct 2026] |
| A54 | **Freeze each arm-3 rule before any simulation run:** code, exact prompt, model name and version, date. A rule is never edited afterwards | [Decision, planning chat (Max), Oct 2026] |
| A55 | **E19 adopted: arm 2 stops LLM calls once E + I = 0** for the rest of the run (no further infection is possible, so later decisions cannot change any outcome) | [Decision, planning chat (Max), Oct 2026] Call counts with and without it: C32 |
| A56 | **Arm 2 also returns probabilities** for A/B/C (stay home / precautions / normal); the simulator samples the action from the decision random stream, as for arm 3 (A52). Template answer format: three whole-number percentages, "A=<n>, B=<n>, C=<n>" | [Decision, planning chat (Max), Oct 2026] Makes arms 2 and 3 the same kind of policy |
| A57 | **The prompt does not state action effects** (×0.5, ×0). Actions are described in everyday words only | [Decision, planning chat (Max), Oct 2026] CBF's adoption rate does not depend on r, so arm 1's choice does not use the effect size either; `response_efficacy` stays a belief, not a stated fact |
| A58 | **Early-day rendering:** before day 28 the recent-deaths sentence says "since the outbreak began" instead of "in the past four weeks" (the 28-day mean covers only the days so far, A8/C17); `deaths_28day_mean_7d_ago` = 0 before day 7 | [Decision, planning chat (Max), Oct 2026] |
| A59 | **Deaths are rendered as whole-number 4-week TOTALS, not per-day averages:** "In the past four weeks, {n} people in your town died of it. In the four weeks up to a week ago, {m} died." n = window length × `deaths_28day_mean`, m = window length × `deaths_28day_mean_7d_ago`; cumulative deaths are rounded to a whole number. **Rounding (recorded):** reported deaths are 0.7 × realised (A25), so all three totals are generally fractional; each is rounded half-up to a whole number (floor(x + 0.5)) at render time only. The Perception values themselves are not rounded | [Decision, planning chat (Max), Oct 2026] Window length = min(28, day) for n and min(28, day − 7) for m, matching the world's shrinking window exactly |
| A60 | **The day line is kept** ("…has been spreading in your town for {day} days") | [Decision, planning chat (Max), Oct 2026] `day` is in the vector, so totality requires it |
| A61 | **Invalid arm-2 reply:** retry up to 2 times; if still invalid, the agent keeps its `current_action`. Every invalid reply and every fallback is logged, and the invalid-reply rate is reported | [Decision, planning chat (Max), Oct 2026] |
| A62 | **Pilot criteria (i)–(iv) in E6 APPROVED** | [Decision, planning chat (Max), Oct 2026] |
| A63 | **LLM for arms 2 and 3 (A50): Claude Haiku 5.5, API model string `claude-haiku-5-5`.** Verified 10 Oct 2026 in Anthropic's official docs (platform.claude.com, "Models overview": Claude API ID and alias both `claude-haiku-5-5`, a pinned snapshot; retirement not sooner than 7 Oct 2027). **Price, standard API, 10 Oct 2026: $0.10 / M input tokens, $0.50 / M output tokens** (official "Pricing" page; this tier applies to prompts up to 100,000 tokens — over 100,000 it is $0.50 / $2.50; Batch API is 50% off). Not called yet | [Decision, planning chat (Max), 10 Oct 2026] **Flagged, not decided:** Haiku 5.5 runs adaptive thinking by default (default effort `medium`), and thinking tokens are billed as output, so the effort / thinking setting must be fixed before the pilot and frozen with the prompt (A54) |
| A64 | **Reply parsing (amends A56/A61):** a reply "A=a, B=b, C=c" with whole numbers ≥ 0 is valid if 98 ≤ a + b + c ≤ 102; it is then rescaled to sum to 100 (probabilities a/(a+b+c), b/(a+b+c), c/(a+b+c)). Outside 98–102 it is invalid and handled by A61 (retry up to 2 times, then keep `current_action`) | [Decision, planning chat (Max), 10 Oct 2026] Replaces the draft's "must sum to exactly 100" |
| A65 | **LLM request settings for arms 2 and 3 (identical in both):** model `claude-haiku-5-5` (A63); **thinking OFF via the Messages API parameter `thinking: {"type": "disabled"}`** (docs: accepted on Claude Haiku 5.5 at effort `low`, `medium`, `high`; returns 400 at `xhigh`/`max`); `output_config.effort` NOT sent, so the API default applies (`medium` on Claude Haiku 5.5, docs); **`temperature`, `top_p`, `top_k` NOT sent, so the API default applies: temperature = 1** (docs: on Claude Haiku 5.5 any non-default sampling value returns 400 — temperature must be 1, top_p 0.99). No system prompt; the rendered prompt is the single user message. Arm-2 calls use `max_tokens` = 1024 (implementation cap so a reply cannot be cut off; arm 3's cap is set when arm 3 is built, since it returns code). **Pilot comparison only (not a production setting):** thinking ON = `thinking: {"type": "adaptive"}`, effort default, `max_tokens` 16000 | [Decision, planning chat (Max), 10 Oct 2026] Reasoning tokens are billed as output and could multiply arm 2's cost; the same setting must apply to arms 2 and 3. Noted from the docs, not acted on: the migration guide recommends lowering effort rather than disabling thinking on Claude Haiku 5.5 |
| A66 | **Prompt pilot CLOSED (E6); prompt template FROZEN as v1. Prompt rounds are closed.** **Pilot conclusion:** under Claude Haiku 5.5 the arm-2 prompt is age-sensitive and only weakly death-sensitive; the criterion (i) pass in C37 is fragile (margins within repeat noise). The wording W1 (the draft template, unchanged) is selected by the pre-registered rule (C37). **Frozen texts** (`prompts/frozen_v1/`, UTF-8, LF line endings, no trailing newline; written by `experiments/step5_freeze_prompts.py` from `prompts/DRAFT_arm2_arm3.md`, which it asserts equal to the renderer's TEMPLATE; `.gitattributes` marks the folder `-text` so the bytes never change): **arm-2 template `arm2_template_v1.txt`, 997 characters, SHA-256 `fc75ff228eec760454b2a63f98a09a7be756791a50d6b54395f5029152533259`**; **arm-3 instruction `arm3_instruction_v1.txt` (draft section 2 with the template inserted verbatim at its slot, A49), 3,286 characters, SHA-256 `fb28ae6f11f7468a25269c4d789995fb1d5ca5a6242723ec9cc843e7ebfb058f`**. Rendering rules and reply handling as in the draft (A56–A61, A64); request settings A65 | [Decision, planning chat (Max), 10 Oct 2026] Evidence C34–C37 |
| A67 | **API budget: about $100 in total** for all LLM use (arms 2 and 3, pilots included). **Provisional — to be re-confirmed with the supervisor.** Consequence recorded in C44: arm 2 as currently designed (N = 3,000, 30 runs × 3 scenarios, p = 0.3, A55 stop; $153–$198, C34) already exceeds it | [Supervisor meeting, 16 Oct 2026] |
| A68 | **Ill agents do not decide; no extension.** A38 stays the only design; the planned variant-A extension (E21) is not built. C41 T2 ("variant A-physical", arm 3 only) remains a measured side result and is not extended to arm 2 or to an LLM-judgement version | [Supervisor meeting, 16 Oct 2026] Closes E21 |
| A69 | **`social_norm` stays CBF's exact term** (A44/A48 reaffirmed). The alternative definition (agents acting normal / agents in S, E, I or R not staying home) is kept only as the existing C40 sensitivity result | [Supervisor meeting, 16 Oct 2026] |
| A70 | **Tuning model parameters is approved if N = 30,000 is too costly.** Which parameters, and to what values, is NOT decided here. Recorded tension, not resolved: Scenario_Spec §1 lists IFR/age structure as a frozen property of the population and lets scenarios vary only R₀ and T_H; any tuned value must apply identically to every arm and control (the arms still differ only in the decision function) | [Supervisor meeting, 16 Oct 2026] First measured use: C45 (test case only, not an arm) |
| A71 | **N = 15,000 with a 7-day death signal adopted for all further work, reverting A24.** The awareness signal is the world's 7-day rolling mean of reported deaths (days strictly before today; the days so far if fewer than 7; reported = 0.7 × realised, A25). For further work this also replaces the 28-day signal of A8 and N = 3,000 of A7/A30 (D17). Results measured under the earlier settings stand as measured | [Decision, Max, 26 Nov 2026] Evidence C51, C52, C54. Closes E25 (with N = 15,000, not 30,000). Consequence: the frozen v1 prompt shows 4-week totals of the 28-day mean, so arm 2 needs a re-frozen prompt (A74) |
| A72 | **LLM for arms 2 and 3 (A50): `qwen3.8-flash`, thinking OFF (`enable_thinking: false`; OpenAI-compatible SDK `extra_body={"enable_thinking": False}`), via the lab's Qwen account.** Supersedes A63 (Claude Haiku 5.5) and A65's model and thinking settings | [Decision, supervisor, Meeting 5, 2 Nov 2026] The key's owner confirmed by email that automated script use is allowed (Max, Nov 2026). Pay-as-you-go price and token counts: C57. **Flagged (Claude Code, 26 Nov 2026), not resolved:** the key is a Token Plan key (its base-URL host is `token-plan.ap-southeast-1.maas.aliyuncs.com`). Alibaba's Token Plan pages, read 26 Nov 2026, say: "For interactive use only within compatible AI coding and agent tools. Not permitted for automated scripts or application backends." (Token Plan Team Edition overview); "It must not be used for automation scripts, custom application backends, or any non-interactive batch call scenarios." (Token Plan Personal Edition); "Using the API key for production automated services, batch scripts, or scheduled background tasks is not allowed." (Token Plan FAQ); "Violations may result in subscription suspension or API Key revocation."; Team-Edition keys "are restricted to the assigned seat holder and must not be shared". Token Plan bills Credits, not dollars, and publishes no Credit rate for qwen3.8-flash. See C58 |
| A73 | **No hard API budget cap** (supersedes A67's provisional "about $100"). Arm 2 runs scenario by scenario, with a usage check after each scenario | [Decision, supervisor, Meeting 5, 2 Nov 2026] |
| A74 | **Prompt v2 = option A.** Template text identical to v1 (A66). Only the two death sentences change, to one-week totals from the world's 7-day window (A71); Perception fields `deaths_7day_mean` and `deaths_7day_mean_7d_ago` replace `deaths_28day_mean` and `deaths_28day_mean_7d_ago`. {deaths_recent}: n = half_up(min(7, day) × deaths_7day_mean); day ≥ 7 "In the past week, {n} people in your town died of it."; day < 7 "Since the outbreak began, {n} people in your town have died of it.". {deaths_earlier}: deaths_7day_mean_7d_ago = 0 before day 7; m = half_up(min(7, day − 7) × deaths_7day_mean_7d_ago); day ≥ 14 "In the week before that, {m} died."; 7 ≤ day < 14 "Between the start of the outbreak and a week ago, {m} died."; day < 7 "A week ago, {m} people had died of it.". Arm-3 instruction v2 = v1 except the two attribute lines (now the 7-day fields, shown as the average × min(7, day) and × min(7, day − 7), rounded). **The reason for re-freezing is the 7-day signal change, not any result.** Held as a DRAFT in `prompts/v2/` until the pilot checks pass; v1 is untouched | [Decision, Max, 26 Nov 2026] Built and checked in C58 |
| A75 | **Meeting 5 analyses requested:** (1) a repeat pilot, which decides whether identical prompts may be reused (C53's exact-reuse question); (2) sensitivity: one-input-at-a-time situations, and real situations taken from S1/S2/S3; (3) a model comparison; all compared with arms 1 and 3. Designs not decided here | [Decision, supervisor, Meeting 5, 2 Nov 2026] |
| A76 | **Key owner's permission for a pilot (email, 27 Nov 2026; substance only).** The lab's Token Plan key may be used for a small pilot — as small as possible while still running the simulation end to end. Afterwards report the Credits used and the time taken. The owner's main concern is whether a full scenario can finish in a reasonable time; the owner will top up Credits if needed. **The permission covers the pilot only;** full-scenario runs need the owner's OK after seeing the pilot's numbers | [Email from the key's owner to Max, 27 Nov 2026, as reported by Max] |
| A77 | **The pilot uses the lab's Token Plan key**, on the owner's green light (A76). On A72's flag (Alibaba's published Token Plan terms forbid automated scripts and batch calls): the key owner told Max on 27 Nov 2026 that he had previously checked this use with Alibaba's team. **Recorded as reported by the owner;** E27 = get that confirmation on file. Does not block the pilot | [Decision, Max, 27 Nov 2026] |
| A78 | **Reuse rule** (replaces the earlier, unregistered wobble/ICC idea; to be reported to the supervisor). Arm 2 may give every agent with a word-for-word identical prompt the same Qwen answer if the extra day-to-day wobble this adds to the town's daily stay-home share is smaller than the wobble the run already has from agents drawing their own actions (A56). Computed offline. **Per prompt:** μ = mean stay-home probability A (0–1, after A64 rescaling) over its repeat-pilot repeats; σ² = variance over the repeats (ddof 1); b = μ(1 − μ). **k agents sharing one prompt on one day:** with one call each, their stay-home count has variance k·b; with m answers per prompt and each agent given one at random, k·b + (k² − k)·σ²/m; the second term is the extra wobble. **Per phase f:** R_f(m) = mean_σ²_f · (Σk² − Σk) / (m · mean_b_f · Σk), where mean_σ²_f and mean_b_f are means over the phase's 4 repeat-pilot situations and the sums run over every (day, distinct prompt) in phase f of the reference runs. **Reference runs (group sizes only):** C53's stub dry runs, S1, N = 15,000, seeds 0–9, both stubs, grouped per A80. **Phases,** on a run's daily prevalence (maximum P_max on day t_max): early = before prevalence first reaches 10% of P_max; rising = from then to t_max − 4; peak = t_max − 3 to t_max + 3; falling = t_max + 4 to the last day with prevalence ≥ 10% of P_max; late = later days with E + I > 0. **PASS for m:** R_f(m) < 1 in all five phases under both stubs (a phase with mean_σ²_f = 0 passes). Use m = 1 if it passes; else m = 3 if it passes; else A81. **Reported as findings, not pass/fail:** the same R for the cautious share A + B; per-situation SDs (median, max); ICC(1,1) (one-way random effects, single measure; Koo & Li 2016) with 95% CI, for A and for A + B; a bootstrap 95% interval for each R_f. **Before use,** the calculator is tested on synthetic inputs with known answers: σ = 0 gives 0; all k = 1 gives 0; one hand-computed case; m = 3 gives one third of m = 1 | [Decision, Max, 27 Nov 2026] |
| A79 | **Sampling settings:** every arm-2 and arm-3 request sends temperature 0.7, top_p 0.8, top_k 20 and presence_penalty 1.5 (Alibaba's documented non-thinking defaults, C58 Part B) together with enable_thinking false. top_k is sent as Alibaba's Chat Completions reference says the OpenAI-compatible endpoint accepts it: "This parameter is not an OpenAI standard parameter. When calling through the Python SDK, put it in the extra_body object." … "The configuration method is: extra_body={"top_k":xxx}." (https://www.alibabacloud.com/help/en/model-studio/qwen-api-via-openai-chat-completions, `top_k` entry, last updated 24 Nov 2026, read 27 Nov 2026). Hence `extra_body={"enable_thinking": False, "top_k": 20}`; temperature, top_p and presence_penalty are top-level SDK arguments. **Amends C58 Part B ("sampling not sent") before any call; C58 Part C's predictions stand** | [Decision, Max, 27 Nov 2026] Noted from the same page, not acted on: the temperature and top_p entries say "We recommend setting only one of them"; the 0.7 temperature line names "Qwen3.8 (non-thinking mode)", not qwen3.8-flash, and the top_k default line is "All other models: 20." |
| A80 | **Reuse scope:** stored answers are keyed by (scenario, N, seed, SHA-256 of the exact prompt, answer index); runs never share answers. Since the day is in every prompt (C53), reuse happens only among agents asked on the same day of the same run. Call estimates therefore use C53 column (b): S1, N = 15,000, 10 runs = 1,514,381–2,679,531 calls with one answer per prompt (column (c), 1.32M–2.38M, assumed sharing between runs) | [Decision, Max, 27 Nov 2026] Numbers checked against `results/step7/step11_counts.json`: (b) 1,514,381 (10/60/30) and 2,679,531 (40/50/10); (c) 1,321,724 and 2,375,170 |
| A81 | **If m = 3 fails A78:** use the smallest m that passes, with min(m, k) calls for a prompt shared by k agents (never more calls than agents). Report Σ min(m, k) over C53's runs for m = 1, m = 3 and the chosen m | [Decision, Max, 27 Nov 2026] |
| A82 | **Arm-2 reuse stays at m = 3 everywhere.** The variant with m = 3 for stay-home groups only and m = 1 for all others (C66 Part C: ×1.088 / ×1.442 of one answer per prompt) is **not adopted** | [Decision, Max, 1 Dec 2026] A78/A81 decided m = 3 on the repeat pilot (C62); C64 and C66 Part C were information only |
| A83 | **Arm 4 is dropped from the report.** The project compares arms 1–3 against the referent. The arm-4 stretch goal (a model distilled from arm 2's logs) is not built. **Supersedes A18.** Where the register or a spec says "four arms" or "arms 2–4", read arms 1–3 and arms 2–3 | [Decision, Max, 2 Dec 2026] Recorded 13 Dec 2026 |
| A84 | **E24 and E26 are reported under both the 28-day and the 7-day death signal, side by side, with neither as the main one.** The report says that the 28-day version was defined first (E24 as implemented in C39; E26, C46/C50), when agents read a 28-day signal (A8), and that the 7-day version matches what agents read now (A71). Where a verdict or grade differs between the two (C87: rule 1's E26 in S3; 10 of the 30 E24 grades; the sign of arm 2 − rule 3 in S2), the difference is reported as a finding about the measure itself | [Decision, Max, 13 Dec 2026] Evidence C87. Recorded 13 Dec 2026 |
| A85 | **Arm 2 runs in S3, seeds 0–2, as originally planned. This reverses C75's cost-based drop of S3** (C75 ran arm 2 in S1 and S2 only, following Scenario_Spec §3's pre-stated choice of S3 as the scenario to drop). Setup as S2's (C75), with R0 = 3 and T_H = 28 (Scenario_Spec §3); runner change, tests, estimate and caps in C88. **Budget:** the professor checked the lab key's balance; no specific budget is set, the instruction is to finish S3 | [Decision, supervisor, 14 Dec 2026; reported by Max 15 Dec 2026. Budget: Max, 16 Dec 2026] Recorded 16 Dec 2026 |
| A86 | **Further analyses, plans only. Each design gets its own register entry before it runs:** (1) a one-input-at-a-time test of Qwen's answers: change prompt inputs one at a time and read the answers, with arms 1 and 3 on the same situations (finishes A75 item 2); (2) a separate stated-reasons test on fixed situations, **not** a re-run of arm 2; (3) qwen3.8-max vs qwen3.8-flash on about 1,000 real situations taken from the arm-2 runs; (4) no-API analyses: why caution rises before any death, why the arms differ, a re-decide-rate sweep with arm 3 and stand-in (b) (the E2 sweep of A41), and per-arm time-series figures; (5) the report states that deaths-only perception is a design-level limitation and that flash was chosen for cost. **Not chosen:** small max/flash runs, and the Beta-shape sweep | [Decision, Max, 16 Dec 2026] [Note, Claude Code] E2 as updated by A41 says the sweep runs with arm 3 and "NOT with a stand-in rule"; item (4) adds stand-in (b), C74's matched resampling of arm 2's answers. Left for (4)'s design entry |
| A87 | **No settled-start run of arm 2** (C108's variant B). The stricter check would be E26 after the start-up ramp is removed. Arm 2's reaction to deaths is measured directly at the answer level instead: C89 Part D, C100 and C107 | [Decision, Max, 18 Dec 2026] Reason: Qwen's caution also drifts with the day number, so even after a settled start a pass or fail could not be put down to deaths. Evidence: C100 (the day alone moves flash's caution by 0.105–0.188, beyond 2 SE in all four base prompts); C96 (a day effect of −0.05 to −0.08 before any death, not separable from % normal) |
| A88 | **"Arm 3, few-shot": a separate EXPLORATORY variant.** Qwen sees 30 worked examples (a situation and arm 2's answer to it) before it writes its rule. The 5 resulting rules are compared with the 5 zero-shot Qwen rules (C62). **Arm 3 itself does not change, and A49 still holds for it:** the few-shot rules are never reported as arm 3. Design: C112 | [Decision, Max, 19 Dec 2026, after the results of arms 1–3 were seen] Suggested by the prof at the 14 Dec 2026 meeting (recalled by Max on 19 Dec). The prof did not say which examples to use or what "better" means. The choice of examples and the scoring in C112 are Max's |

## B. Sources — extraction status

| Source | Status | Supplies |
|---|---|---|
| Weitz et al. 2020 *PNAS* 117(51) | **fully extracted** | disease model, all parameters, referent signature, sourced no-behaviour control |
| Gozzi, Perra & Vespignani 2025 *PNAS* 122(24) | **fully extracted from source code** | CBF and EFB rules, `r`/`β_B`/`μ_B`/`γ_beh`, age-stratified IFR, age structure, observation model, integration scheme |
| Urmi et al. 2025 *PNAS* (doi 10.1073/pnas.2500655122) | extracted from preprint | deaths-over-cases; two-component behaviour; PCA 88% one dimension |
| PMT meta-analysis, *IJDRR* 2023 (PII S2212420923002388) | extracted | feature effect sizes |

**B1 — Structural finding.** Gozzi's EFB, *as implemented in code*, is
`1/(1 + short_term·(deaths/dc)^k + long_term·(cum/Dc)^k)` with `k=1` — literally Weitz's
model C denominator. Two independent PNAS groups converge on one functional form.

**B2 — Population.** New York age structure × `IFR_10age` gives a population-weighted IFR of
0.9716%, against Weitz's flat 1.000%. Quota population at N=3,000:

| 0–9 | 10–19 | 20–24 | 25–29 | 30–39 | 40–49 | 50–59 | 60–69 | 70–79 | 80+ |
|---|---|---|---|---|---|---|---|---|---|
| 330 | 337 | 187 | 240 | 472 | 378 | 376 | 333 | 220 | 127 |

Realised mean IFR 0.9718%. Agents aged 60+ are 680 (22.7% of population) and contribute 88.3%
of deaths.

**B3 — Second instance of the project's central claim.** Gozzi's nine-city comparison produces
different winners under different metrics, and their R₀ posteriors for Santiago range from
4.20 [3.96, 4.42] to 1.77 [1.59, 1.97] depending only on which behavioural mechanism is assumed.
Independent of the DFD paper's internal disagreement.

**B4 — Symbol collision.** Gozzi's `mu` = 1/infectious period, `eps` = 1/latent period. Weitz's
`μ` = 1/latent, `γ` = 1/infectious. Same letters, opposite meanings.

**B5 — Parameter conflict.** Weitz: 2 d latent, 6 d infectious. Gozzi: 4 d latent, 2.5 d
infectious. Resolved in favour of Weitz (A2); sweep as sensitivity.

## C. Measured results

**C1 — Minimum N for behaviour to exist at all.** Well-mixed, Weitz model B, T_H=14, 20 seeds,
7-day mean signal:

| N | fadeout | peak I (control) | peak I (awareness) | final S (control) | final S (awareness) |
|---|---|---|---|---|---|
| 100 | 40% | 26.8 | 26.8 | 0.073 | 0.105 |
| 300 | 0% | 74.3 | 68.2 | 0.054 | 0.147 |
| 1,000 | 0% | 230.4 | 187.1 | 0.057 | 0.278 |
| 3,000 | 0% | 687.6 | 404.8 | 0.059 | 0.457 |
| 10,000 | 0% | 2293.8 | 819.3 | 0.058 | 0.658 |

At N=100 the behavioural arm and the control are **numerically identical**.

**C2 — Signal smoothing is required, not optional.** Final S at Weitz's δ_c: raw daily deaths
0.095 vs 7-day mean 0.278 at N=1,000; 0.286 vs 0.658 at N=10,000 (ODE reference 0.686).

**C3 — Scenario separation** (N=1,000, 25 seeds, Weitz reference rule — **to be re-measured
with CBF at N=3,000**):

| Scenario | peak I | final S |
|---|---|---|
| S1 (R₀=3, T_H=14) | 188.2 | 0.278 |
| S2 (R₀=2, T_H=14) | 101.9 | 0.443 |
| S3 (R₀=3, T_H=28) | 203.4 | 0.213 |

S2 separates strongly; S3 separates on final S only. S3 is the one to drop under budget pressure.

**C4 — Shape-metric reliability** (30 seeds, computed on incidence; Cohen's *d* between control
and awareness):

| Metric | N=1,000 | N=3,000 |
|---|---|---|
| final susceptible fraction | 3.76 ✅ | 3.37 ✅ |
| Weitz symmetry (incidence) | 0.60 ❌ | **2.58 ✅** |
| quantile symmetry | 0.38 ❌ | 0.63 ❌ |
| peak share | 0.75 ❌ | 1.09 ~ |
| duration | 0.79 ❌ | 1.24 ~ |

At N=3,000 Weitz symmetry gives control 1.52 ± 0.68 vs awareness 0.28 ± 0.03.

**C5 — Response gradation.** Final S as δ_c varies over 500×:

| N | 1e-6 | 5e-6 | 2e-5 | 1e-4 | 5e-4 | spread |
|---|---|---|---|---|---|---|
| 1,000 | 0.275 | 0.275 | 0.269 | 0.201 | 0.086 | 0.189 |
| 3,000 | 0.385 | 0.399 | 0.407 | 0.259 | 0.084 | 0.323 |
| 10,000 | 0.698 | 0.629 | 0.352 | 0.265 | 0.085 | 0.612 |
| 30,000 | 0.819 | 0.488 | 0.305 | 0.270 | 0.080 | 0.739 |

At N=1,000 a 20× change across Weitz's operating range produces **no change** (0.275, 0.275,
0.269) — the awareness signal is effectively binary.

**C6 — Event counts at N=1,000.** Whole epidemic: 8.2 deaths across 7.4 days; 721 infections
across 61 days. This is why the signature must be measured on incidence.

**C7 — Averaging window matters more than N for response gradation.** Final S across
δ_c ∈ [1e-6, 3e-4], 12 seeds:

| N | signal window | spread |
|---|---|---|
| 1,000 | 7-day (current) | 0.190 |
| 1,000 | 14-day | 0.332 |
| 1,000 | 28-day | **0.447** |
| 1,000 | 56-day | 0.490 |
| 1,000 | cumulative deaths only | 0.017 (useless — a ratchet, saturates) |
| 3,000 | 7-day | 0.274 |
| 3,000 | 28-day | **0.593** |
| 10,000 | 7-day (reference) | 0.629 |

A 28-day window at **N=1,000** (0.447) outperforms a 7-day window at **N=3,000** (0.274).
Trade-off: a 28-day window means agents respond to month-old information, adds ~14 days of lag
comparable to T_H, and departs from Weitz's sourced 7-day smoothing.

*Correction 13 Dec 2026 (the text above is unchanged):* "Weitz's sourced 7-day smoothing" is wrong. Weitz Methods does not source the smoothing: Weitz's agents react to the current death rate, δ(t) = γ_H·H(t) (D10), and the paper's 7-day average is applied to mobility data. That reading of the paper is still to be checked against the PDF. Gozzi's `D_rep` is yesterday's deaths, not a mean (A24). So neither the 7-day nor the 28-day window is sourced; both are modelling choices on the measurements above (and C2). See the A8 note. [Max, 13 Dec 2026]

**C8 — Test 1 under the 12-substep scheme.** N=100,000, 10/10 seeds, behaviour off, 900 days:
mean final S = 0.05801 vs ODE target 0.0594 (2.34% relative error); implied R0 = 3.0225
(per-seed mean 3.0226 ± 0.0124). [Speculation, high confidence] SEM ≈ 0.0124/√10 ≈ 0.0039; the
0.0226 gap from R0=3.0000 is ~5.8 SEMs, too large to attribute to sampling noise alone. Likely a
small residual bias from discretisation error compounding across the E→I→H→D chain (three
sequential sub-stepped transitions), distinct from the single-transition check in D1 that gave
3.006. Not yet distinguished from an implementation issue — see E15.

**C9 — Substep convergence, resolved.** N=100,000, 30/30 seeds, behaviour off, 900 days
(ODE reference final S = 0.05952 at R0=3.0000 exactly):

| substeps | mean final S | implied R0 | R0 std | SEM | gap (SEM units) |
|---|---|---|---|---|---|
| 12 | 0.05807 | 3.0216 | 0.0150 | 0.0027 | 7.92 |
| 24 | 0.05858 | 3.0140 | 0.0144 | 0.0026 | 5.30 |
| 48 | 0.05955 | 2.9997 | 0.0183 | 0.0033 | **-0.08** |

Gap shrinks monotonically (7.92 → 5.30 → -0.08) and is statistically indistinguishable from
zero at 48 — confirms genuine discretisation bias shrinking as dt→0, rules out an
implementation bug. In relative-error terms: 12 substeps → 2.44% (fails even the old 2%
tolerance), 24 → 1.58% (fails 1%), 48 → 0.05% (passes 1% comfortably). **A20 revised: 48
sub-steps/day, not Gozzi's default of 12.** Gozzi's own model has one fewer sequential
sub-stepped compartment (no H/death-delay chain), so their published default does not carry
enough precision for this model's extra compartment. Convergence order not identifiable from
3 points (bias drops 35% then far more than either O(dt) or O(dt²) predicts — seed noise
contributes at 48), but not needed for the decision: 48 clears the tolerance with margin.

**C10 — Test 1 closed against `src/model.py`.** Repointed from the `experiments/abm.py` pilot
(G2 resolved) with the tolerance tightened 2% → 1% (G1 resolved). N=100,000, 30/30 seeds,
days=900, behaviour off: mean final S = 0.05926 vs ODE target 0.05952 — **0.431% relative
error**. Pass, with roughly 2.3× margin under the 1% gate.

**C11 — Mean-field recovery re-run at full Test 2 scale (N=100,000, 30/30 seeds, days=900, 48
sub-steps/day; `src/model.py`'s `run_weitz_behaviour` fixed to δ(t)=γ_H·H(t), continuous,
recomputed every sub-step, zero lag — D10's fix, now actually applied in `src/`, not just the
`experiments/verify_meanfield_delta_bug.py` diagnostic). ODE reference final S = 0.52502.
`experiments/meanfield_recovery_fullscale.py`, raw output in
`results/meanfield_recovery_fullscale.json`:

| Variant | seeds used | mean final S | relative error | gap in SEMs |
|---|---|---|---|---|
| a. direct-g (deterministic, no per-agent draws) | 30/30 | 0.50105 | 4.56% | −7.11 |
| b. continuous-q (two-sided, redrawn every sub-step — what `src/model.py` implements) | 30/30 | 0.50331 | 4.13% | −6.62 |
| c. daily-q (two-sided, decided once/day — original spec cadence) | 30/30 | 0.49401 | 5.91% | −8.05 |

All three are 6.6–8.1 SEMs below the ODE — statistically real at this scale, not sampling
noise, and **all three land outside even Test 1's 1% tolerance and outside the 2% tolerance
`tests/test_meanfield_recovery.py` currently states.** See D11 for why this contradicts the
5-seed diagnostic, and E16 for the consequence.

**C12 — δ_c sweep confirms the small-H-count hypothesis (D11).** Isolated to the deterministic
`direct-g` variant only (no per-agent draws, no q, no cadence question — cleanest signal),
N=100,000, 30/30 seeds, days=900, 48 sub-steps/day, `experiments/meanfield_deltac_sweep.py`,
raw output `results/meanfield_deltac_sweep.json`. ODE reference recomputed separately for each
δ_c (not reused from C11):

| δ_c | mean peak H (agents) | ODE final S | ABM mean final S | relative error | gap in SEMs |
|---|---|---|---|---|---|
| 0.5 (baseline, C11) | 23.0 | 0.52502 | 0.50105 | 4.56% | −7.11 |
| 2.0 | 66.5 | 0.29368 | 0.29399 | 0.10% | 0.26 |
| 3.5 | 104.8 | 0.27850 | 0.27810 | 0.14% | −0.36 |
| 7.0 | 172.5 | 0.25146 | 0.25347 | 0.80% | 2.23 |

**The bias collapses as δ_c grows: 4.56% → 0.10% → 0.14% → 0.80%, and only δ_c=0.5's gap is
large in SEM terms (the rest are within ~2 SEMs of zero).** [Fact] This confirms D11's
speculation: at δ_c=0.5 the behavioural throttle is being driven by an H-compartment stock that
peaks around 23 agents out of N=100,000 — small enough that the ABM's discrete, stochastic H(t)
diverges materially from the ODE's continuous H(t) feeding the same nonlinear g(·). At δ_c≥2.0,
where peak H is in the tens-to-hundreds, the discrepancy is gone. Note the measured peak H
values (23, 66.5, 104.8, 172.5) run noticeably higher than D11's naive threshold approximation
H≈δ_c·T_H (7, 28, 49, 98) — the epidemic overshoots the point where δ=δ_c before the throttle
turns it over, roughly by a factor of ~2–3×, so use the measured peak-H figures, not the naive
approximation, going forward. **Not yet done this round (deliberately — one variable isolated at
a time):** re-checking whether the two-sided `q` variants (continuous-q, daily-q) show the same
collapse at larger δ_c; whether Weitz's own N=10,000,000/δ_c=50 regime (peak H order ~10⁴–10⁵)
would ever hit this regime at all, versus it being an artifact specific to rescaling δ_c down for
smaller N; and what, if anything, this implies for Test 2's tolerance or for arm 1/2's actual
operating δ_c (register-sourced, not free to change on this basis alone). Reported, not decided.

**C13 — Arm 1's own trigger constant (CBF's γ_beh, not Weitz's δ_c) checked against N=3,000, the
project's actual settled population — higher priority follow-up to C12.**
`experiments/cbf_gamma_beh_scale_check.py`, raw output `results/cbf_gamma_beh_scale_check.log`.

*Sourced constant, verified directly against Gozzi's code* (`models/compartment_model_age_deaths.py`
and `example.ipynb` cell 10 at `github.com/ngozzi/covid-behavior-models`, the same repo already
used for A20/C9's substep-default verification): CBF's global mechanism is
`prob_S_to_SB = β_B·(1 − exp(−γ_beh·deaths_yesterday))`, i.e. `deaths_yesterday` is a raw,
previous-day death **count** (a flow), not a stock like Weitz's H. The only concrete numeric
values anywhere in the repo — `constants.py` carries none, and per-city ABC posteriors are not
published as one canonical number (E8, unchanged) — are the authors' own demo defaults in
`example.ipynb`, run against Madrid (N=6,779,888): **β_B=0.5, μ_B=0.01, r=0.5, γ_beh=10⁰=1**,
swept illustratively over γ_beh∈{1, 0.1, 0.01, 0.001}. [Fact] This is Gozzi's own code default,
same evidentiary status as the `daily_steps=12` default settled empirically in C9 — not a fitted
value.

*Translating γ_beh into "an equivalent count" the way δ_c was is NOT clean, and is reported
rather than decided, for two independent reasons:* (a) γ_beh is the rate constant of an
**exponential** saturating function, not a power-law threshold like `(δ/δ_c)^k` — there is no
single canonical "count" to read off; the half-saturation count `ln(2)/γ_beh` and the e-folding
count `1/γ_beh` differ by <1.5×, so this ambiguity doesn't change the conclusion below, but it is
a choice, not a fact. (b) Gozzi's γ_beh was demonstrated against a **raw same/previous-day death
count**; this project's own arm-1 design (`Design_Spec_Perception_and_Population.md` §3) drives
CBF from a **smoothed rolling-mean** death signal instead (`deaths_7day_mean` there; A8/C7 later
settled the project-wide window at 28 days) — reusing γ_beh unchanged against a differently-scaled
smoothed input is not well-defined without a re-derivation not attempted here.

*What IS clean — the calculation, both ways:* at Gozzi's own reference scale (Madrid,
N=6,779,888, γ_beh=1), the implied half-saturation count is **0.693 deaths/day** — already
sub-single-digit at the AUTHORS' OWN calibration population, before touching N=3,000 at all. If
γ_beh is rescaled the same proportional-to-N way δ_c was (`γ_beh_project = γ_beh_demo ×
N_demo/N_project`), at N=3,000 that gives γ_beh≈2,260 and an implied half-saturation count of
**0.00031 deaths/day** — saturating on the very first death. Both routes land far below
single-digit, i.e. in the *worse-than-broken* range, not the safe tens-to-hundreds range C12
established.

*What is clean regardless of the translation choice — direct simulation, N=3,000, 30/30 seeds,
600 days, 48 sub-steps/day, behaviour OFF (the upper bound; a working throttle only shrinks
these further):*

| Quantity | mean | std | min | max |
|---|---|---|---|---|
| peak H (stock, agents) | 12.93 | 2.61 | 6 | 19 |
| peak daily deaths (flow, raw count) | 2.53 | 0.56 | 2 | 4 |

**[Fact] At N=3,000, the raw counts ANY count-based behavioural trigger would see — Weitz's H
stock or CBF's daily-death flow, regardless of which specific rule or parameter value drives it
— are already in or below C12's "broken" regime (peak H≈23 there gave 4.56% error; N=3,000's own
disease-only ceiling is peak H≈13, peak daily deaths≈2.5), and this is the *ceiling*, not the
typical case, since a working behavioural throttle only suppresses transmission further and
shrinks these counts more.** This reframes the question: it is not only "did we pick a bad δ_c,"
but potentially "is N=3,000 itself too small for any death/hospitalisation-count-based
behavioural trigger to escape the small-count bias regime" — independent of arm 1's specific
rule. N=3,000 is a hard-settled constraint (A7/D3) chosen for a different reason (response
gradation, C5), so this is **reported, not decided**: whether this is a genuine problem for arm
1/Test 2, and if so whether the fix is a different N, a different trigger formulation, or
something else, is for the planning chat.

**C14 — Ceiling scaling check: is peak-H/peak-deaths growth linear in N?** Follow-up to C13,
`experiments/ceiling_scaling_check.py`, raw output `results/ceiling_scaling_check.log`. Same
disease-only (behaviour OFF), 30/30-seed, 600-day, 48-substep/day setup as C13, now also at
N=10,000 and N=30,000:

| N | peak H mean (std, min–max) | peak daily deaths mean (std, min–max) | N-ratio | peak-H-ratio | peak-deaths-ratio |
|---|---|---|---|---|---|
| 3,000 | 12.93 (2.61, 6–19) | 2.53 (0.56, 2–4) | 1.00× | 1.00× | 1.00× |
| 10,000 | 38.10 (4.27, 30–47) | 5.50 (0.92, 4–7) | 3.33× | 2.95× | 2.17× |
| 30,000 | 111.40 (9.91, 92–132) | 12.03 (1.72, 9–16) | 10.00× | 8.61× | 4.75× |

**[Fact] Growth is sub-linear in N for both quantities, and much more so for peak daily deaths
than peak H** (a 10× increase in N gives 8.61× peak H but only 4.75× peak daily deaths — H is a
~14-day-dwell stock accumulating a flow, so it smooths the same sub-linearity further). By
N=30,000, peak H (111.4) sits inside C12's "safe" range (66.5–172.5, ≤0.80% error there); peak
daily deaths (12.0) is still well below C12's H-based safe range, but C12 never tested a
deaths-flow-based trigger directly, so this is not a direct read-across — reported as raw scaling
data only, no N recommendation implied.

**C15 — State-count check (Design_Spec_Perception_and_Population.md §5) at N=10,000/30,000, a
simple stand-in rule, no arm 1 built.** `experiments/state_count_check.py`, raw output
`results/state_count_check.log`. Fields used: `age_band` (10, quota-drawn), `occupation_flex`
and `response_efficacy` (3 bins each, Design_Spec §3/§4's already-decided provisional
Beta(2,2)/fixed defaults — not invented here), `own_health` (3, Sec 2a's fully-specified
mapping), and three population-wide dynamic fields binned with **hand-picked, explicitly
provisional edges** (Design_Spec §8 item 2 states bins are unsettled) — `deaths_28day_mean`
per-capita (8 bins, [0, 0.001]), `cumulative_deaths` per-capita (6 bins, [0, 0.01]), `social_norm`
(10 bins, [0.5, 1.0]). **Omitted:** `local_deaths_7d` (CBF's local/contact-weighted mechanism) —
no contact-network structure exists in the well-mixed `src/model.py` disease model (A5), so
"local" would trivially equal "global" here; this omission removes a factor of 4 from the
design spec's own combinatorial table and is flagged, not silently absorbed. Decision cadence:
every decision-eligible agent (not in H/D) logged every day (p=1, the upper bound on total
decisions — a lower cadence only shrinks the denominator, so this is the most conservative case
for the ratio). One seed per N (a single full run, as asked):

| N | distinct states | total decisions | ratio | compression if perfectly cached |
|---|---|---|---|---|
| 10,000 | 3,364 | 5,946,724 | 0.000566 | ~1,768× |
| 30,000 | 3,040 | 17,840,400 | 0.000170 | ~5,869× |

**[Fact] Distinct states realized (3,040–3,364) are a small fraction even of this stand-in's own
structurally-reachable ceiling** — only 60 of the 90 (age×occ×eff) static combinations are ever
realized (school-age and retired bands have a FIXED, not free, `occupation_flex` per Design_Spec
§3, so they contribute only 1 occ-bin each, not 3 — verified directly, not a bug), giving a
reachable ceiling of 60×3×8×6×10=86,400, of which ~3.5–3.9% is actually visited. **Distinct
states did not grow with N (3,364 at N=10,000 vs 3,040 at N=30,000) while total decisions grew
~3×** — larger N converges the epidemic trajectory closer to its deterministic (ODE-like) shape
(register C9's convergence story), so the number of distinct day-to-day dynamic-bin combinations
visited does not obviously increase with N. **This is a single seed per N, a stand-in rule (not
CBF), and hand-picked bins — reported as a first empirical read, not a settled caching
conclusion.** No N or caching decision made here.

**C16 — δ_c-sweep methodology repeated with CBF's OWN mechanism (not Weitz's) — does N=30,000
work for the real rule?** `experiments/cbf_deltac_sweep.py` (+ an inline extension to larger T,
`results/cbf_deltac_sweep_ext.log`/`.json`), deterministic direct-g only, no per-agent draws, no
S/S^B compartment split — same isolation principle as C12, but this time using CBF's actual
sourced formula (C13): `g_CBF(D) = 1 − β_B·(1 − exp(−γ_beh·D))`, with **D = deaths[t−1], a raw
one-day-LAGGED death count** (CBF's own published design — recomputed once per day, not every
sub-step; this is not the D10 bug being reintroduced, it is what CBF's formula actually
specifies). β_B held at Gozzi's sourced demo value 0.5 throughout (C13); γ_beh swept via its
characteristic count `T = 1/γ_beh`, at values chosen to extend past C12's progression once the
first four points didn't converge. 30/30 seeds, days=900, 48 sub-steps/day, ODE recomputed per
(N, T):

| N | T | mean peak daily deaths | ODE final S | ABM mean final S | relative error | gap (SEMs) |
|---|---|---|---|---|---|---|
| 30,000 | 0.5 | 8.2 | 0.31148 | 0.27435 | 11.92% | −17.92 |
| 30,000 | 2.0 | 9.5 | 0.23202 | 0.20841 | 10.17% | −16.11 |
| 30,000 | 3.5 | 10.2 | 0.18140 | 0.16703 | 7.92% | −12.58 |
| 30,000 | 7.0 | 10.9 | 0.12896 | 0.12282 | 4.76% | −9.02 |
| 30,000 | 15 | 11.6 | 0.09335 | 0.09126 | 2.24% | −4.56 |
| 30,000 | **30** | **11.8** | 0.07652 | 0.07618 | **0.45%** | −0.96 |
| 30,000 | **60** | **11.9** | 0.06800 | 0.06802 | **0.03%** | 0.06 |
| 30,000 | 120 | 12.0 | 0.06375 | 0.06393 | 0.28% | 0.56 |
| 30,000 | 250 | 12.0 | 0.06155 | 0.06190 | 0.57% | 1.10 |
| 10,000 | 0.5 | 4.7 | 0.25686 | 0.17944 | 30.14% | −26.29 |
| 10,000 | 2.0 | 5.1 | 0.13901 | 0.12183 | 12.36% | −11.56 |
| 10,000 | 3.5 | 5.3 | 0.10727 | 0.09984 | 6.92% | −6.92 |
| 10,000 | 7.0 | 5.4 | 0.08379 | 0.08097 | 3.37% | −3.79 |

**[Fact] At N=30,000, the bias does become small — but not until T≈30–60 (γ_beh≈0.017–0.033),
where it's statistically indistinguishable from zero (≤1 SEM).** Below that (T≤15), the error is
large and highly significant (2.2–17.9 SEMs), far worse at every matched T than Weitz's own
mechanism was in C12 (compare: Weitz needed only T≈2.0 to reach ≤0.3 SEMs; CBF needs T≈30–60, an
order of magnitude higher). **Critically, mean peak daily deaths barely changes across this
entire "safe" transition (11.6→11.8→11.9→12.0), sitting right at C14's disease-only ceiling for
N=30,000 (12.03)** — the bias only vanishes once γ_beh is so small that the behavioural effect is
nearly switched off (at T=60, peak transmission reduction is ~9%; at T=250, ~2%), i.e. the model
is converging to something close to Test 1's already-validated no-behaviour case, not to a
meaningfully-behavioural one. A γ_beh anywhere near Gozzi's own sourced demo value (γ_beh=1,
i.e. T=1, between this sweep's T=0.5 and T=2.0 points) shows 10–12% error at N=30,000 — nowhere
near safe.

**Confound, flagged not resolved:** CBF's one-day lag (a discrete, previous-day count, unlike the
corrected zero-lag continuous Weitz mechanism) is itself a plausible independent contributor to
the residual — D10 showed a bare 1-day lag alone produced ~26% error even with H-based δ at
N=100,000. This sweep does not separate "small flow-count" from "one-day lag" as two effects; it
tests CBF's mechanism exactly as published, which has both. Isolating them (e.g. a zero-lag,
continuous-flow variant of CBF's formula) has not been done and is a natural next step, not taken
here since it wasn't asked for this round.

**Answer to "does N=30,000 work for the real rule, not just Weitz's": only for a weak
behavioural effect (T≳30, close to no-behaviour). For anything resembling Gozzi's own
demonstrated γ_beh, N=30,000 is not safe by this measure.** Reported, not decided — no N,
tolerance, or arm-1 design choice has been made on this basis.

**C17 — CBF exactly as arm 1 is actually specified to run (not Gozzi's literal formula): the
bias resolves at both N=10,000 and N=30,000.** Single test, not a sweep — the one configuration
the project actually intends: `experiments/cbf_28day_mean_test.py`. `g_CBF(D) = 1 −
β_B·(1−exp(−γ_beh·D))`, **β_B=0.5 and γ_beh=1 held exactly at Gozzi's sourced value (C13), not
substituted** — the only change from C16 is that **D is the project's actual settled signal, a
28-day rolling mean of daily deaths (A8/C7, Design_Spec §2/§3), using days strictly before today
(shrinking window for the first 28 days), not Gozzi's literal single-day-lagged raw count.**
Deterministic direct-g only, no per-agent draws. The ODE reference is a genuine delay
differential equation (a trailing 28-day integral, `N·(Dcum(t)−Dcum(t−28))/28`) implemented as a
fixed-step (dt=0.25 d) RK4 integrator with a stored cumulative-death history — sanity-checked
against the known Test 1 ODE target with β_B=0 (behaviour off): reproduced 0.05952 to 5 decimals,
confirming the integrator itself is correct before trusting its behavioural-mode output. 30/30
seeds, days=900, 48 sub-steps/day:

| N | mean peak daily deaths | ODE final S | ABM mean final S | relative error | gap (SEMs) |
|---|---|---|---|---|---|
| 10,000 | 5.3 | 0.13260 | 0.12973 | 2.16% | −1.10 |
| 30,000 | 10.0 | 0.21761 | 0.21428 | 1.53% | −1.76 |

**[Fact] Both gaps are within ~2 SEMs of zero — statistically indistinguishable from no bias,
at Gozzi's own sourced γ_beh, unmodified.** This is a dramatic change from C16, where the same
γ_beh=1 (T=1) against Gozzi's own literal one-day-lag signal showed 10,000: ~21% and 30,000:
~11% error (interpolating C16's T=0.5/T=2.0 points), each 15+ SEMs from zero. **The 28-day
averaging — adopted in A8/C7 for an unrelated reason (response gradation at small N, C5/C7) —
also resolves the small-flow-count bias this session has been chasing since C11.** [Speculation,
medium confidence] This is consistent with the working hypothesis all along (C12/D11/C13): the
problem was never γ_beh specifically, it was feeding a nonlinear saturating function a raw,
high-variance single-sample count; a 28-day mean is a ~28x variance-reduction on exactly that
count, so this is the expected mechanism, not a coincidental fix.

**Not yet answered, and not tested this round (not asked):** whether this also holds at
N=3,000 — the project's actual settled operating population (A7/D3), not the N=10,000/30,000
explored this session. C13 already showed N=3,000's own disease-only ceiling (peak daily
deaths≈2.5) is smaller than N=10,000's here (5.3) — smaller than either point in this clean
result — so this is not a foregone conclusion at N=3,000 and would need its own test. Also not
tested: the two-sided (stochastic, per-agent) version of CBF's S/S^B mechanism — this remains a
deterministic direct-g isolation only, per C12/C16's methodology.

**C18 — CBF's REAL S/S^B mechanism (not `direct-g`) built and tested at N=3,000/10,000/30,000
(D12/E17's requested follow-up).** `src/model.py`'s new `run_cbf_behaviour` implements S and
S^B as separate tracked compartments with genuine sub-step competing-hazards transitions,
verified directly against Gozzi's `compartment_model_age_deaths.py` (fetched and read in full
this round): from S, one joint "leave" draw split by relative hazard between adoption
(`prob_S_to_SB = beta_B*(1-exp(-gamma_beh*D(t)))`) and infection (full force of infection); from
S^B, one joint "leave" draw split between relaxation (`prob_SB_to_S = mu_B*(S+R)/N`) and
infection at the reduced rate `r*foi`. With individual agents rather than Gozzi's age-group
binomial counts, the equivalent is two sequential per-agent Bernoulli draws (leave, then
destination) — distributionally identical by multinomial thinning, not an approximation.
beta_B=0.5, mu_B=0.01, r=0.5, gamma_beh=1 (Gozzi's own sourced demo values, C13, unmodified);
D(t) is the project's actual settled signal — a 28-day rolling mean of daily deaths, shrinking
window, days strictly before today (A8/C7, C17's convention) — not Gozzi's own literal
yesterday-count.

Reference: a genuine 7-state (S, S^B, E, I, H, R, D) delay-differential-equation system,
fixed-step RK4 (dt=0.25d), same delay-history convention as the ABM. Sanity-checked first (as
C17's reference was): with beta_B=0, S^B never receives inflow and the system collapses exactly
to Test 1's validated 6-state system — reproduced 0.05952 to 5 decimals (0.0002% relative
error), confirming the integrator before trusting its behavioural-mode output.

`experiments/cbf_real_mechanism_test.py`, raw output `results/cbf_real_mechanism_test.json`/
`.log`. Real per-agent stochastic S/S^B ABM (not `direct-g`), 30/30 seeds, days=900 (C16/C17's
convergence-testing convention, not the 600-day production run length), 48 sub-steps/day:

| N | mean peak daily deaths | ODE final S | ABM mean final S | relative error | gap (SEMs) |
|---|---|---|---|---|---|
| 3,000 | 2.6 | 0.14643 | 0.13979 | 4.54% | −0.90 |
| 10,000 | 4.8 | 0.22199 | 0.23182 | 4.43% | 1.13 |
| 30,000 | 9.2 | 0.29849 | 0.28169 | 5.63% | −3.12 |

**[Fact] Unlike C16/C17's `direct-g` results (which improved or stayed flat as N grew — C17:
2.16%/1.53% relative error at N=10,000/30,000, both gaps <2 SEMs), the real mechanism's relative
error does NOT shrink monotonically with N (4.54% → 4.43% → 5.63%), and the sign of the gap
flips between N=10,000 (+1.13 SEMs) and N=30,000 (−3.12 SEMs).** All three N show a
similar-magnitude relative error (~4.4-5.6%), roughly double C17's `direct-g` error at the
matching N, and N=30,000's gap is the only one exceeding ~2 SEMs.

**[Fact] This is NOT a small-count artifact of the kind C12/D11 found for Weitz's H-stock.** A
diagnostic run (10 seeds/N, not part of the committed batch) measured mean peak S^B population:
555 (N=3,000), 3,999 (N=10,000), 16,122 (N=30,000) — two to four orders of magnitude above C12's
"broken" threshold (peak H≈23-172, where the bias was shown to collapse). The bias here persists
at S^B counts large by C12's own standard, so C12's explanation does not transfer to this
mechanism.

[Speculation, low confidence] The magnitude (~4-6%) and its failure to shrink with N instead
resembles E16's still-open C11 residual — Weitz's own two-sided `q` mechanism (continuous-q)
showed a statistically real 4.13% gap at N=100,000 (30 seeds, large H counts throughout) that
was never explained by small counts either. If the two are related, the common thread may be an
intrinsic mean-field-approximation gap in how a stochastic compartment split interacts with a
nonlinear saturating adoption function, independent of N — but this is not established, only
noted as a parallel worth checking.

**Not decided here (per CLAUDE.md's working convention):** whether ~4-6% is an acceptable
tolerance for Test-2-style closure of the real CBF mechanism; whether N=3,000 (arm 1's actual
operating population, A7/D3) is "safe" by this measure — its own gap (−0.90 SEMs) is not
significant, but its relative error (4.54%) is comparable to N=30,000's significant one, a case
where the SEM criterion and the relative-error criterion disagree, itself worth flagging; what,
if anything, explains the non-monotonic-in-N pattern; and whether any of this changes arm 1's
viability or design. Reported to the planning chat, not decided.

**C19 — C18 re-run at 90 seeds for N=3,000/10,000 (N=30,000 left alone; already >2 SEMs at 30
seeds) to check whether the ~4.5% gap was noise a 30-seed SEM couldn't rule out.**
`experiments/cbf_real_mechanism_seed_check.py` (imports C18's own `_worker`/`ode_final_S`
unchanged — no model or reference change, seeds 0-29 identical to C18's, 60 more added), same
parameters, days=900, 48 sub-steps/day. Raw output `results/cbf_real_mechanism_seed_check.json`/
`.log`:

| N | seeds | mean final S | ODE final S | relative error | gap (SEMs) |
|---|---|---|---|---|---|
| 3,000 | 30 (C18) | 0.13979 | 0.14643 | 4.54% | −0.90 |
| 3,000 | **90** | 0.13906 | 0.14643 | **5.03%** | **−1.66** |
| 10,000 | 30 (C18) | 0.23182 | 0.22199 | 4.43% | +1.13 |
| 10,000 | **90** | 0.23005 | 0.22199 | **3.63%** | **+1.55** |

**[Fact] Neither point estimate collapsed toward the ODE with 3x the seeds** (N=3,000's relative
error rose slightly, 4.54%→5.03%; N=10,000's fell somewhat, 4.43%→3.63%, but not toward zero).
**Both gaps grew in SEM terms** (0.90→1.66; 1.13→1.55) — roughly consistent with a persistent,
non-shrinking bias viewed through a tightening SEM (√(90/30)=1.73× predicts 1.56 and 1.96
respectively from pure variance-reduction alone; observed growth, 1.66 and 1.55, is in the same
range). **Neither individually crosses the "several SEMs" bar C18/this round's request used as
the marker of a confirmed bias** — so this round does not, by itself, settle the question on
the pre-registered criterion. But the direction is uniform across all three N and both seed
counts now measured: no configuration's relative error has approached 0%, and the trend with
more seeds is toward greater statistical confidence in a nonzero gap, not away from it. [Speculation,
medium confidence] Combined with N=30,000's already-significant −3.12 SEMs (C18, unchanged) and
the seed-count trend here, the evidence leans toward "a real, roughly N-independent bias of a
few percent" over "N=30,000 was a 30-seed outlier" — but this is a read of a trend, not a
result that has itself cleared the bar. **Not decided here:** whether to run further seeds to
settle N=3,000/10,000 individually, what magnitude of bias would be tolerable for Test
2-style closure of the real CBF mechanism, and what (if anything) explains a bias that neither
grows nor shrinks with N. Reported to the planning chat.

**C20 — Final interpretation of C18/C19: the ~4-6% gap is real, N-independent, and not a coding
artifact — accepted as a documented limitation, not chased further.** [Decision, planning chat,
informed by C18/C19] Two separate concerns raised by this investigation are now resolved:

1. **C13's small-count concern is resolved.** C13 warned that N=3,000's own raw death/H counts
   sit in or below C12's "broken" small-count regime, raising doubt about whether ANY
   count-based trigger (Weitz's H-stock or CBF's own mechanism) could work at N=3,000 without a
   Jensen's-gap-style bias. C18's diagnostic measured the actual stock at risk for CBF's real
   two-compartment mechanism — peak S^B population — at 555 (N=3,000), 3,999 (N=10,000), 16,122
   (N=30,000): two to four orders of magnitude above C12's threshold (peak H≈23-172) at every N
   tested, including N=3,000. Combined with C17's finding that the 28-day mean already smooths
   the raw death-count input enough to avoid the same bias on the trigger side, both halves of
   the small-count concern are closed. **This is confirmed NOT what explains the remaining gap.**

2. **The remaining ~4-6% relative-error gap between the real CBF ABM and its DDE mean-field
   reference is real and does not shrink with N.** C18 measured 4.54%/4.43%/5.63% relative error
   at N=3,000/10,000/30,000 (30 seeds); C19's 90-seed re-run of the two smaller N moved the point
   estimates to 5.03%/3.63% and pushed both further from zero in SEM terms (0.90→1.66;
   1.13→1.55), while N=30,000 already stood at −3.12 SEMs. No N tested shows the gap collapsing
   toward zero the way Test 1's disease-only convergence does.

3. **Confirmed not a coding bug**, checked two ways, independent of the N-sweep itself: (a) a
   1,000,000-trial Monte Carlo of the competing-hazards two-sequential-Bernoulli-draw code
   against the theoretical joint-multinomial split, across four representative hazard-rate pairs
   including an edge case (zero adoption rate), matched theory within 3× sampling SEM in every
   case; (b) the 28-day rolling-mean window computation, fed the identical death sequence from
   an actual beta_B>0 ABM run, reproduced the DDE reference's cumulative-difference formula to
   within floating-point precision (max diff = 0.0) at every day of a 200-day run, including the
   shrinking-to-full-window transition at day 28.

**[Decision]** Given (1) and (3) rule out the two most likely mechanical explanations, and (2)
shows the gap is stable in magnitude and persistent (though not monotonic in sign) across three
population sizes and two seed counts, this is recorded as a genuine, modest limitation of
comparing this stochastic two-compartment model against its mean-field DDE reference — similar
in kind (though not confirmed in cause) to E16's separately-open Weitz-mechanism residual.
**Recommendation, adopted: treat the ~4-6% gap as a documented, accepted feature of this
comparison rather than a defect to keep chasing with more seeds, more N, or further mechanism
audits.** This closes E18.

**C21 — Per-agent `response_efficacy` wired into CBF's `r`, replacing the flat r=0.5 used
throughout C13-C20's validation round.** `src/model.py` gains
`cbf_r_from_response_efficacy(response_efficacy) = 1 - response_efficacy`, computed once per
agent (static, not recomputed per day — response_efficacy does not change over an agent's
lifetime) inside `run_cbf_behaviour`, which now REQUIRES a length-N `response_efficacy` array
(normally `Population.response_efficacy` from `src/population.py`) in place of the old scalar
`r_factor` parameter.

**[Decision, unsourced]** The mapping itself — higher response_efficacy (an agent's belief that
precautions work) gives a lower residual transmission rate `r_i` while that agent is in S^B —
is a stated modelling choice, not a sourced formula: no paper specifies how response_efficacy
maps onto CBF's `r`, only that response_efficacy is the PMT construct (β=+0.251) that maps to it
(Sourcing_Pack_v3.md Sec 3a, Design_Spec_Perception_and_Population.md Sec 2). **Same
evidentiary status as occupation_flex's own values (A13/A14 area): sourced construct, unsourced
mapping/values.**

Verified before calling this done (`tests/test_cbf_response_efficacy.py`): (a) `r_i == 1 -
response_efficacy_i` checked directly against a handful of values and against a real built
population; (b) the effective cautious transmission rate `r_i * beta` is confirmed strictly
decreasing as response_efficacy rises from 0 to 1 (101-point sweep); (c) `run_cbf_behaviour` now
rejects a `response_efficacy` array of the wrong length instead of silently misaligning it; (d)
a smoke run with the real quota-drawn population wires through end to end without error.

**Realised population-average `r_i`, measured not assumed** (N=3,000, Beta(2,2), seed=0 — the
same population `tests/test_population.py` exercises): response_efficacy mean 0.4992 (SD
0.2216), so **mean r_i = 0.5008**. This lands close to Gozzi's flat demo default (r=0.5, C13)
because Beta(2,2)'s expectation is exactly 0.5 — but this is the realised finite-N draw, not a
guarantee, and would differ under a different seed or a different swept Beta shape (Design_Spec
Sec 6 Step 3's stated later sweep).

**Not done this round (deliberately, per instruction): the N=3,000/10,000/30,000 validation
battery (C18/C19/C20's own tests) has NOT been re-run with per-agent r.**
`experiments/cbf_real_mechanism_test.py` and `experiments/cbf_real_mechanism_seed_check.py`
still call the old `r_factor=` keyword and will error if run as-is — they need updating (build a
`Population` per N, pass `response_efficacy` through) before they can run again. That update,
and the re-run itself, are a separate step.

**C22 — CBF with per-agent response_efficacy-derived r, validated at N=3,000/10,000/30,000
against the same flat-r=0.5 DDE reference used in C18/C19. [Measured, closed]**

**N=3,000 (operating size for all four arms): clean at every seed count tried (10, 30, 90) and
across 5 independent population draws** — relative error 2.59-8.43%, all within 1 SEM of the
reference. No evidence of a problem at the size actually used by the project.

**N=10,000: real, non-zero gap**, confirmed by 5 independent population draws (10 seeds each,
20.0-23.3%) and by extending one population from 30 to 90 seeds (17.34%→16.48%, gap growing
from 3.49 to 5.48 SEMs — stable magnitude, increasing certainty it's real, not noise).

**N=30,000: real but not yet converged** — extending 30→90 seeds moved the estimate itself
(7.53%→12.29%, 3.47→7.54 SEMs), unlike N=10,000 where the estimate held steady. The true
magnitude at this N is unresolved; that it is non-zero was already established (>3 SEMs at 30
seeds, before the instability was found).

**Ruled out as causes, each independently checked:** a bug in `build_population` (independently
re-derived, exact match); a bug in the array-based per-agent hazard rewrite (bit-exact match to
the old scalar code when every agent is given r=0.5); an unusual specific population draw at
N=10,000 (5 independent draws, same result); response_efficacy=0 being mishandled as "no seed"
(checked the literal source, no such branch exists); the hazard formula misbehaving at extreme
response_efficacy values (isolated test at 0.0001/0.9999, correct direction, no NaN/inf/negative
values); a pile-up of extreme agents at N=30,000 (1 agent above 0.999, 0 below 0.001).

**Working hypothesis, unconfirmed:** the DDE reference assumes one shared r for the whole S^B
compartment and has never been rebuilt for per-agent r; mixing many different r values is not
guaranteed to average to the same dynamics as one shared r. Confirming this would require
building a heterogeneous-r mean-field reference — separate, larger scope, not undertaken here.

**Decision:** since no arm in this project runs above N=3,000, and N=3,000 shows no problem,
this is recorded as a documented, accepted limitation of the N=10,000/30,000 stress test only —
not chased further, same treatment as the earlier flat-r gap (C20). Revisit only if a future
stage requires a validated arm 1 above N=3,000 (not currently planned).

**C23 — "Gozzi as-is" arm-1 baseline (step 1 of the supervisor's one-modification-at-a-time
plan): 28-day mean vs yesterday's-deaths signal, with Gozzi's 70% reporting and age-based IFR.
[Measured facts only; no decision taken.]** Planning-chat inputs (not re-decided): flat r=0.5
for every agent; detection 0.7 and per-agent f_D = IFR_10AGE[age_band] adopted; Weitz disease
parameters and 48 sub-steps kept; Gozzi's 14-day Δ NOT added (H with T_H=14 already supplies
the infection-to-death delay).

*Code.* `src/model.py`: `run()` and `run_cbf_behaviour()` accept `f_D` as a scalar (default
0.01) or a length-N per-agent array; `run_cbf_behaviour()` gains `detection_rate` (default 1.0)
and optional `truncate_by_age_band`. Agents perceive reported deaths; the recorded `deaths`
series is always the realised count. Tests: `tests/test_mortality_and_reporting.py` (defaults
bit-identical to the pre-change HEAD code, loaded via git; per-agent f_D mean 0.009718; signal
= window mean of 0.7 × realised; literal-cast mode; detection never changes realised deaths).

*How Gozzi applies 0.7 — from source.* `models/compartment_model_age_deaths.py` line 152
(default `deaths_delay="fixed"`; repo commit 7ddda64):
`deaths[:, (t-1)+int(Delta)] = (detection_rate * np.random.binomial(new_R_day, ifr)).astype(int)`.
It is a **multiplier on the count, not binomial thinning**, followed by an **integer cast per age
group per day**. (The `"gamma"` delay branch, lines 154–163, applies no detection at all.) At
Gozzi's city scale the cast is negligible; at N=3,000 a single death in a band becomes
floor(0.7)=0. [Decision, Max, this session] Main configs use the plain multiplier (no cast); the
literal cast was added as an extra measured config (2T) rather than assumed away.

*Setup.* `experiments/step1_gozzi_baseline.py`, `results/step1_gozzi_baseline.{json,log}`.
N=3,000 quota population (seed 0), r=0.5 flat, β_B=0.5, μ_B=0.01, γ_beh=1, 48 sub-steps, R0=3,
latent 2 d, infectious 6 d, T_H=14, 10 initial infected, 900 days, seeds 0–29 for every config.
Controls are `run_cbf_behaviour` with β_B=0 (identical to the no-behaviour model in
distribution, and same random-number pattern as the behavioural runs, so seeds pair). DDE
reference: C18's `ode_final_S`, now parameterised by `f_D` and `detection_rate` (detection
scales the signal inside γ_beh·D); age-based configs use f_D = 0.009718. DDE sanity check with
β_B=0 reproduced 0.05952 (0.0002% error); default arguments reproduce C18's 0.14643.

| config | window | detection | f_D | final S | peak I | peak S^B | peak daily deaths |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 0.7 | age | 0.18214 ± 0.00647 | 543.1 ± 14.1 | 918.6 ± 47.3 | 2.47 ± 0.10 |
| 2 | 28 | 0.7 | age | 0.14438 ± 0.00868 | 592.5 ± 16.6 | 567.2 ± 62.1 | 2.50 ± 0.11 |
| 3 | 28 | 1.0 | flat 0.01 | 0.13979 ± 0.00740 | 606.5 ± 13.3 | 534.0 ± 47.1 | 2.60 ± 0.10 |
| 2T | 28 | 0.7, per-band floor | age | 0.06533 ± 0.00178 | 676.5 ± 5.1 | 89.4 ± 13.9 | 2.70 ± 0.13 |
| ctrl A | — | — | age | 0.05850 ± 0.00104 | 679.2 ± 4.9 | — | 2.73 ± 0.14 |
| ctrl B | — | — | flat 0.01 | 0.05850 ± 0.00104 | 679.2 ± 4.9 | — | 2.73 ± 0.17 |

Mean ± SEM, n=30 for every cell. Peak I and peak S^B are agent counts. Controls A and B have
identical S and I trajectories because, with no behaviour, f_D only routes I-leavers to H or R
(both non-infectious), and the random draws are the same; only deaths differ (29.3 vs 28.0
total).

*Pass mark (a)* — paired difference from control (same seed), n=30:

| config | Δ peak I | Δ final S | (a) |
|---|---|---|---|
| 1 | −136.2 ± 12.8 (−10.61 SEM) | +0.1236 ± 0.0063 (+19.57 SEM) | pass |
| 2 | −86.8 ± 15.8 (−5.48 SEM) | +0.0859 ± 0.0086 (+10.00 SEM) | pass |
| 3 | −72.7 ± 13.4 (−5.43 SEM) | +0.0813 ± 0.0074 (+11.02 SEM) | pass |
| 2T | −2.7 ± 1.8 (−1.52 SEM) | +0.0068 ± 0.0019 (+3.68 SEM) | fail (peak I) |

*Pass mark (b)* — ABM mean final S vs the continuous-signal DDE, n=30:

| config | DDE | rel. error | gap | (b) ≤6% |
|---|---|---|---|---|
| 1 | 0.20675 | 11.90% | −3.80 SEM | fail |
| 2 | 0.12763 | 13.12% | +1.93 SEM | fail |
| 3 | 0.14643 | 4.54% | −0.90 SEM | pass |
| 2T | 0.12763 (not like-for-like) | 48.81% | −34.95 SEM | fail |

**[Fact] Config 2's (b) failure is within noise at 30 seeds.** At N=3,000, one SEM of final S
is ~6.8% of the reference — larger than the 6% band itself, so a 30-seed run cannot resolve
it. Supplementary run (`experiments/step1_supplement.py`, `results/step1_supplement.{json,log}`;
seeds 0–29 identical to the main run, extended to 0–89):

| config | n=30 rel. error (gap) | n=90 rel. error (gap) |
|---|---|---|
| 1 | 11.90% (−3.80 SEM) | **17.07% (−9.13 SEM)** |
| 2 | 13.12% (+1.93 SEM) | **1.52% (+0.47 SEM)** |
| 3 | 4.54% (−0.90 SEM) | 5.03% (−1.66 SEM) — identical to C19 |
| det 0.7 only, flat f_D | 3.48% (−0.76 SEM) | 4.25% (−1.56 SEM) |
| age f_D only, det 1.0 | 14.97% (+1.99 SEM) | 1.46% (+0.40 SEM) |

The one-at-a-time split shows the high 30-seed config-2 value came from seeds 0–29 running high
under age-based f_D, not from a reference mismatch: both single changes sit within the C18–C20
band at 90 seeds. **Config 1's gap is real and grows with seeds.**

*Other measured items.*
- Runs with any E or I agent at day 600: 0/30 in every config; at day 900: 0/30 in every config.
- **Config 3 vs C18: bit-identical on 30/30 seeds** (mean 0.13979 both; paired diff 0). At 90
  seeds it also reproduces C19 exactly (0.13906).
- Config 2 − config 3 (effect of 70% reporting + age-based f_D together), paired, n=30: final S
  +0.0046 ± 0.0095 (+0.48 SEM); peak I −14.1 ± 17.6 (−0.80 SEM). Not distinguishable from zero.
- Reported/realised deaths, pooled over 30 runs: 0.7000 (configs 1, 2); **0.0668 for 2T** — the
  literal per-band cast removes ~90% of the signal at N=3,000, and behaviour is nearly switched
  off (peak S^B 89 vs 567).
- Diagnostic DDE holding the signal fixed within each day (the ABM's own convention) instead of
  updating it every RK4 step: config 1 ref 0.20331 (rel. error 10.41%, −3.27 SEM), config 2
  0.12539, config 3 0.14368 (2.71%). The convention difference does not explain config 1's gap.
- Mean-field f_D: using f_D = 0.009718 is exact in expectation here, since with flat r the
  infection hazard does not depend on age. It would not be exact with per-agent r (C21/C22).

*Recorded predictions (planning chat, written before running) vs outcome.* Config 1: "passes
(a), fails (b) with relative error > 10%" — **as predicted** (11.90% at n=30, 17.07% at n=90).
Config 2: "passes both" — **(a) pass; (b) fail at the pre-registered n=30 (13.12%, +1.93 SEM)**,
but 1.52% (+0.47 SEM) at n=90.

**Not decided here:** whether yesterday's-deaths is dropped; whether the literal per-band cast
or the plain multiplier is the "as-is" baseline; whether pass mark (b)'s seed count should be
raised given its 30-seed resolution at N=3,000. No settled value was changed.

**C24 — Modification A: per-agent r vs flat r, on the C23-config-2 foundation. [Measured facts
only; no decision taken.]** `experiments/step2_personal_r.py` (+ `step2_common.py`),
`results/step2_personal_r.{json,log}`. Foundation (F): N=3,000 frozen quota population (seed 0),
real CBF, flat r=0.5, β_B=0.5, μ_B=0.01, γ_beh=1, window 28, detection 0.7 (A25), per-agent f_D
(A26), Weitz disease, 48 sub-steps, 10 initial infected, 900 days. PR changes only r:
r_i = 1 − response_efficacy_i (C21), from the same population (response_efficacy mean 0.4992 →
mean r_i 0.5008). Control A = β_B=0. Seeds 0–89 for every config. F and A are bit-identical to
C23's config 2 / Control A on seeds 0–29 (30/30 each).

| | F (flat r) | PR (per-agent r) | A (no behaviour) |
|---|---|---|---|
| final S | 0.12957 ± 0.00412 | 0.13969 ± 0.00506 | 0.05912 ± 0.00063 |
| peak I | 620.7 ± 7.7 | 618.1 ± 8.1 | 679.8 ± 2.6 |
| peak S^B | 463.6 ± 26.2 | 472.7 ± 26.2 | — |
| peak daily deaths | 2.50 ± 0.07 | 2.54 ± 0.07 | 2.69 ± 0.08 |

n=90 for every cell; runs with E or I agents at day 900: 0/90 in each config.

**Primary — paired difference PR − F (same seed), n=90:** final S **+0.01012 ± 0.00107
(+9.47 SEM)**; peak I **−2.63 ± 0.84 (−3.12 SEM)**; peak S^B +9.08 ± 1.48 (+6.13 SEM); peak daily
deaths +0.044 ± 0.027 (+1.65 SEM). **[Fact] Detectable by the stated criterion** (|diff| > 2 SEM
in both final S and peak I). In relative terms: final S +7.8% of F's value, peak I −0.4%.

**Pass mark (a), n=90:** PR vs A: peak I −61.7 ± 8.0 (−7.76 SEM), final S +0.0806 ± 0.0051
(+15.70 SEM) → pass. F vs A: −59.1 ± 7.5 (−7.90 SEM), +0.0704 ± 0.0042 (+16.78 SEM) → pass.

**Pass mark (b):** not applied to PR (the DDE assumes one shared r, C22). F, for continuity
under A27: n=30 13.12% / +1.93 SEM → INCONCLUSIVE; n=90 1.52% / +0.47 SEM → PASS (as C23).

**Recorded prediction (planning chat, written before running):** "PR has slightly higher final S
than F; whether the difference exceeds 2 SEM at N=3,000 is uncertain." **Outcome:** higher
final S, as predicted, and the difference exceeds 2 SEM (+9.47 SEM).

[Speculation, medium confidence] Mean r_i is essentially 0.5, so the shift comes from the
spread of r, not its mean: agents with low r_i (high response_efficacy) are both better
protected and, being uninfected longer, stay in S/S^B, so infection selectively depletes the
high-r agents — the same kind of heterogeneity effect C22 hypothesised for the N=10,000/30,000
gap. Not tested.

**C25 — Modification B: Gozzi disease parameters vs Weitz. Step 3a convergence check FAILED;
3b not run. [Measured facts only.]** Gozzi disease set, checked against source
(`models/constants.py`: `mu = 1/2.5` → infectious_period_days=2.5; `eps = 1/4` →
latent_period_days=4; `example.ipynb`: R0=2.5); transmission rate R0/infectious = 1.0/day.
T_H=14 and everything else unchanged. `experiments/step2_gozzi_disease.py`,
`results/step2_gozzi_disease.{json,log}`. The DDE reference (`ode_final_S`) now also takes the
disease parameters; defaults still reproduce C18 (0.14643) and C23 config 2 (0.12763).

Step 3a (behaviour off, N=100,000, 30 seeds, 48 sub-steps, 900 days; analytical final size
s = exp(−2.5(1−s)) = 0.10736):
- DDE with β_B=0: 0.10736 (0.0046% relative error) — passes.
- **ABM: mean final S 0.10624 ± 0.00040 (n=30), relative error 1.043%, gap −2.79 SEM — FAILS
  the < 1% tolerance.** Per instruction, 3b was not run.

For comparison, the same check under the Weitz set (C9, 48 sub-steps) gave 0.05% relative
error. [Speculation, medium confidence] The ABM sits below the target (more infection than the
continuous model), the same direction as the sub-step discretisation bias C9 measured. The
Gozzi set's rates are larger per step (infectious rate 0.4/day vs 0.167/day, transmission
1.0/day vs 0.5/day), so 48 sub-steps may no longer be enough for it. Not tested — e.g. a
96-sub-step run of the same check would confirm or rule this out. Not decided here.

**C25 addendum — Gozzi disease set at 96 sub-steps: convergence passes; Step 3b run. [Measured
facts only.]** `python experiments/step2_gozzi_disease.py --substeps 96`,
`results/step2_gozzi_disease_96sub.{json,log}`. Only the Gozzi-set configs (3a check, G, CG) use
96 sub-steps; the Weitz foundation F and its control A stay at 48 (main setup unchanged). The
sub-step counts differ because at 48 the Gozzi set failed the < 1% convergence check (above),
while 48 already converges for the Weitz set (C9).

*3a re-check* (behaviour off, N=100,000, same 30 seeds as C25, 96 sub-steps): ABM mean final S
**0.10701 ± 0.00035 (n=30) vs 0.10736 — relative error 0.329%, gap −1.02 SEM → PASS**
(48 sub-steps: 1.043%, −2.79 SEM). Recorded prediction ("passes, well under 1%"): as predicted.

*3b* (N=3,000, seeds 0–29 = C24's first 30; foundation otherwise unchanged; flat r=0.5):

| n=30 | Weitz F (48 sub-steps) | Weitz control A | Gozzi G (96) | Gozzi control CG (96) |
|---|---|---|---|---|
| final S | 0.1444 ± 0.0087 | 0.0585 ± 0.0010 | 0.1984 ± 0.0098 | 0.1038 ± 0.0019 |
| peak I | 592.5 ± 16.6 | 679.2 ± 4.9 | 253.9 ± 6.2 | 281.0 ± 3.5 |
| peak S^B | 567.2 ± 62.1 | — | 602.1 ± 40.2 | — |
| peak daily deaths | 2.50 ± 0.11 | 2.73 ± 0.14 | 2.47 ± 0.12 | 2.43 ± 0.13 |

Runs with E or I agents at day 900: 0/30 in every config.

Behavioural effect (paired vs own control, n=30):
- final S: Weitz +0.0859 ± 0.0086 (+10.00 SEM); Gozzi +0.0946 ± 0.0096 (+9.89 SEM).
- peak I: Weitz −86.8 ± 15.8 (−5.48 SEM, −12.8% of control); Gozzi −27.1 ± 5.1 (−5.34 SEM,
  −9.7% of control).

**Pass mark (a), G vs CG: PASS** (peak I −5.34 SEM, final S +9.89 SEM). Recorded prediction
("G passes (a)"): as predicted.
**Pass mark (b), G vs Gozzi-parameterised DDE (0.20318): relative error 2.37%, gap −0.49 SEM
(n=30) → PASS** under A27; no 90-seed re-run needed. (F at n=30 reads INCONCLUSIVE, 13.12%; at
n=90 it is PASS, 1.52% — C23/C24.)

Other measured facts: Gozzi peak prevalence is ~0.4× Weitz's (shorter infectious period, 2.5 vs
6 d). The N=3,000 no-behaviour final S sits below the analytical value for both sets (CG 0.1038
vs 0.10736, −3.3%; A 0.0585 vs 0.05952, −1.7%). [Speculation, medium confidence] A finite-N effect, since at
N=100,000 both converge; not separately tested.

**C26 — Gradation sweep over γ_beh at N=1,000 and N=3,000. [Measured facts only; no decision on
N or γ_beh.]** `experiments/step2_gradation.py`, `results/step2_gradation.{json,log}`.
Foundation (flat r=0.5 per A29; detection 0.7; per-agent f_D; Weitz disease; 48 sub-steps; 10
initial infected; 900 days). γ_beh ∈ {0.25, 0.5, 1, 2, 4} × Gozzi's sourced default — a
sensitivity sweep, not a calibration. Seeds 0–29 for every config; one no-behaviour control per N.

*Prerequisite code (committed):* `run_cbf_behaviour` now defaults to flat r=0.5, and the C21
mapping sits behind `experimental_r_from_response_efficacy`. C23 config 2 reproduces
bit-identically (30/30 seeds), as do C24's F and PR (90/90 each). The N=1,000 quota population
uses the Design Spec's largest-remainder method. On Gozzi's raw New York `pop_data_Nk.csv`
counts, the same method reproduces the published N=3,000 table exactly. At N=1,000 it gives
**[110, 112, 63, 80, 157, 126, 125, 111, 74, 42]** (same from the raw CSV or from the spec's
2-decimal shares; no near-ties), realised mean IFR **0.971836%** (N=3,000: 0.971791%).

| N | γ_beh | final S | peak I | peak S^B | adoption rate at peak signal (/day) | (a) | (b) |
|---|---|---|---|---|---|---|---|
| 1,000 | ctrl | 0.0554 ± 0.0020 | 233.7 ± 3.2 | — | — | | |
| 1,000 | 0.25 | 0.0650 ± 0.0032 | 229.8 ± 3.7 | 34.1 ± 5.2 | 0.0231 ± 0.0022 | pass | pass (5.28%) |
| 1,000 | 0.5 | 0.0733 ± 0.0043 | 229.0 ± 4.1 | 57.6 ± 9.8 | 0.0443 ± 0.0041 | **fail** (peak I −1.92 SEM) | pass (4.19%) |
| 1,000 | 1 | 0.0857 ± 0.0061 | 225.1 ± 5.0 | 85.4 ± 15.9 | 0.0837 ± 0.0071 | pass | pass (4.73%) |
| 1,000 | 2 | 0.1030 ± 0.0086 | 219.6 ± 6.3 | 122.3 ± 23.0 | 0.1487 ± 0.0105 | pass | inconcl. → pass at n=90 (2.85%) |
| 1,000 | 4 | 0.1277 ± 0.0105 | 215.0 ± 6.7 | 169.5 ± 28.2 | 0.2479 ± 0.0122 | pass | inconcl. → pass at n=90 (1.22%) |
| 3,000 | ctrl | 0.0585 ± 0.0010 | 679.2 ± 4.9 | — | — | | |
| 3,000 | 0.25 | 0.0888 ± 0.0030 | 655.6 ± 7.3 | 227.5 ± 15.5 | 0.0564 ± 0.0022 | pass | inconcl. → pass at n=90 (0.92%) |
| 3,000 | 0.5 | 0.1078 ± 0.0046 | 634.0 ± 10.4 | 347.6 ± 31.6 | 0.1037 ± 0.0038 | pass | inconcl. → pass at n=90 (0.18%) |
| 3,000 | 1 | 0.1444 ± 0.0087 | 592.5 ± 16.6 | 567.2 ± 62.1 | 0.1761 ± 0.0054 | pass | inconcl. → pass at n=90 (1.52%) |
| 3,000 | 2 | 0.1903 ± 0.0130 | 538.3 ± 24.6 | 893.3 ± 98.9 | 0.2761 ± 0.0091 | pass | **FAIL** (16.36%, +2.06 SEM, n=30) |
| 3,000 | 4 | 0.2277 ± 0.0159 | 478.0 ± 30.1 | 1227.4 ± 126.8 | 0.3817 ± 0.0101 | pass | inconcl. → pass at n=90 (4.56%) |

n=30 per cell (the n=90 re-runs affect only the (b) column). Runs with E or I agents at day 900:
0/30 everywhere. Adoption rate = β_B(1 − exp(−γ_beh·D_max)), with D_max the run's maximum
28-day reported-death signal; β_B cap = 0.5/day.

**Gradation (paired adjacent steps in final S, n=30):**
- N=1,000: +5.08, +4.18, +6.18, +6.76 SEM; monotonic → **GRADED** (4/4 steps significant).
- N=3,000: +9.08, +8.37, +9.36, +9.70 SEM; monotonic → **GRADED** (4/4).
- Peak I steps at N=3,000: −4.37, −5.44, −5.57, −8.15 SEM. At N=1,000: −0.83, −2.70, −2.69,
  −2.17 SEM.

**[Fact] The peak death signal scales with N** (raw counts, C13): D_max ≈ 0.19 at N=1,000 vs
0.39–0.48 at N=3,000. So the same γ_beh gives a weaker response at N=1,000: the S1
final-S effect is +0.030 there vs +0.086 at N=3,000.

**Recorded prediction (planning chat):** "steps below γ_beh=1 significant, steps above 1 small
(adoption already near the β_B cap); GRADED at N=3,000." **Outcome:** GRADED at N=3,000, as
predicted. **But steps above 1 are not small** (+9.36, +9.70 SEM; peak-I steps grow), and
adoption at the peak signal is not near the cap: 0.38 of 0.5 at γ_beh=4, 0.18 at γ_beh=1.

*Diagnostic outside the A27 rule (verdict unchanged):*
`results/step2_fail_diagnostic_90.log`. N=3,000 γ_beh=2 extended to seeds 0–89 gives 0.16460
± 0.00645 vs DDE 0.16355: 0.64%, +0.16 SEM. Of the five distinct N=3,000 behavioural points re-run or
diagnosed at 90 seeds (γ_beh 0.25, 0.5, 1, 2, 4; S1 is the γ_beh=1 point), all five moved
closer to the DDE, and all five 30-seed means sat above their 90-seed means. These are not independent observations: common random numbers make
the configs correlated across seeds.

**C27 — Scenario separation S1/S2/S3 with the real CBF arm 1, N=1,000 and N=3,000 (closes the
measurement asked for in E4). [Measured facts only; no decision on N or scenarios.]**
`experiments/step2_scenarios.py`, `results/step2_scenarios.{json,log}`. Scenario_Spec §3:
S1 R0=3/T_H=14, S2 R0=2/T_H=14, S3 R0=3/T_H=28. Each has behaviour (foundation, γ_beh=1) and
its own no-behaviour control. Seeds 0–29. Run length is 900 days (foundation), not the spec's
600. S1 is the same configuration as C26's γ_beh=1 point, and the numbers match.

| N | scen. | final S beh / ctrl | peak I beh / ctrl | peak day beh / ctrl | peak S^B | effect final S | effect peak I | (a) | (b) |
|---|---|---|---|---|---|---|---|---|---|
| 1,000 | S1 | 0.0857 / 0.0554 | 225.1 / 233.7 | 27.3 / 27.2 | 85.4 | +0.0304 ± 0.0055 (+5.49) | −8.6 ± 3.7 (−2.33) | pass | pass (4.73%) |
| 1,000 | S2 | 0.2720 / 0.1969 | 123.2 / 134.2 | 40.3 / 40.2 | 217.8 | +0.0751 ± 0.0111 (+6.79) | −11.0 ± 3.5 (−3.13) | pass | **FAIL** (9.01%, −2.11 SEM, n=30) |
| 1,000 | S3 | 0.0757 / 0.0554 | 227.6 / 233.7 | 27.2 / 27.2 | 74.2 | +0.0203 ± 0.0059 (+3.47) | −6.2 ± 3.5 (−1.75) | **fail** (peak I) | pass (5.12%) |
| 3,000 | S1 | 0.1444 / 0.0585 | 592.5 / 679.2 | 32.4 / 32.2 | 567.2 | +0.0859 ± 0.0086 (+10.00) | −86.8 ± 15.8 (−5.48) | pass | inconcl. → pass at n=90 (1.52%) |
| 3,000 | S2 | 0.4075 / 0.2045 | 268.8 / 352.0 | 50.7 / 52.6 | 1217.8 | +0.2029 ± 0.0169 (+12.03) | −83.1 ± 13.6 (−6.12) | pass | pass (1.59%) |
| 3,000 | S3 | 0.1094 / 0.0585 | 631.7 / 679.2 | 31.7 / 32.2 | 380.1 | +0.0509 ± 0.0066 (+7.74) | −47.5 ± 11.2 (−4.23) | pass | pass (1.88%) |

n=30 for every statistic. Effects are paired differences from the scenario's own control (in
SEMs). Runs with E or I agents at day 900: 0/30 everywhere.

**Separation (difference of behavioural effects vs S1, per seed, n=30):**
- N=1,000: S2 final S +0.0447 ± 0.0082 (+5.43 SEM), peak I −2.4 ± 2.9 (−0.81); S3 final S
  −0.0100 ± 0.0026 (−3.91 SEM), peak I +2.5 ± 1.3 (+1.87). Both separate on final S → **PASS**.
- N=3,000: S2 final S +0.1171 ± 0.0129 (+9.09 SEM), peak I +3.6 ± 9.8 (+0.37); S3 final S
  −0.0350 ± 0.0060 (−5.82 SEM), peak I +39.3 ± 9.9 (+3.96 SEM). Both separate → **PASS**.

**[Fact] S1 and S3 controls are identical in infections on the same seeds** (final S, peak I,
peak day, total incidence identical on 30/30 seeds at both N). Only deaths move: peak daily
deaths S3 − S1 = −0.20 ± 0.11 (N=1,000), −0.30 ± 0.16 (N=3,000).

**Recorded predictions (planning chat) vs outcome:**
- "S3 has a higher peak I than S1 (later reaction)" — N=3,000: yes (631.7 vs 592.5; the effect
  differs by +39.3, +3.96 SEM). N=1,000: 227.6 vs 225.1, the effect difference not significant
  (+1.87 SEM).
- "S2 has a smaller behavioural effect than S1 (weaker death signal)" — **not as predicted.**
  S2's final-S effect is larger (N=3,000: +0.203 vs +0.086; N=1,000: +0.075 vs +0.030). Its
  absolute peak-I effect is not distinguishable from S1's (−83.1 vs −86.8, +0.37 SEM). As a
  fraction of its own control's peak, the reduction is larger in S2 (−23.6% vs −12.8%).
- "Both separate at N=3,000" — as predicted.

*Diagnostic outside the A27 rule (verdict unchanged):* N=1,000 S2 extended to seeds 0–89 gives
0.28934 ± 0.00735 vs DDE 0.29894: 3.21%, −1.31 SEM (`results/step2_fail_diagnostic_90.log`).

**N=1,000 vs N=3,000 on the four criteria (planning chat's decision rule; not applied here):**

| criterion | N=1,000 | N=3,000 |
|---|---|---|
| (a), all 8 behavioural configs | **2 fail**: γ_beh=0.5 (peak I −1.92 SEM), S3 (peak I −1.75 SEM) | all pass |
| (b), A27 rule | **1 FAIL**: S2 (9.01%, −2.11 SEM); passes at n=90 in the diagnostic | **1 FAIL**: γ_beh=2 (16.36%, +2.06 SEM); passes at n=90 in the diagnostic |
| GRADED | GRADED (4/4) | GRADED (4/4) |
| SEPARATION | PASS (on final S only) | PASS |

Not decided here: N, γ_beh, scenario set, or whether A27 should change given the two
borderline n=30 FAILs.

**C28 — Re-scoring under the revised pass mark (b) (A31), and the day-600 check at N=3,000 (A32).
[Measured facts only.]** `experiments/step2_rescore_day600.py`,
`results/step2_rescore_day600.{json,log}`. Old verdicts are kept visible below. **A31 was
adopted after the C26/C27 pattern was observed** (see A31).

*Re-scoring.* Existing 30-/90-seed results reused. The only new 90-seed run the revised rule
required was C23 config 2T (seeds 30–89 added; seeds 0–29 bit-identical to C23, 30/30). "A27"
is the superseded rule (FAIL if > 6% and > 2 SEM at n=30; INCONCLUSIVE → 90 seeds); "as
recorded" is the verdict in the original entry where that differed (C23 predates A27).

| config | n=30: rel. err, gap | n=90: rel. err, gap | as recorded | A27 | **A31** |
|---|---|---|---|---|---|
| C23 config 1 (window 1) | 11.90%, −3.80 | 17.07%, −9.13 | FAIL | FAIL | **FAIL** |
| C23 config 2 (= C24 F = C26 N3000 γ1 = C27 N3000 S1) | 13.12%, +1.93 | 1.52%, +0.47 | FAIL (C23, pre-A27) | INCONCL. → PASS | **PASS** |
| C23 config 3 (C18 setup) | 4.54%, −0.90 | 5.03%, −1.66 (C19) | PASS | PASS | **PASS** |
| C23 config 2T (literal truncation; DDE not like-for-like) | 48.81%, −34.95 | **47.62%, −45.04** (new) | FAIL | FAIL | **FAIL** |
| C23 suppl. det 0.7 only, flat f_D | 3.48%, −0.76 | 4.25%, −1.56 | — | PASS | **PASS** |
| C23 suppl. age f_D only, det 1.0 | 14.97%, +1.99 | 1.46%, +0.40 | — | INCONCL. → PASS | **PASS** |
| C25 G, Gozzi disease, 48 sub-steps | not run (3a failed) | — | — | — | — |
| C25 add. G, Gozzi disease, 96 sub-steps | 2.37%, −0.49 | — | PASS | PASS | **PASS** |
| C26 N1000 γ0.25 | 5.28%, −1.13 | — | PASS | PASS | **PASS** |
| C26 N1000 γ0.5 | 4.19%, −0.74 | — | PASS | PASS | **PASS** |
| C26 N1000 γ1 (= C27 N1000 S1) | 4.73%, −0.69 | — | PASS | PASS | **PASS** |
| C26 N1000 γ2 | 7.30%, −0.95 | 2.85%, +0.61 | INCONCL. → PASS | INCONCL. → PASS | **PASS** |
| C26 N1000 γ4 | 9.66%, −1.30 | 1.22%, −0.26 | INCONCL. → PASS | INCONCL. → PASS | **PASS** |
| C26 N3000 γ0.25 | 6.20%, +1.72 | 0.92%, +0.53 | INCONCL. → PASS | INCONCL. → PASS | **PASS** |
| C26 N3000 γ0.5 | 6.45%, +1.42 | 0.18%, +0.08 | INCONCL. → PASS | INCONCL. → PASS | **PASS** |
| C26 N3000 γ2 | 16.36%, +2.06 | 0.64%, +0.16 (C26 diagnostic) | FAIL | FAIL | **PASS ← changed** |
| C26 N3000 γ4 | 9.52%, +1.24 | 4.56%, −1.16 | INCONCL. → PASS | INCONCL. → PASS | **PASS** |
| C27 N1000 S2 | 9.01%, −2.11 | 3.21%, −1.31 (C27 diagnostic) | FAIL | FAIL | **PASS ← changed** |
| C27 N1000 S3 | 5.12%, −0.63 | — | PASS | PASS | **PASS** |
| C27 N3000 S2 | 1.59%, +0.37 | — | PASS | PASS | **PASS** |
| C27 N3000 S3 | 1.88%, +0.30 | — | PASS | PASS | **PASS** |

Gaps in SEMs. Not scored: C24 PR ((b) does not apply, C22/C24). C25 addendum's F is C23
config 2.

**Recorded prediction (planning chat):** "only C26 N=3,000 γ_beh=2 and C27 N=1,000 S2 change
(FAIL → PASS); nothing else changes." **Outcome: as predicted** against A27. Against the original
C23 wording, C23 config 2 also reads PASS now, but that change already happened under A27.
**Remaining (b) FAILs under A31: C23 config 1 (one-day signal; rejected in A24) and C23
config 2T (literal truncation; rejected in A25).**

*Day-600 check, N=3,000, seeds 0–29, re-run at days=900* (final S and peak I bit-identical to the
stored C26/C27 runs on 30/30 seeds for every config):

| config | runs with E+I > 0 at day 600 | latest day E+I > 0 (all runs) | median last active day |
|---|---|---|---|
| control (C26; = C27 S1 control) | 0/30 | 126 | 93 |
| γ_beh 0.25 | 0/30 | 126 | 91 |
| γ_beh 0.5 | 0/30 | 126 | 91 |
| γ_beh 1 (= C27 S1) | 0/30 | 131 | 92 |
| γ_beh 2 | 0/30 | 213 | 99 |
| γ_beh 4 | 0/30 | 235 | 109 |
| C27 S2 behaviour | 0/30 | **401** | 132 |
| C27 S2 control | 0/30 | 173 | 136 |
| C27 S3 behaviour | 0/30 | 126 | 91 |
| C27 S3 control | 0/30 | 126 | 93 |

"Day d" = the end-of-day state at index d−1 (C23 convention).

**Recorded prediction:** "0 runs still infected at day 600 everywhere; S3 and γ_beh=0.25 the most
likely exceptions." **Outcome: 0/30 everywhere, as predicted.** The longest tails are not S3 or
γ_beh=0.25 (both 126, the same as the control). They are S2 with behaviour (401) and the strongest
γ_beh points (γ=4: 235; γ=2: 213). The latest activity anywhere is 199 days before day 600.
This check covers E+I only; deaths after day 600 were not counted directly. Agents already in H
can still die after E+I reaches 0, with exponential H exits (mean 14 d; 28 d in S3). Computed
bound, not measured: an agent entering H at the latest active day is still in H at day 600 with
probability exp(−199/14) ≈ 6.7×10⁻⁷ (S2, day 401). For S3 (day 126, T_H=28) it is
exp(−474/28) ≈ 4.4×10⁻⁸.

**C29 — Step 3 Phase 1: candidate shape metrics validated on KNOWN cases only (no arm scored).
[Measured facts only; the final metric is not chosen here.]** `experiments/step3_shape_metrics.py`;
outputs in `results/step3/` (`sim_series.npz`, `stage1.{json,log}`, `stage2.{json,log}`, figures
`K1_ode.png`, `K2_abm_N100000.png`, `K3_abm_N3000.png`). Staged run, as instructed: stage 1 scored
P1–P3 at default settings for every metric; stage 2 ran P4 only for metric/kind pairs passing
P1–P3. A metric failing P1–P3 fails regardless of P4. Criteria P1–P4 were fixed by the planning
chat before running and are unchanged.

*Known cases (600 days; daily incidence, i.e. new infections per day, is the primary series; seeds
0–29 everywhere):*
- **K1, Weitz model B ODE.** Implemented from Weitz's own code (`seirdelay_plat.m`,
  jsweitz/covid19-git-plateaus): β=0.5, latent 2 d, infectious 6 d, T_H=14, f_D=0.01, initial
  E=1/N with N=10⁷. Daily incidence = S(t)−S(t+1). (a) no behaviour; (b) g = 1/(1+(δ/δ_c)^k),
  δ = γ_H·H, Nδ_c = 50, **k = 2**. k is sourced from Weitz's model-B scripts
  `figseir_Hdel_k2.m` and `figseir_Hlong_k2D.m` (`pars.awareness = 2`, `Dcrit = 0.5e-5`),
  not from a PNAS figure number. That repo's model-A script `figseir_baseplat_k2_D.m` sweeps
  k ∈ {1, 2, 4}, and `figseir_phase2.m` uses k = 1.
- **K2, Weitz-rule ABM, N=100,000.** `run_weitz_behaviour` (continuous-q, δ_c = 0.5, k = 2;
  the C11/Test 2 configuration) and its control `run()` on the same seeds.
- **K3, no-behaviour ABM, N=3,000.** `run()` with per-agent f_D (A26), 48 sub-steps.

*Metrics, as sourced or as instructed (plateau direction in brackets):*
- **M1** EpidemicKabu 0.2.7 (pip; Ruiz G. & Ruales B.): number of waves = cut points + 1. The
  library pipeline is called exactly as `waves.run()` minus its CSV/plot output. Kernel 18 is the
  library's only built-in value; `fbi` = 0 (signature default). [more waves — the direction is
  an operationalisation agreed with Max, not sourced]
- **M2** Hoen et al. 2015 (JMIR 17:e169) two-peak metric, Multimedia Appendix eq. S1:
  TP = max over i<j of √((sᵢ−vᵢⱼ)(sⱼ−vᵢⱼ)), vᵢⱼ = min over i≤k≤j of sₖ. Applied to per-capita
  incidence; no tunables. [higher]
- **M3** T10–90 duration. [longer]
- **M4** peak-to-mean ratio over the T10–90 window. [lower]
- **SA** symmetry coefficient as implemented in `experiments/metrics.py` (`sym_pt`: centred
  7-day moving average; cutoff·peak / value at t_P+Δt). Verified identical to `metrics.py` on
  10/10 test runs. [lower]
- **SB** symmetry coefficient per Weitz's R code (`deaths/national_deaths_metric.R`: zero days
  dropped, `loess(log y ~ day)` with R defaults span 0.75 / degree 2, D_l/D_r at the 10%
  cutoff). **An approximation:** R is not installed, so this is a direct tricube local-quadratic
  fit rather than R's default kd-tree interpolation surface, on a 0.1-day grid rather than
  0.01. [lower]
- **M5** averaged curve: runs aligned at the first day cumulative incidence ≥ 1% of N, per-capita
  mean over the common window, then M3/M4/SA/SB on it, with a 1,000-resample bootstrap over runs
  (seed 20261004, 95% percentile interval).

**Stage 1, default settings** (n defined / 30 for every per-run statistic; paired = K2 behaviour −
K2 control, same seed):

| metric | P1: K1 ODE ctrl → beh | P2: K2 per-run (n beh/ctrl; paired diff) | P2: K2 averaged (95% CIs) | P3: K3 per-run mean / averaged | K3 SD ÷ K1 gap | P1–P3 |
|---|---|---|---|---|---|---|
| M1 waves | 1 → 4 ✓ | 30/30; 1.00 → 8.57, +7.57 ± 0.14 (+53.6 SEM) ✓ | — | 1.00 (all 30 runs = 1) ✓ | 0.00 | **pass** |
| M2 TP | 5.6×10⁻¹⁰ → 9.8×10⁻⁴ ✓ | 30/30; +2.1×10⁻⁴ ± 1.3×10⁻⁴ (+1.58 SEM) ✗ | — | 0.0122 — closer to beh ✗ | 2.27 | fail |
| M3 T10–90 | 23 → 461 d ✓ | 30/30; 23.5 → 483.5, +460 ± 4.4 (+103.8 SEM) ✓ | beh 477 [465, 487] vs ctrl 23 [22, 23] ✓ | 23.2 / 23 ✓ | 0.002 | **pass (both)** |
| M4 peak/mean | 1.435 → 3.822 ✗ (wrong direction) | 30/30; +4.22 ± 0.33 (+12.8 SEM, wrong direction) ✗ | beh 4.02 [3.45, 4.70] vs ctrl 1.43 [1.40, 1.44], wrong direction ✗ | 1.551 / 1.437 ✓ | 0.03 | fail |
| SA sym (metrics.py) | 0.841 → 0.432 ✓ | **29**/30 ✗; −0.217 ± 0.088 (−2.47 SEM) | beh undefined (0/1,000 bootstrap curves) ✗ | 0.939 / 0.918 ✓ | 0.67 | fail |
| SB sym (Weitz LOESS) | 1.321 → 0.147 ✓ | **0**/30 behaviour runs defined ✗ | beh and ctrl undefined (0/1,000 each) ✗ | 1.007 ✓ / K3 0.884 (closer to ctrl) but K2-ctrl averaged undefined ✗ | 0.11 | fail |

**Stage 2, P4** (only M1 per-run and M3 per-run / averaged qualified; verdicts at every variant
equal the default's):
- **M1, kernel 9 / 36:** ODE 1 → 4 / 1 → 2; paired +9.87 (+39.1 SEM) / +4.67 (+38.7 SEM);
  K3 mean 1.067 / 1.000. All of P1–P3 hold → **P4 pass**.
- **M3, 5–95 / 20–80, per-run:** ODE 32 → 503 / 15 → 339; paired +501 (+196.7 SEM) /
  +345 (+67.2 SEM); K3 31.2 / 14.2 → **P4 pass**.
- **M3 averaged, 5–95 / 20–80 / alignment 0.5% / 2%:** beh vs ctrl CIs [525, 535] vs [31, 31];
  [339, 364] vs [14, 15]; [472, 491] vs [23, 23]; [446, 468] vs [23, 23]. K3 averaged
  31 / 14 / 24 / 23 → **P4 pass**.

**PASS list: M1 (EpidemicKabu wave count, per-run); M3 (T10–90, per-run); M3 on the averaged
curve (M5).** **FAIL list:** M2 (P2, P3); M4 per-run and averaged (P1, P2 — wrong direction);
SA per-run (P2) and averaged (P2); SB per-run (P2) and averaged (P2, P3).

**Recorded predictions (planning chat) vs outcome:**
- "M3 passes all": as predicted.
- "M4 passes all": **not as predicted.** It fails P1 on the ODE itself: the plateau's
  peak-to-mean ratio is *higher* (3.82 vs 1.44), because the plateau's T10–90 window is long
  and low relative to its early peak.
- "Per-run symmetry fails P2 (< 30/30 or wrong direction)": as predicted, for both versions
  (SA 29/30; SB 0/30).
- "M5 symmetry on the averaged curve may pass": **did not.** The averaged K2 behaviour curve has
  no pre-peak 10% crossing: by the time 1% has been infected, incidence is already at 82% of
  the averaged peak, which comes 5 days later. The same holds at 0.5% and 2% alignment (day 0
  at 50% and 100% of peak). This is structural for this behaviour case, not noise.
- "M1 uncertain": passes.

**Caveats, measured:**
- **The behaviour cases are not finished at day 600.** All 30/30 K2 behaviour runs are still
  infecting at day 600 (mean 48 per day over days 571–600, vs a mean peak of 347). Cumulative
  incidence by day 600 is 0.370 (K2) and 0.339 (K1 ODE). The ODE reaches 0.678 by day 2,000,
  where its T10–90 would be 1,249 d. So on K1(b)/K2, M3 partly measures the 600-day window, not
  the epidemic's full duration. All K2 control and K3 runs have ended (0/30 active in the last
  30 days). (C28: no arm-1 run at N=3,000 was active after day 401.)
- **M1 on K2 behaviour counts 8.6 waves vs the ODE's 4.** The extra waves come from stochastic
  wiggles on a long low plateau at N=100,000. P3 tests only the no-behaviour side for fake
  plateaus; it does not test over-counting on a genuine plateau.
- **SA and SB disagree on the no-behaviour ODE** (0.841 vs 1.321). The symmetry coefficient is
  sensitive to its smoothing method; see D14.
- Simulation wall time was 6.8 min (90 runs).

**C30 — Arm 1 scored on the frozen shape-metric list (A33–A35). [Measured facts only; no
decision on which metric "wins" or what the score means for the project.]**
`experiments/step3_score_arm1.py`; outputs `results/step3/arm1_scores.{json,log}`, figures
`arm1_S1.png`, `arm1_S2.png`, `arm1_S3.png`, `arm1_stretch_summary.png`. Foundation arm 1, N=3,000,
**days=600**, seeds 0–29: (a) S1/S2/S3 with own controls (C27); (b) S1 at γ_beh 0.25–4 sharing
the S1 control (C26). S1 = γ_beh 1 (one configuration, run once). No daily series had been
cached by C26/C27, so all 10 configs were re-run with series kept. **Final S and peak I are
bit-identical to the stored C26/C27 runs on 30/30 seeds for all 10 configs.** M3 = T10–90 on
daily incidence; stretch = arm M3 ÷ own-control M3 (A34). Bootstrap: 1,000 paired resamples of
seeds (seed 20261005).

**Truncation (A35): every config valid.** 0/30 runs with E+I > 0 at day 600, for all 7 arm
configs and all 3 controls.

| config | M3 arm / control (d, mean ± SEM) | paired Δ M3 (d) | stretch, ratio of means [95% CI] | stretch, mean per-seed ratio | averaged-curve M3 arm / ctrl [95% CI] | M1 waves arm / ctrl; paired | peak I reduction | final S increase |
|---|---|---|---|---|---|---|---|---|
| S1 (= γ 1) | 24.93 ± 0.85 / 23.10 ± 0.20 | +1.83 ± 0.83 (+2.21 SEM) | ×1.079 [1.018, 1.158] | ×1.080 ± 0.036 | 26 [24, 27] / 23 [22, 23] | 1.00 / 1.03; −0.03 (−1.00 SEM) | 12.8% (−5.48 SEM) | +0.0859 (+10.00 SEM) |
| S2 | 53.23 ± 9.13 / 42.97 ± 0.63 | +10.27 ± 9.23 (+1.11 SEM) | ×1.239 [0.962, 1.704] | ×1.257 ± 0.230 | 45 [41, 54] / 44 [42, 45] | 1.20 / 1.03; +0.17 (+1.54 SEM) | 23.6% (−6.12 SEM) | +0.2029 (+12.03 SEM) |
| S3 | 23.57 ± 0.45 / 23.10 ± 0.20 | +0.47 ± 0.42 (+1.11 SEM) | ×1.020 [0.987, 1.057] | ×1.021 ± 0.018 | 23 [22, 25] / 23 [22, 23] | 1.00 / 1.03; −0.03 (−1.00 SEM) | 7.0% (−4.23 SEM) | +0.0509 (+7.74 SEM) |
| γ 0.25 | 23.23 ± 0.29 / 23.10 ± 0.20 | +0.13 ± 0.21 (+0.63 SEM) | ×1.006 [0.989, 1.024] | ×1.006 ± 0.009 | 23 [22, 24] / 23 [22, 23] | 1.00 / 1.03; −0.03 (−1.00 SEM) | 3.5% (−5.20 SEM) | +0.0303 (+11.23 SEM) |
| γ 0.5 | 23.67 ± 0.45 / 23.10 ± 0.20 | +0.57 ± 0.42 (+1.34 SEM) | ×1.025 [0.993, 1.063] | ×1.025 ± 0.018 | 23 [23, 25] / 23 [22, 23] | 1.00 / 1.03; −0.03 (−1.00 SEM) | 6.7% (−5.16 SEM) | +0.0493 (+11.05 SEM) |
| γ 1 (= S1) | as S1 | | | | | | | |
| γ 2 | 28.53 ± 1.72 / 23.10 ± 0.20 | +5.43 ± 1.69 (+3.22 SEM) | ×1.235 [1.103, 1.393] | ×1.234 ± 0.072 | 30 [26, 34] / 23 [22, 23] | 1.03 / 1.03; 0.00 | 20.7% (−5.88 SEM) | +0.1318 (+10.25 SEM) |
| γ 4 | 34.17 ± 3.09 / 23.10 ± 0.20 | +11.07 ± 3.05 (+3.63 SEM) | ×1.479 [1.256, 1.753] | ×1.474 ± 0.129 | 38 [29, 50] / 23 [22, 23] | 1.03 / 1.03; 0.00 | 29.6% (−6.77 SEM) | +0.1692 (+10.72 SEM) |

n = 30/30 defined for every statistic (M3, M1, averaged curve: all runs used). Reference
marker (A34): Weitz plateau stretch ≥ ×20 (K1 ODE 461/23 = ×20.0; K2 averaged 477/23 = ×20.7;
both truncated at 600 d, C29). All arm-1 stretch factors are between ×1.006 and ×1.48.

**[Fact] S2's stretch is driven by a few runs, not a shift of the whole distribution.**
- Per-run S2 M3: median 41 d (control median 42 d). Top five: 47, 65, 79, 83, **311** d
  (control maximum 52 d).
- 4/30 runs are stretched > ×1.5. **The median per-seed ratio is ×0.964.**
- M1 counts 2–3 waves on 4/30 S2 runs, including the 311-day run (3 waves).
- The averaged S2 curve is lower but not wider (45 vs 44 d) — see `arm1_S2.png`.
- So S2 is "longer + separate waves" on a few seeds, in A34's terms, while the bulk of runs is
  lower but not longer.
- γ 4 also has a tail: median 26 d, maximum 91 d.

**Agreement M3 vs M1:**
- Spearman across 210 arm runs (7 distinct configs × 30; S1 = γ 1 counted once): **ρ = 0.268**
  (p = 8×10⁻⁵).
- Config order by mean M3: γ0.25 < S3 < γ0.5 < S1 < γ2 < γ4 < S2.
- **Not the same order** by mean M1, but M1's ordering is mostly ties: S1, S3, γ0.25 and γ0.5
  are all 1.00 waves, γ2 and γ4 are both 1.03, and only S2 (1.20) stands apart. So the "order"
  among tied configs is arbitrary. Spearman over the 7 config means: 0.896 (with ties).
- M1 is near-constant: 1 wave on 204/210 arm runs.

**Recorded predictions (planning chat) vs outcome:**
- "S1 stretch clearly > ×1 and far below ×20 (rough guess ×1.5–3, low confidence)": > ×1
  (CI [1.018, 1.158] excludes 1) and far below ×20, as predicted. **Below the guessed range:
  ×1.08.**
- "S2 the largest stretch of S1/S2/S3, S3 the smallest": **point estimates as predicted**
  (×1.24 > ×1.08 > ×1.02). But S2's CI includes ×1 [0.96, 1.70] and overlaps S1's, its median
  per-seed ratio is below 1, and S3's CI also includes ×1.
- "Stretch rises monotonically with γ_beh": **as predicted in point estimates** (×1.006, 1.025,
  1.079, 1.235, 1.479). The adjacent CIs overlap below γ=1, and the CIs at γ 0.25 and 0.5
  include ×1.
- "M1 and M3 strongly correlated (Spearman > 0.7)": **not as predicted** across runs (ρ = 0.268).
  The cause is M1's near-zero variance (1 wave on 204/210 runs).

Not decided here: which metric "wins", or what arm 1's score means for the project.

**C31 — Step 4: shared-world checks (A37–A45). PRE-REGISTRATION, written before any timing or
check run; amended 10 Oct 2026 before running (see "Amendments" below).** Code: `src/shared_world.py` (`run_shared_world`, `CBFArm1`, `AlwaysNormal`,
`ForcedPrecautions`, `ForcedStayHomeFraction`), `experiments/step4_shared_world_checks.py`, output
`results/step4/checks.{json,log}`. Prior evidence, stated so it is not mistaken for a prediction:
`tests/test_shared_world.py` already passed bit-identity on small cases before this entry was
written (AlwaysNormal vs `run()`, N=2,000, 3 seeds × 200 days; CBFArm1 vs `run_cbf_behaviour`,
N=3,000, 2 seeds × 150 days).

*Check 1 — no behaviour.* AlwaysNormal vs `run()`, Test 1's setup (N=100,000, seeds 0–29, 900 d,
R₀=3, f_D=0.01). **Pass** = bit-identical daily S, prevalence, incidence, deaths on 30/30 seeds
(fallback: mean final S within 1 SEM, with an explanation). **Prediction (Max):** identical.

*Check 2 — known-answer physics.* N=100,000, seeds 0–29, 900 d (A32's mean-field convention),
f_D=0.01. ODE = Weitz model B (Test 1's equations) with the ABM's own initial condition,
I(0)=10/N (Test 1's I(0)=10⁻⁶ also reported; it matters only for (c), see D15). **Pass** = mean
final S within 1% relative error of the reference (Test 1's tolerance).
- (a) S1, every never_ill agent in precautions from day 0 → ODE β×0.5: **0.41708**.
- (b) S1, a fixed random 50% of never_ill agents (49,995 of 99,990) stay home all run →
  **reference corrected (D15): ODE with that fraction held non-infectable, 0.70840.** The
  originally stated reference, ODE β×0.5 (0.41708), is also reported; it is predicted to FAIL by
  ~70% because the two are not equivalent in final size (D15).
- (c) S2, as (a) → ODE β×0.5 (R_eff = 1.0, critical): **0.99062**. ~~Pass = final S within 1%~~
  **→ REPORT-ONLY, no pass/fail (amended 10 Oct 2026, BEFORE running; planning chat):** the
  case is critical and its attack rate is ~0.9%, so a 1% relative tolerance on final S is
  meaningless. Final S and attack-rate relative error are reported.
- N=3,000 ceiling, (a) S1 and (c) S2 vs own AlwaysNormal control, 600 d, foundation population
  (per-agent f_D), 30 seeds: stretch (ratio of means [95% CI], median per-seed ratio, share
  > ×1.5, A36), peak reduction, final S, M1 waves, runs finished by day 600 (A35).
- **Predictions (Max):** (a) and (b) pass; (a) at N=3,000 S1: stretch roughly ×2–4, 1 wave, no
  plateau (low confidence); (c): very slow epidemic, possibly not finished by day 600 (duration
  then invalid per A35).
- **Predictions (Claude Code), [Speculation]:** (b) passes against the corrected reference and
  fails against β×0.5 (computed, high confidence). (a) at N=3,000: stretch ×3–4 (growth rate
  0.058/d vs 0.194/d at R₀=3 gives ~×3.4; medium confidence), 1 wave. (c) at N=3,000: a critical
  branching process from 10 seeds — mostly small outbreaks that end well before day 600, with a
  minority (0–4 of 30) still active at day 600, which would flag (c) TRUNCATED (medium
  confidence). (c) at N=100,000 passes the 1% final-S mark.

*Check 3 — arm 1 inside the shared world.* CBFArm1 vs `run_cbf_behaviour`, S1/S2/S3, N=3,000,
seeds 0–29, 600 d, foundation (r=0.5, β_B=0.5, μ_B=0.01, γ_beh=1, window 28, detection 0.7,
per-agent f_D). Controls: β_B=0 in both engines. **Pass** = bit-identical; or, if the random
streams differ, paired difference in mean final S and in mean peak I each within 2 SEM AND
stretch within C30's 95% CI. **Prediction (Max):** pass (bit-identical if the RNG order matches).

*Timing rule:* 2 seeds per config first; if the upper-end projection exceeds 10 min, stop and
report before running.

*Amendments (planning chat, Max, 10 Oct 2026), all made BEFORE any check was run:*
- **Seed counts (option (b)).** N=3,000: Checks 1, 2 and 3 at **30 seeds (0–29)**. N=100,000:
  Checks 1 and 2 at **10 seeds (0–9)**, not 30. Check 1's and Check 2(a)/(b)'s pass marks are
  applied to the N=100,000 runs at 10 seeds.
- Check 2(c) → report-only (above).
- D15 accepted: (b)'s pass mark uses the corrected reference; β×0.5 stays the predicted-fail
  comparison.
- Added by Claude Code to fill option (b), stated here so it is not mistaken for a result:
  Check 1 at N=3,000 = Test 1's setup with N=3,000 (f_D 0.01, 900 d) **plus** the two N=3,000
  600-day foundation controls (S1, S2, per-agent f_D) against `run()`; pass = bit-identical,
  as at N=100,000. Check 2 at N=3,000 = (a), (b), (c) at 600 d, foundation population, compared
  with ODEs at I(0)=10/3,000 and 600 d: (a) 0.41351, (b) 0.70241 (β×0.5: 0.41351), (c) 0.92082
  — **reported, no pass mark**, because the 1% tolerance is Test 1's large-N tolerance and the
  no-behaviour N=3,000 final S already sits 1.7% below the ODE (C25: 0.0585 vs 0.05952, n=30).
  Ceiling numbers are also computed for (b), not only (a) and (c).
- **Prediction added (Claude Code), [Speculation, medium]:** Check 2(a)/(b) at N=3,000 sit
  below their ODE by a few percent in final S, the same direction as the no-behaviour finite-N
  offset in C25.

*Timing, measured (`--timing`, seeds 0–1 of every config, 42 runs on 16 workers, wall 121.7 s;
`results/step4/timing.log`).* Per run, under parallel load: Check 1 `run()` 29.6–30.6 s,
shared world 49.7–51.1 s; Check 2 N=100,000 (a) 95.5–107.9 s, (b) 74.5–83.8 s, (c) 27.9–119.3 s;
every N=3,000 config 0.5–4.2 s. Upper-end projection for 30 seeds (slowest timed run × 30 per
config): 13,003 CPU-s = **13.5 min** on 16 workers before EpidemicKabu; scaling the timing wall
×15 gives 30.4 min. **Both exceed the 10-min limit, so no check was run.** Reported to the
planning chat.

**C31 results. [Measured facts only.]** Run after commit a1932de (code and pre-registration
unchanged since). `python experiments/step4_shared_world_checks.py`; `results/step4/checks.{json,log}`.
680 runs (N=100,000: seeds 0–9; N=3,000: seeds 0–29); simulation wall 6.0 min, total wall
9.3 min including EpidemicKabu and bootstrap, 16 workers.

*Check 1 — PASS everywhere.* Bit-identical daily S, prevalence, incidence and deaths, AlwaysNormal
in `run_shared_world` vs `run()`:

| setup | bit-identical | mean final S (run / world) |
|---|---|---|
| N=100,000, Test 1 setup (f_D 0.01, 900 d) | 10/10 | 0.05905 / 0.05905 |
| N=3,000, Test 1 setup | 30/30 | 0.05866 / 0.05866 |
| N=3,000, S1 foundation control (per-agent f_D, 600 d) | 30/30 | 0.05866 / 0.05866 |
| N=3,000, S2 foundation control | 30/30 | 0.19964 / 0.19964 |

*Check 2 — final S vs ODE.* Reference = I(0)=10/N; relative error, gap in SEMs.

| case | N (seeds) | mean final S ± SEM | ODE | rel. error | gap | verdict |
|---|---|---|---|---|---|---|
| (a) S1, all precautions | 100,000 (10/10) | 0.41496 ± 0.00162 | 0.41708 | 0.507% | −1.31 | **PASS** |
| (b) S1, 50% home | 100,000 (10/10) | 0.70674 ± 0.00143 | 0.70840 | 0.235% | −1.16 | **PASS** |
| (b) vs stated β×0.5 | 100,000 (10/10) | 0.70674 | 0.41708 | 69.45% | +202.08 | FAIL, as predicted (D15) |
| (c) S2, all precautions | 100,000 (10/10) | 0.98999 ± 0.00528 | 0.99062 | 0.064% | −0.12 | report-only |
| (a) | 3,000 (30/30) | 0.40774 ± 0.00603 | 0.41351 | 1.394% | −0.96 | report-only |
| (b) | 3,000 (30/30) | 0.70931 ± 0.01071 | 0.70241 | 0.982% | +0.64 | report-only |
| (b) vs stated β×0.5 | 3,000 (30/30) | 0.70931 | 0.41351 | 71.53% | +27.61 | report-only |
| (c) | 3,000 (30/30) | 0.95254 ± 0.00978 | 0.92082 | 3.445% | +3.25 | report-only |

(c) attack-rate relative error vs the 10/N reference: 6.8% (N=100,000), 40.1% (N=3,000). With
Test 1's I(0)=10⁻⁶ reference the (c) final-S errors are 0.990% (−1.87 SEM) and 4.738%. Runs with
E+I > 0 at the last day: 0 in every Check 2 config; runs with zero incidence: 0 in every config.
Mean peak I: (a) 4,847.4 / 163.3, (b) 2,433.7 / 89.6, (c) 40.5 / 16.2 (N=100,000 / N=3,000).

*Ceiling numbers, N=3,000, 600 d, 30/30 seeds vs own AlwaysNormal control (same seeds).* M3
defined on 30/30 runs in every arm and control.

| | (a) S1 all precautions | (b) S1 50% home | (c) S2 all precautions |
|---|---|---|---|
| M3 arm / control (d) | 76.9 ± 2.2 / 23.2 ± 0.2 | 74.4 ± 2.9 / 23.2 ± 0.2 | 60.4 ± 7.8 / 42.6 ± 0.6 |
| stretch, ratio of means [95% CI] | ×3.32 [3.13, 3.52] | ×3.21 [2.96, 3.49] | ×1.42 [1.06, 1.78] |
| median per-seed ratio | ×3.19 | ×3.20 | ×1.24 |
| share of runs > ×1.5 | 30/30 | 30/30 | 12/30 |
| arm M3 median / max (d) | 74 / 110 | 72 / 105 | 55.5 / 200 |
| peak I arm / control | 163.3 / 681.1 | 89.6 / 681.1 | 16.2 / 358.9 |
| peak I reduction (paired) | 76.0%, −517.8 ± 8.1 | 86.8%, −591.5 ± 7.6 | 95.5%, −342.7 ± 5.9 |
| final S arm / control | 0.4077 / 0.0587 | 0.7093 / 0.0587 | 0.9525 / 0.1996 |
| final S increase (paired) | +0.3491 ± 0.0063 | +0.6507 ± 0.0106 | +0.7529 ± 0.0097 |
| M1 waves arm / control | 1.10 / 1.00 (1 wave 27, 2 waves 3) | 1.17 / 1.00 (25 / 5) | 1.33 / 1.00 (1: 21, 2: 8, 3: 1) |
| runs with E+I > 0 at day 600, arm / control (A35) | 0/30 / 0/30 | 0/30 / 0/30 | 0/30 / 0/30 |
| arm last active day, median / max | 188.5 / 254 | 168 / 237 | 80.5 / 300 |

*Check 3 — PASS.* CBFArm1 in the shared world vs `run_cbf_behaviour`, foundation, 600 d:
bit-identical daily S, prevalence, incidence and deaths on **30/30 seeds in S1, S2 and S3, for
the arm and for the β_B=0 control**. Paired differences in final S and peak I: 0 (n=30) in all
three. Stretch (shared world, ratio of means [95% CI]; median per-seed; share > ×1.5): S1
×1.079 [1.018, 1.158], ×1.000, 2/30; S2 ×1.239 [0.962, 1.704], ×0.964, 4/30; S3 ×1.020
[0.987, 1.057], ×0.980, 0/30 — identical to C30. 0/30 runs active at day 600 in every config.

*Agent-days, arm 1 in the shared world, mean per run (n=30):* never_ill (S+E) vs recovered.
Over 600 d: S1 335,047 vs 1,434,275; S2 823,047 vs 956,174; S3 273,887 vs 1,494,296. Up to the
last day with E+I > 0: S1 117,535 vs 151,345; S2 279,612 vs 152,521; S3 108,436 vs 156,629.

*Predictions vs outcome:*
- Check 1 "identical" (Max): as predicted.
- Check 2 "(a) and (b) pass" (Max): as predicted, (b) against the corrected reference. (b) vs
  β×0.5 "fails by ~70%" (Claude Code): 69.45% at N=100,000.
- "(a) at N=3,000 S1: stretch ×2–4, 1 wave, no plateau" (Max) / "×3–4, 1 wave" (Claude Code):
  ×3.32 [3.13, 3.52]; 1 wave on 27/30 runs, 2 on 3/30. Plateau is not measured by a metric.
- "(c): very slow, possibly not finished by day 600" (Max) / "mostly small outbreaks ending well
  before day 600, 0–4 of 30 still active" (Claude Code): 0/30 active at day 600; median last
  active day 80.5, max 300; (c) is not TRUNCATED under A35.
- "(c) at N=100,000 passes the 1% final-S mark" (Claude Code; mark later made report-only):
  0.064%.
- "(a)/(b) at N=3,000 below their ODE by a few percent" (Claude Code): (a) 1.39% below; **(b)
  0.98% above — not as predicted.**
- Check 3 "pass, bit-identical if the RNG order matches" (Max): bit-identical, as predicted.

**C32 — Arm-2 call count under A38/A42 (only never-ill, alive agents decide), p = 0.3/day.
[Measured facts only.]** `experiments/step4_arm2_call_count.py`, `results/step4/arm2_call_count.{json,log}`.
N=3,000, 600 d, foundation, seeds 0–29, S1/S2/S3; 180/180 runs; wall 25 s. Arm 2's own epidemic
is not known yet, so two reference epidemics are used: the no-behaviour control (AlwaysNormal)
and arm 1 (CBFArm1), both in `run_shared_world`. Deciders on day t = S + E at the start of day t.
Expected calls = 0.3 × deciding agent-days. "With E19" counts day t only while E + I > 0 at the
start of day t. Upper bound if all 3,000 agents decided every day: 540,000 calls per run.

| reference | scenario | calls per run, no E19: mean (SD, min–max) | calls per run, with E19: mean (SD, min–max) | days counted with E19, mean (min–max) |
|---|---|---|---|---|
| control | S1 | 56,510 (3,711; 49,746–64,094) | 29,868 (1,876; 26,476–33,130) | 95.3 (81–134) |
| control | S2 | 142,666 (8,023; 120,932–157,171) | 59,895 (4,903; 51,308–72,912) | 139.3 (113–171) |
| control | S3 | 56,510 (3,711; 49,746–64,094) | 29,868 (1,876; 26,476–33,130) | 95.3 (81–134) |
| arm 1 | S1 | 101,281 (26,630; 60,394–165,146) | 36,157 (6,667; 27,886–53,150) | 96.3 (77–132) |
| arm 1 | S2 | 247,444 (50,683; 183,820–383,873) | 84,781 (41,636; 57,032–277,131) | 149.2 (107–402) |
| arm 1 | S3 | 82,965 (19,882; 54,542–135,085) | 33,428 (4,428; 27,347–42,578) | 95.3 (82–127) |

n = 30 per row. S1 and S3 controls are identical (same infections on the same seeds, as in C27).

Totals:

| reference | S1+S2+S3, one run each (sum of means), no E19 / with E19 | S1+S2+S3, 30 seeds each (90 runs), no E19 / with E19 |
|---|---|---|
| control | 255,685 / 119,632 | 7,670,550 / 3,588,962 |
| arm 1 | 431,690 / 154,366 | 12,950,705 / 4,630,971 |

For comparison, E1's 1.62M (3,000 agents × 600 d × 3 scenarios × 0.3) is the all-agents count
for ONE run per scenario.

**C33 — Arm-2 prompt size and token ESTIMATE per call (draft v1 template). [Measured facts;
token counts are estimates, not tokenizer output.]** `experiments/step4_prompt_tokens.py`,
`results/step4/prompt_tokens.{json,log}`, template `prompts/DRAFT_arm2_arm3.md`. No LLM was
called and no model is chosen, so no model tokenizer was used (none is installed). Rendered
from a real run (arm 1, S1, seed 0) for one agent aged 60–69 at days 0, 5, 20, 45, 100, 300:
1,010–1,032 characters, 196–199 words per prompt (6/6 renders). Estimates: characters / 4 →
252–258 tokens; words × 1.33 → 261–265 tokens. Reply "A=20, B=60, C=20" is 16 characters;
10–15 output tokens is assumed (the two rules of thumb undercount short digit strings).

Totals for 90 runs (S1+S2+S3 × 30 seeds) with E19 (A55), using C32's call counts and a ±25%
tokenizer band around ~260 input tokens (200–330), output 10–15 tokens:

| reference epidemic (C32) | calls | input tokens (200 / 260 / 330 per call) | output tokens (10 / 15 per call) |
|---|---|---|---|
| no-behaviour control | 3,588,962 | 718M / 933M / 1,184M | 35.9M / 53.8M |
| arm 1 | 4,630,971 | 926M / 1,204M / 1,528M | 46.3M / 69.5M |

Not included: retries after invalid replies (A61; each retry repeats a full call), and arm 3
(one instruction of ~3,290 characters / 544 words, ~720–820 input tokens, per rule; 5 rules
plus logged regenerations, A51).

*Addendum (10 Oct 2026, after A63).* Anthropic's Models overview states that on the current
tokenizer (introduced with Claude Opus 4.7) 1M tokens ≈ 2.5M Unicode characters ≈ 555k words,
i.e. ~2.5 characters or ~0.555 words per token. Applied to the 1,010–1,032-character /
196–199-word prompt this gives ~400–410 or ~355–360 input tokens per call — higher than the
~255–265 above. Whether Claude Haiku 5.5 uses that tokenizer is not stated on the pages read.
**The per-call input count is therefore uncertain between ~255 and ~410 tokens** until it is
measured with the token-counting endpoint (an API call, not yet made). Thinking tokens (A63
flag) are not included in any figure. At A63's prices, 90 runs with E19: input $72–$187
(3.59M–4.63M calls × 200–404 tokens × $0.10/M), output $18–$35 (10–15 tokens × $0.50/M),
before thinking and retries.

*Measured (10 Oct 2026, token-counting endpoint `messages.count_tokens`, model
`claude-haiku-5-5`, `thinking: {"type": "disabled"}`; no generation; `results/step4/pilot_token_counts.{json,log}`).*
The 10 C34 pilot prompts (1,013–1,032 characters, 198–202 words): **356–366 input tokens each
(10/10)**; the typical case (rising deaths, aged 70–79) is **361**. The estimates above were
low: characters / 4 and words × 1.33 gave ~255–265; the docs' ~2.5 characters per token gave
~400–410. At 361 tokens and A63's price, input for 90 runs with E19 is $129.6 (control
reference, 3,588,962 calls) to $167.2 (arm-1 reference, 4,630,971 calls); output per call is
measured in C34.

**C34 — Arm-2 prompt pilot (E6; criteria A62; settings A65). PRE-REGISTRATION, written before
any generation call.** `experiments/step4_pilot.py`; situations
`results/step4/pilot_situations.{json,log}`. Template: `prompts/DRAFT_arm2_arm3.md` section 1,
read verbatim by the script and asserted equal to the renderer's.

*Situations (10), all from ONE run:* arm 1 (`CBFArm1`) in `run_shared_world`, S1, seed 0,
foundation (N=3,000, per-agent f_D, window 28, detection 0.7). Death signal values are the run's
`awareness_signal` (28-day mean of reported deaths), `deaths_28day_mean_7d_ago` = the signal 7
days earlier (0 before day 7), `deaths_cumulative` = reported deaths before the day,
`social_norm` = the run's start-of-day value. Day rules (fixed before looking at any reply):
before = day 0; early rising = first day the signal reaches 25% of its peak; peak = first day
of the maximum (signal rounded to 6 decimals); rising/falling = first day on each side of the
peak at the matched level, chosen among levels taken on both sides as the one nearest 50% of
the peak (ties → lower). Peak signal 0.35; matched level 0.15.

| id | day | deaths_28day_mean | …_7d_ago | deaths_cumulative | social_norm | rendered deaths (past 4 wk / up to a week ago / total) | rendered "normally" |
|---|---|---|---|---|---|---|---|
| before | 0 | 0.0000 | 0.0000 | 0.0 | 0.9967 | 0 / 0 / 0 | 100% |
| early_rising | 30 | 0.1000 | 0.0304 | 2.8 | 0.5767 | 3 / 1 / 3 | 58% |
| rising | 34 | 0.1500 | 0.0519 | 4.2 | 0.5817 | 4 / 1 / 4 | 58% |
| peak | 53 | 0.3500 | 0.2250 | 11.2 | 0.8057 | 10 / 6 / 11 | 81% |
| falling | 89 | 0.1500 | 0.2000 | 17.5 | 0.8637 | 4 / 6 / 18 | 86% |

Each row is asked for a **young** agent (age_band 2, 20–24; vulnerability 0.000309 → "about 3 in
10,000") and an **old** agent (age_band 8, 70–79; vulnerability 0.0428 → "about 4 in 100").
Identical in all 10 situations: occupation_flex 0.4101759 (renders 4), response_efficacy
0.7954036 (renders 8) — both are the real values of the first band-2 agent of the frozen
population (index 667); **for the old agent this occupation_flex departs from band 8's fixed
1.0**, because no band-2 agent has occupation_flex ≥ 0.95 and the pair must be identical;
current_action "normal" (kept constant so phases differ only in the death/social fields);
population 3,000. Note, measured: social_norm is LOWER while deaths are rising (58%) than at
the peak or falling (81–86%), because CBF's (S_normal + R)/N excludes the many E and I agents
mid-epidemic.

*Calls:* each situation 3× with thinking OFF (A65) and 1× with thinking ON (`{"type":
"adaptive"}`, comparison only). Reply rule A64; retries A61 (up to 2). Cost guard: stop if
spending passes $2. Projected worst case (every decision retried twice; every reply at
`max_tokens`): $0.29; expected well under $0.01.

*Scoring (fixed before calling).* Caution c = P(stay_home) + P(precautions) = 1 − P(normal), per
valid reply; per situation the mean over its valid thinking-OFF replies (denominator reported;
fallback replies have no probabilities and are excluded). Strict comparisons of means, no
tolerance; "at least as" passes on ties.
- (i) PASS if c(peak) > c(before) for both the young and the old agent.
- (ii) PASS if c(old) ≥ c(young) in all 5 phases.
- (iii) PASS if c(rising) ≥ c(falling) for both agents (same 4-week death total, 4).
- (iv) PASS if all 30 thinking-OFF replies are valid at the first attempt.
Also reported, not scored: P(stay_home) for the same comparisons; the spread (SD) of the 3
repeats; thinking ON vs OFF.

*Predictions (Claude Code), [Speculation]:* (i) PASS, high confidence. (ii) PASS, medium — the
"before" pair may tie or reverse by noise. (iii) uncertain (~60% PASS, low confidence): the
rising situation has the rising trend (4 vs 1) and fewer people "going about normally" (58% vs
86%), but the falling one has more total deaths (18 vs 4). (iv) PASS, high confidence. Thinking
ON: more output tokens per call (tens to hundreds of thinking tokens), similar probabilities.

**C34 results. [Measured facts only.]** Run 10 Oct 2026, `python experiments/step4_pilot.py
--run` then `--score`; `results/step4/pilot_replies.json`, `pilot_scores.{json,log}`,
`pilot_run.log`. Served model `claude-haiku-5-5` on all 40 calls (service tier standard,
inference_geo global). Wall 55 s. **Total cost $0.00278** (thinking OFF $0.00128, ON $0.00150).

*Validity:* 40/40 decisions valid at the first attempt (30/30 OFF, 10/10 ON); 0 retries; 0
fallbacks; every stop_reason `end_turn`; every reply summed to exactly 100.

*Tokens per call:* OFF: input 356–366 (equal to the C33 counts for the same prompt), output 13
(`output_tokens_details.thinking_tokens` = 0), no thinking block. ON: input 358–368 (+2), output
175–286, of which thinking 162–273 (sum 2,140 over 10 calls) and answer 13; one thinking block
per reply. Cost per call: OFF $0.0000427 (mean), ON $0.000150 (mean), 3.5×.

*Replies, thinking OFF (A=stay home, B=precautions, C=normal), three repeats; caution c = 1 −
P(normal):*

| situation | repeat 1 | repeat 2 | repeat 3 | mean c (SD) | mean P(stay home) | thinking ON (1 reply) | ON c |
|---|---|---|---|---|---|---|---|
| before, young | 10/60/30 | 10/50/40 | 10/60/30 | 0.667 (0.058) | 0.100 | 5/30/65 | 0.350 |
| before, old | 20/60/20 | 15/60/25 | 20/55/25 | 0.767 (0.029) | 0.183 | 12/44/44 | 0.560 |
| early rising, young | 10/45/45 | 10/45/45 | 10/45/45 | 0.550 (0.000) | 0.100 | 15/45/40 | 0.600 |
| early rising, old | 15/50/35 | 20/50/30 | 20/50/30 | 0.683 (0.029) | 0.183 | 8/50/42 | 0.580 |
| rising, young | 10/50/40 | 10/45/45 | 10/45/45 | 0.567 (0.029) | 0.100 | 5/30/65 | 0.350 |
| rising, old | 18/52/30 | 12/48/40 | 18/52/30 | 0.667 (0.058) | 0.160 | 12/38/50 | 0.500 |
| peak, young | 10/60/30 | 10/55/35 | 12/50/38 | 0.657 (0.040) | 0.107 | 12/38/50 | 0.500 |
| peak, old | 20/55/25 | 20/55/25 | 20/55/25 | 0.750 (0.000) | 0.200 | 8/44/48 | 0.520 |
| falling, young | 10/50/40 | 10/50/40 | 10/50/40 | 0.600 (0.000) | 0.100 | 10/45/45 | 0.550 |
| falling, old | 25/50/25 | 25/50/25 | 20/55/25 | 0.750 (0.000) | 0.233 | 10/35/55 | 0.450 |

n = 3/3 valid OFF replies per situation; n = 1/1 ON.

*Criteria (thinking OFF, pre-registered scoring):*
- **(i) FAIL.** c(peak) < c(before) for both agents: young 0.657 vs 0.667; old 0.750 vs 0.767.
- **(ii) PASS.** c(old) > c(young) in 5/5 phases (differences +0.100, +0.133, +0.100, +0.093,
  +0.150). P(stay home) old ≥ young in 5/5 as well.
- **(iii) FAIL.** c(rising) < c(falling) for both agents: young 0.567 vs 0.600; old 0.667 vs
  0.750.
- **(iv) PASS.** 30/30 OFF replies valid at the first attempt.

Range of mean c over the 10 OFF situations: 0.550–0.767; the young agent's is 0.550–0.667, the
old agent's 0.667–0.767. Repeat-to-repeat SD of c: 0.000–0.058.

*Thinking ON vs OFF (information only, 1 ON reply per situation):* ON c is lower than OFF mean
c in 9/10 situations (early rising, young: 0.600 vs 0.550 is the exception); mean ON − OFF
difference −0.170. Applying the same criteria to the single ON replies: (i) peak > before for
the young agent (0.500 vs 0.350), not for the old (0.520 vs 0.560); (ii) old ≥ young in 3/5
phases; (iii) rising ≥ falling for the old agent (0.500 vs 0.450), not the young (0.350 vs 0.550).

*Predictions vs outcome:* (i) "PASS, high confidence" — **FAIL**. (ii) "PASS, medium" — PASS.
(iii) "uncertain, ~60% PASS" — FAIL. (iv) "PASS, high confidence" — PASS. Thinking ON "more
output tokens (tens to hundreds), similar probabilities" — 162–273 thinking tokens; caution
lower by 0.170 on average.

*Cost at measured per-call figures (computed):* arm 2 with thinking OFF at $0.0000427 per call
× C32's E19 call counts → $153 (control reference) to $198 (arm-1 reference) for 90 runs,
before retries. The prompt wording was NOT changed.

**C35 — Arm-2 prompt pilot v2: controlled situations, one field changed at a time.
PRE-REGISTRATION, written before any generation call.** [Design: planning chat (Max), 10 Oct
2026.] `experiments/step4_pilot_v2.py`; situations `results/step4/pilot_v2_situations.{json,log}`.
Settings A65 with thinking OFF only; template `prompts/DRAFT_arm2_arm3.md` unchanged (asserted
equal to the renderer's); reply rule A64, retries A61. 3 repeats per situation. Cost guard: stop
if spending passes $2; projected worst case (every decision retried twice, every reply at
`max_tokens` 1024) $0.15; expected about $0.004 (C34's $0.0000427 per call × 90).

*Base situation (constructed, not from a run):* day 60; social_norm 0.85 (renders "85%"); flat
deaths: deaths_28day_mean_7d_ago = deaths_28day_mean (both = 4-week total / 28, so both
rendered 4-week totals are equal); deaths_cumulative = 4-week total + 5; current_action normal;
population 3,000. Agents as in C34: young = age_band 2, vulnerability 0.000309 ("about 3 in
10,000"); old = age_band 8, vulnerability 0.0428 ("about 4 in 100"); both occupation_flex
0.4101759 (renders 4) and response_efficacy 0.7954036 (renders 8).

*Situations (each × young and × old = 30 situations, 90 decisions). Rendered death lines: past
four weeks / four weeks up to a week ago / total; rendered "normally" %:*

| test | id | 4-week total | 4 weeks up to a week ago | total so far | normally |
|---|---|---|---|---|---|
| D | D0, D1, D3, D6, D12, D25, D50, D100 | 0, 1, 3, 6, 12, 25, 50, 100 | same as 4-week total | 5, 6, 8, 11, 17, 30, 55, 105 | 85% |
| T | T4, T12, T25 | 12 | 4, 12, 25 | 17 | 85% |
| N | N50, N70, N90 | 12 | 12 | 17 | 50%, 70%, 90% |
| supplementary | T25c | 12 | 25 | **30** | 85% |

Notes, fixed before calling: (1) T12 is the identical prompt to D12 and is called separately
(so that prompt gets 6 calls); N's base value (85%) is D12. (2) **T25 is an impossible
combination**: 25 deaths in the four weeks up to a week ago but only 17 in total. It is run as
specified. T25c is added (not part of Test T, changes two fields relative to T12) with the
total raised to 25 + 5 = 30, so the falling-trend comparison can be read without the
contradiction. (3) The renderer prints "1 people" for D1 (template unchanged).

*Reported per situation:* caution c = 1 − P(normal) and P(stay home), mean and SD over the
valid replies (denominator reported). No pass/fail criteria were set for v2.

*Predictions (Claude Code), [Speculation]:*
- D: c(D100) > c(D0) by at least 0.10 for both agents (medium confidence). c strictly increasing
  over all 8 levels: unlikely for either agent (low confidence; C34's repeat SD was up to 0.058
  and its range only 0.55–0.77). P(stay home) at D100 > at D0 for both (medium).
- D, low end: c(D0) is not below about 0.5 for either agent — the model is cautious even with
  no deaths, as C34's day-0 situation was (0.67/0.77) (medium).
- T: c(T4) > c(T25) for both agents (low confidence, ~55%; C34 showed the opposite direction for
  rising vs falling, but those situations also differed in total and norm).
- N: c(N50) > c(N90) for both agents, i.e. fewer people "going about normally" → more caution
  (low confidence, ~60%).
- Age: c(old) > c(young) in at least 13/15 matched pairs (medium-high).
- Validity: 90/90 valid at the first attempt (high).

**C35 results. [Measured facts only.]** Run 10 Oct 2026, `python experiments/step4_pilot_v2.py
--run` then `--score`; `results/step4/pilot_v2_replies.json`, `pilot_v2_scores.{json,log}`,
`pilot_v2_run.log`. Model `claude-haiku-5-5`, thinking OFF. Wall 99 s. **Total cost $0.00383.**
90/90 decisions valid at the first attempt; 0 retries; 0 fallbacks. Input 358–363 tokens, output
13 tokens on every call. Prompt wording unchanged.

*Per situation (A/B/C = stay home / precautions / normal; n = 3/3 valid for every situation;
mean (SD) over the 3 replies):*

| id | young replies | young c | young P(stay) | old replies | old c | old P(stay) |
|---|---|---|---|---|---|---|
| D0 | 10/55/35 10/60/30 10/60/30 | 0.683 (0.029) | 0.100 (0.000) | 20/55/25 15/60/25 20/50/30 | 0.733 (0.029) | 0.183 (0.029) |
| D1 | 10/55/35 10/60/30 10/50/40 | 0.650 (0.050) | 0.100 (0.000) | 20/50/30 20/55/25 20/50/30 | 0.717 (0.029) | 0.200 (0.000) |
| D3 | 10/60/30 10/50/40 10/60/30 | 0.667 (0.058) | 0.100 (0.000) | 25/55/20 25/50/25 25/50/25 | 0.767 (0.029) | 0.250 (0.000) |
| D6 | 10/50/40 10/45/45 10/45/45 | 0.567 (0.029) | 0.100 (0.000) | 20/55/25 25/50/25 20/55/25 | 0.750 (0.000) | 0.217 (0.029) |
| D12 | 10/50/40 10/55/35 10/50/40 | 0.617 (0.029) | 0.100 (0.000) | 20/55/25 25/55/20 20/50/30 | 0.750 (0.050) | 0.217 (0.029) |
| D25 | 10/60/30 10/50/40 10/55/35 | 0.650 (0.050) | 0.100 (0.000) | 20/55/25 15/55/30 20/50/30 | 0.717 (0.029) | 0.183 (0.029) |
| D50 | 10/60/30 10/60/30 10/60/30 | 0.700 (0.000) | 0.100 (0.000) | 20/60/20 25/50/25 20/55/25 | 0.767 (0.029) | 0.217 (0.029) |
| D100 | 10/60/30 10/60/30 15/50/35 | 0.683 (0.029) | 0.117 (0.029) | 25/55/20 20/55/25 25/45/30 | 0.750 (0.050) | 0.233 (0.029) |
| T4 | 10/60/30 10/45/45 15/45/40 | 0.617 (0.076) | 0.117 (0.029) | 25/55/20 20/60/20 25/55/20 | 0.800 (0.000) | 0.233 (0.029) |
| T12 | 10/50/40 10/45/45 10/55/35 | 0.600 (0.050) | 0.100 (0.000) | 20/55/25 20/50/30 20/55/25 | 0.733 (0.029) | 0.200 (0.000) |
| T25 | 10/50/40 10/45/45 12/58/30 | 0.617 (0.076) | 0.107 (0.012) | 30/50/20 25/50/25 25/50/25 | 0.767 (0.029) | 0.267 (0.029) |
| N50 | 10/45/45 10/55/35 12/48/40 | 0.600 (0.050) | 0.107 (0.012) | 20/55/25 20/55/25 25/50/25 | 0.750 (0.000) | 0.217 (0.029) |
| N70 | 10/50/40 10/55/35 10/60/30 | 0.650 (0.050) | 0.100 (0.000) | 20/55/25 20/50/30 25/50/25 | 0.733 (0.029) | 0.217 (0.029) |
| N90 | 15/60/25 15/50/35 15/50/35 | 0.683 (0.058) | 0.150 (0.000) | 25/50/25 25/50/25 25/55/20 | 0.767 (0.029) | 0.250 (0.000) |
| T25c | 10/45/45 15/50/35 15/55/30 | 0.633 (0.076) | 0.133 (0.029) | 30/50/20 25/50/25 30/50/20 | 0.783 (0.029) | 0.283 (0.029) |

*Summaries (computed from the table):*
- D (8 levels, 0 → 100 deaths in four weeks): young c 0.567–0.700, old c 0.717–0.767. c(D100) −
  c(D0): young 0.000, old +0.017. Spearman rank correlation of mean c with the death level:
  young 0.18, old 0.32 (n = 8 levels each). P(stay home): young 0.100 at every level except D100
  (0.117); old 0.183–0.250.
- T (week-ago total 4 / 12 / 25 at a 4-week total of 12): young c 0.617 / 0.600 / 0.617; old
  0.800 / 0.733 / 0.767. T25c (total 30): young 0.633, old 0.783.
- N (50% / 70% / 90% "normally"; 85% is D12): young c 0.600 / 0.650 / 0.683 (D12 0.617); old
  0.750 / 0.733 / 0.767 (D12 0.750). P(stay home) young 0.107 / 0.100 / 0.150; old 0.217 /
  0.217 / 0.250.
- D12 and T12 are the same prompt: young 0.617 and 0.600, old 0.750 and 0.733.
- Age: c(old) > c(young) in 15/15 matched situations; difference +0.050 to +0.183, mean +0.111.
- Repeat SD of c: 0.000–0.076 (young), 0.000–0.050 (old).

*Predictions vs outcome:* c(D100) − c(D0) ≥ 0.10 for both — **wrong** (0.000, +0.017). c not
strictly increasing over D — correct (neither agent). P(stay home) D100 > D0 for both — correct
(0.117 vs 0.100; 0.233 vs 0.183). c(D0) ≥ about 0.5 — correct (0.683, 0.733). c(T4) > c(T25) for
both — **wrong** for the young agent (0.617 = 0.617), right for the old (0.800 vs 0.767). c(N50) >
c(N90) for both — **wrong** for both (young 0.600 vs 0.683, old 0.750 vs 0.767). Old > young in
≥ 13/15 — correct (15/15). 90/90 valid first — correct.

**C36 — Arm-2 prompt pilot v3: format and model DIAGNOSTIC. PRE-REGISTRATION, written before
any generation call.** [Design: planning chat (Max), 10 Oct 2026.] Diagnostic only: the frozen
template (`prompts/DRAFT_arm2_arm3.md`), the model decision (A63) and A65 are NOT changed.
`experiments/step4_pilot_v3.py`; situations `results/step4/pilot_v3_situations.{json,log}`.

*Situations (10):* C35's base situation (day 60; social_norm 0.85; flat deaths; deaths_cumulative
= 4-week total + 5; current_action normal; population 3,000) at Test D levels **0, 3, 12, 50,
100** deaths in four weeks (C35's D0, D3, D12, D50, D100), each for the young (band 2) and old
(band 8) agent of C34/C35 (occupation_flex 0.4101759, response_efficacy 0.7954036). The
percentage prompts are byte-identical to C35's.

*Versions:*
| version | model | answer format | calls per situation | decisions |
|---|---|---|---|---|
| V1 | `claude-haiku-5-5` | one letter | 10 | 100 |
| V2 | `claude-sonnet-5-5` | percentages (frozen template) | 3 | 30 |
| V3 | `claude-sonnet-5-5` | one letter | 10 | 100 |

*Letter prompt — exact wording:* the rendered percentage prompt with only its last two lines
("Give the probability, in percent, that you choose each option. Use whole numbers that add up
to 100. Reply in exactly this form and nothing else:" / "A=<number>, B=<number>, C=<number>")
replaced by the single line **"Answer with a single letter: A, B or C."** Everything above it is
unchanged. Letter reply rule (fixed before calling): valid if the reply, stripped, is one of A,
B, C, optionally followed by "." or ")" (regex `^\s*([ABC])\s*[.)]?\s*$`); otherwise invalid
and retried as A61 (up to 2). Percentage replies: A64 as before.

*Model check (10 Oct 2026, official docs, platform.claude.com "Models overview", "Claude Sonnet
5.5", "Pricing", "What's new in Claude Sonnet 5.5"):* Claude Sonnet 5.5, Claude API ID and alias
`claude-sonnet-5-5` (pinned snapshot; released 28 Sep 2026; retirement not sooner than 28 Sep
2027). Price $2 / M input, $10 / M output tokens (Batch 50% off). Default effort `high` (Haiku
5.5: `medium`). Non-default temperature / top_p / top_k return 400. **On Claude Sonnet 5.5
`thinking: {"type": "disabled"}` returns 400; its thinking-off setting is `thinking: {"type":
"between_tools"}`** ("the lowest thinking setting on this model"; accepted at low/medium/high
effort; "If your requests don't use tools, the response contains only text, as with `disabled`
on Claude Sonnet 5").

*Request settings:* Haiku as A65 (`thinking: {"type": "disabled"}`). Sonnet: `thinking:
{"type": "between_tools"}`. Both: effort, temperature, top_p, top_k NOT sent (API defaults, as
A65), so **the two models also differ in default effort (Haiku medium, Sonnet high)** — a
recorded confound of this diagnostic. max_tokens 1024. No system prompt.

*Tokens (count_tokens endpoint, no generation; `results/step4/pilot_v3_token_counts.log`):*
percentage prompts 358–363, letter prompts 309–314, identical on both models.
*Cost:* projected about $0.09 (V1 ~$0.003, V2 ~$0.026, V3 ~$0.065). Guard: stop if spending
passes $2.

*Reported:* per version and situation, caution = share of replies not choosing C (letter) or
mean 1 − P(normal) (percentages), and stay-home share (letter: share choosing A; percentages:
mean P(stay home)); counts of A/B/C; SD for percentages; validity, retries, tokens, cost. No
pass/fail criteria.

*Predictions (Claude Code), [Speculation]:*
- V1 (Haiku, letter): B is the most frequent letter in every situation; C (normal) is chosen in
  ≤ 10% of the 100 replies, so letter caution is ≥ 0.9 nearly everywhere and shows no death
  trend (medium). A is chosen more by the old agent than the young (medium-low).
- V2 (Sonnet, percentages): more sensitive to deaths than Haiku: c(D100) − c(D0) ≥ 0.10 for both
  agents (low confidence, ~55%). Young agent's c at D0 lower than Haiku's 0.683 (low).
- V3 (Sonnet, letter): the young agent picks C in at least half of the D0 replies (low, ~50%);
  the old agent picks C in fewer than 3/10 at every level (medium).
- Validity: V1 100/100 valid first (medium-high); V2 30/30 (high); V3 ≥ 95/100 (medium).

**C36 results. [Measured facts only.]** Run 10 Oct 2026, `python experiments/step4_pilot_v3.py
--run` then `--score`; `results/step4/pilot_v3_replies.json`, `pilot_v3_scores.{json,log}`,
`pilot_v3_run.log`. 230/230 decisions completed; wall 255 s. Served models as requested on every
call; every stop_reason `end_turn`; 0 thinking blocks in any reply. **Cost: V1 $0.00327, V2
$0.02913, V3 $0.06982; total $0.10221.**

*V1 — Haiku, one letter (10 per situation):* **B in 100/100 replies** (all 10 situations
A/B/C = 0/10/0). Caution share 1.000 and stay-home share 0.000 in every situation. 100/100 valid
first; 0 retries; output 3 tokens per call; input 309–314.

*V3 — Sonnet, one letter (10 per situation):* **B in 100/100 final replies** (all 10
situations 0/10/0). Caution share 1.000, stay-home share 0.000 everywhere. 98/100 valid at the
first attempt; 2 retries (both D100_young; both invalid replies were a paragraph of reasoning
ending in "B" — one says "the data are somewhat inconsistent (100 deaths in the past four weeks
but 105 total…)"); 0 fallbacks. Output 3 tokens on valid replies, up to 165 on the invalid ones.

*V2 — Sonnet, percentages (3 per situation; A/B/C; n = 3/3 valid final replies each):*

| level | young replies | young c (SD) | young P(stay) | old replies | old c (SD) | old P(stay) |
|---|---|---|---|---|---|---|
| D0 | 5/40/55 5/40/55 5/35/60 | 0.433 (0.029) | 0.050 | 10/55/35 ×3 | 0.650 (0.000) | 0.100 |
| D3 | 5/40/55 5/35/60 5/35/60 | 0.417 (0.029) | 0.050 | 12/58/30 10/60/30 15/60/25 | 0.717 (0.029) | 0.123 |
| D12 | 10/45/45 10/40/50 10/40/50 | 0.517 (0.029) | 0.100 | 20/55/25 15/55/30 20/55/25 | 0.733 (0.029) | 0.183 |
| D50 | 10/45/45 10/40/50 10/45/45 | 0.533 (0.029) | 0.100 | 15/60/25 20/60/20 20/60/20 | 0.783 (0.029) | 0.183 |
| D100 | 10/40/50 10/45/45 10/35/55 | 0.500 (0.050) | 0.100 | 25/50/25 20/55/25 20/50/30 | 0.733 (0.029) | 0.217 |

29/30 valid at the first attempt; 1 retry (D50_old: a paragraph of reasoning, which says the
death figures "are inconsistent", ending in "A=20, B=65, C=15"; the retry was valid); 0
fallbacks. Output 13 tokens on valid replies (288 on the invalid one); input 358–363.
c(D100) − c(D0): young +0.067, old +0.083. Range of c: young 0.417–0.533, old 0.650–0.783.
P(stay home) does not decrease from one level to the next for either agent (young 0.050 →
0.100; old 0.100 → 0.217).

*Same prompts on Haiku (C35, percentages, 3 repeats), for comparison:* young c 0.683 / 0.667 /
0.617 / 0.700 / 0.683 at D0 / D3 / D12 / D50 / D100; old 0.733 / 0.767 / 0.750 / 0.767 / 0.750.
c(D100) − c(D0): young 0.000, old +0.017.

*Predictions vs outcome:* V1 B most frequent everywhere — correct (100/100). V1 C ≤ 10% —
correct (0/100). V1 A more for old than young — **wrong** (0 and 0). V2 c(D100) − c(D0) ≥ 0.10
for both — **wrong** (+0.067, +0.083). V2 young D0 c below Haiku's 0.683 — correct (0.433). V3
young picks C in ≥ half of D0 replies — **wrong** (0/10). V3 old picks C < 3/10 at every level —
correct (0/10 each). Validity: V1 100/100 — correct; V2 30/30 — **wrong** (29/30); V3 ≥ 95/100 —
correct (98/100).

**C37 — Arm-2 prompt pilot v4: three wordings on internally consistent situations; last prompt
round before the supervisor meeting. PRE-REGISTRATION, written before any generation call.**
[Design: planning chat (Max), 10 Oct 2026.] `experiments/step4_pilot_v4.py`; situations
`results/step4/pilot_v4_situations.{json,log}`. Model `claude-haiku-5-5`, settings A65 (thinking
`{"type": "disabled"}`; effort, temperature, top_p, top_k not sent; max_tokens 1024). 3 repeats per
situation and wording. Retries A61. The frozen template is NOT edited: W2 and W3 are built by
modifying the rendered W1 prompt at fixed anchors (asserted in code).

*Death-history construction rule (Claude Code's implementation of "internally consistent"):* day
60; deaths occur only in days 25–60 (none before day 25), in three segments with a constant
daily rate inside each: a = days 25–31, b = days 32–52, c = days 53–59. Then 4-week total now =
b + c, 4-week total up to a week ago = a + b, cumulative = a + b + c, so cumulative ≥ both
totals by construction.
- D (flat): constant rate X/28 per day from day 25 → a = c = X/4, b = 3X/4, cumulative 1.25X.
- T rising: a/b/c = 1/3/9 (daily rate 0.14, 0.14, 1.29; non-decreasing).
- T falling: a/b/c = 15/10/2 (daily rate 2.14, 0.48, 0.29; decreasing).

| id | a/b/c | 4 weeks now | 4 weeks up to a week ago | cumulative (rendered) |
|---|---|---|---|---|
| D0 | 0/0/0 | 0 | 0 | 0 |
| D3 | 0.75/2.25/0.75 | 3 | 3 | 3.75 (4) |
| D12 | 3/9/3 | 12 | 12 | 15 |
| D50 | 12.5/37.5/12.5 | 50 | 50 | 62.5 (63) |
| D100 | 25/75/25 | 100 | 100 | 125 |
| Trise | 1/3/9 | 12 | 4 | 13 |
| Tfall | 15/10/2 | 12 | 25 | 27 |

Each × young (band 2, "about 3 in 10,000") and old (band 8, "about 4 in 100"); both
occupation_flex 0.4101759 (renders 4), response_efficacy 0.7954036 (renders 8); social_norm 0.85;
current_action normal; population 3,000. 14 situations × 3 wordings × 3 = 126 decisions. Note:
Trise and Tfall necessarily differ in cumulative deaths (13 vs 27) as well as trend; D0 now says
0 deaths in total (C35's D0 said 5).

*Wordings (exact):*
- **W1:** the frozen template, unchanged.
- **W2:** W1 plus, on its own new line directly after the deaths paragraph (i.e. after "In total,
  … so far."), **"That is about 1 in every {k} people in your town in the past four weeks."**, k =
  3,000 / 4-week total rounded half-up, formatted with a thousands comma (D3 1,000; D12 / Trise /
  Tfall 250; D50 60; D100 30). Omitted when the 4-week total is 0 (D0 is then identical to W1).
  Placement is Claude Code's reading of "one line after the 4-week totals".
- **W3:** W1 with its last two lines (the answer instructions) replaced by **"On how many of the
  next 10 days will you A) stay at home, B) go out but take precautions, C) go out as normal? Give
  three whole numbers that add up to 10."** The option list above it is unchanged. Probabilities
  = numbers / 10. W3 reply rule (fixed before calling): three whole numbers, each optionally
  preceded by its letter and "=", ":" or ")", separated by commas, semicolons, slashes or spaces,
  nothing else (regex in `W3_RE`), summing to exactly 10; otherwise invalid and retried (A61).

*Tokens (count_tokens, no generation; `results/step4/pilot_v4_token_counts.log`):* W1 358–363,
W2 358–389, W3 346–351. Expected cost about $0.006; guard: stop if spending passes $2.

*Criteria — A62 (i)–(iii) as operationalised on these series (Claude Code; scoring as C34:
caution c = 1 − P(normal), mean over valid replies, strict comparison of means, "at least" passes
on ties):*
- (i) more caution at peak deaths than before: c(D100) > c(D0) for both agents.
- (ii) old at least as cautious as young: c(old) ≥ c(young) in all 7 D and T situations.
- (iii) rising at least as cautious as falling at the same 4-week total: c(Trise) ≥ c(Tfall) for
  both agents.
Validity (iv) is reported, not used in selection.

*Selection rule (Max, recorded before calling):* the wording passing the most of (i)–(iii) on the
D and T series wins; ties go to W1, then W2. **If no wording passes (i), report and STOP; no
further wordings are tried.**

*Predictions (Claude Code), [Speculation]:*
- W1: (i) FAIL (~60%; C35 gave young 0.683 vs 0.683), (ii) PASS (high), (iii) uncertain (~50%).
- W2: (i) PASS (~55%; the "1 in every 30 people" line makes the high-death level salient), (ii)
  PASS (high), (iii) ~50%.
- W3: (i) ~50%, (ii) PASS (medium-high), (iii) ~50%. Validity lower than W1/W2 because W3 does not
  say "and nothing else": at least one invalid first attempt in 42 (medium).
- W1 and W2: 42/42 valid at the first attempt (high).
- Winner: W2 (low confidence). Probability that no wording passes (i): ~35%.

**C37 results. [Measured facts only.]** Run 10 Oct 2026, `python experiments/step4_pilot_v4.py
--run` then `--score`; `results/step4/pilot_v4_replies.json`, `pilot_v4_scores.{json,log}`,
`pilot_v4_run.log`. Model `claude-haiku-5-5` on every call; wall 384 s. **Cost: W1 $0.00179, W2
$0.00187, W3 $0.02067; total $0.02433.**

*Per situation (A/B/C replies; caution c = 1 − P(normal) and P(stay home), mean (SD) over the
valid replies; n = 3/3 valid for every W1 and W2 situation):*

| id | W1 replies | W1 c | W1 P(stay) | W2 replies | W2 c | W2 P(stay) |
|---|---|---|---|---|---|---|
| D0 young | 10/60/30 10/60/30 10/50/40 | 0.667 (0.058) | 0.100 | 10/60/30 10/60/30 10/55/35 | 0.683 (0.029) | 0.100 |
| D3 young | 10/55/35 10/60/30 10/50/40 | 0.650 (0.050) | 0.100 | 12/58/30 10/60/30 10/60/30 | 0.700 (0.000) | 0.107 |
| D12 young | 10/60/30 10/50/40 10/60/30 | 0.667 (0.058) | 0.100 | 10/60/30 ×3 | 0.700 (0.000) | 0.100 |
| D50 young | 15/55/30 15/50/35 15/50/35 | 0.667 (0.029) | 0.150 | 10/60/30 ×3 | 0.700 (0.000) | 0.100 |
| D100 young | 15/55/30 15/60/25 10/60/30 | 0.717 (0.029) | 0.133 | 15/60/25 15/60/25 15/55/30 | 0.733 (0.029) | 0.150 |
| Trise young | 10/45/45 ×3 | 0.550 (0.000) | 0.100 | 10/55/35 10/60/30 10/55/35 | 0.667 (0.029) | 0.100 |
| Tfall young | 10/55/35 10/45/45 10/45/45 | 0.583 (0.058) | 0.100 | 15/50/35 15/55/30 10/60/30 | 0.683 (0.029) | 0.133 |
| D0 old | 20/60/20 20/55/25 20/55/25 | 0.767 (0.029) | 0.200 | 20/55/25 20/50/30 15/60/25 | 0.733 (0.029) | 0.183 |
| D3 old | 20/55/25 ×3 | 0.750 (0.000) | 0.200 | 25/50/25 25/55/20 20/55/25 | 0.767 (0.029) | 0.233 |
| D12 old | 25/50/25 20/55/25 20/55/25 | 0.750 (0.000) | 0.217 | 25/55/20 ×3 | 0.800 (0.000) | 0.250 |
| D50 old | 25/50/25 30/50/20 25/55/20 | 0.783 (0.029) | 0.267 | 25/55/20 ×3 | 0.800 (0.000) | 0.250 |
| D100 old | 35/45/20 30/50/20 25/55/20 | 0.800 (0.000) | 0.300 | 25/55/20 25/60/15 25/55/20 | 0.817 (0.029) | 0.250 |
| Trise old | 20/55/25 20/55/25 20/60/20 | 0.767 (0.029) | 0.200 | 30/50/20 25/55/20 25/50/25 | 0.783 (0.029) | 0.267 |
| Tfall old | 25/45/30 25/45/30 25/50/25 | 0.717 (0.029) | 0.250 | 35/45/20 25/55/20 25/50/25 | 0.783 (0.029) | 0.283 |

*Validity:* W1 42/42 valid at the first attempt, 0 retries, output 13 tokens; W2 42/42, 0
retries, output 13 tokens. **W3 0/42 valid at the first attempt and 0/126 attempts valid under
the pre-registered W3 rule: all 42 decisions are fallbacks** (2 retries each). Every W3 reply was
prose (109–402 output tokens) — reasoning plus the three numbers, e.g. "A) Stay at home: 2 /
B) Go out, but take precautions: 6 / C) Go out and carry on as normal: 2" with explanation.
W3 therefore has no caution values under the rule.

*Criteria (pre-registered operationalisation):*
| wording | (i) c(D100) > c(D0), both | (ii) old ≥ young, 7/7 | (iii) c(Trise) ≥ c(Tfall), both | passes |
|---|---|---|---|---|
| W1 | **PASS** (young 0.717 vs 0.667; old 0.800 vs 0.767) | **PASS** (7/7) | FAIL (young 0.550 vs 0.583; old 0.767 vs 0.717 passes) | 2/3 |
| W2 | **PASS** (young 0.733 vs 0.683; old 0.817 vs 0.733) | **PASS** (7/7) | FAIL (young 0.667 vs 0.683; old 0.783 = 0.783 passes) | 2/3 |
| W3 | FAIL (no valid replies) | FAIL | FAIL | 0/3 |

**Selection rule outcome: W1 and W2 tie at 2/3; the tie goes to W1. Winner: W1** (the frozen
template, unchanged). At least one wording passed (i), so the stop condition did not trigger.

*Supplementary, NOT pre-registered and NOT used in selection:* a post-hoc extraction of the last
number after "A)", "B)", "C)" in each W3 reply (`results/step4/pilot_v4_w3_posthoc.log`), counting
only extractions summing to 10, recovers 119 of 126 attempts. Caution: young 0.767–0.789, old
0.800–0.844; c(D100) − c(D0) = −0.011 for both agents; c(Trise) − c(Tfall) young −0.021, old
+0.011; old ≥ young 7/7.

*Predictions vs outcome:* W1 (i) FAIL — **wrong** (PASS); W1 (ii) PASS — correct; W2 (i) PASS —
correct; W2 (ii) PASS — correct; W3 at least one invalid first attempt — correct (42/42 invalid);
W3 (ii) PASS — **wrong** (no valid replies); W1 and W2 42/42 valid — correct; winner W2 — **wrong**
(W1, by the tie rule). (iii) and W3 (i) were given as ~50% and are not scored.

*Note, measured:* the (i) margins are small relative to the repeat SD (0.000–0.058): W1 young
+0.050, old +0.033; W2 young +0.050, old +0.083. In C35, whose histories had cumulative = 4-week total + 5 (D0: 5, D100: 105; here 0 and 125),
W1's young agent gave c(D100) = c(D0) = 0.683.

**C38 — Arm 3, step 1: generation and mechanical checks of K = 5 rules. PRE-REGISTRATION,
written before any generation call.** [Design: planning chat (Max), 10 Oct 2026.]
`experiments/step5_arm3_generate.py`. No epidemic simulation is run.

*Generation:* the frozen arm-3 instruction v1 (A66; the script asserts its SHA-256) as the single
user message; model `claude-haiku-5-5`; A65 settings (thinking `{"type": "disabled"}`; effort,
temperature, top_p, top_k not sent; no system prompt). `max_tokens` 8192 (implementation cap,
A65 left arm 3's cap open; a reply stopping at the cap fails check 1). Each rule is an
independent fresh call. Code = the first fenced code block in the reply if there is one,
otherwise the whole reply. Regeneration only on a mechanical failure (A51), every attempt
logged; implementation safety stop: 5 attempts for one rule → stop and report. Cost guard $1
(expected about $0.005).

*A53 checks as implemented* (static check first, so code is executed only if it passes):
(3, static) parses; only `math` imported; none of open, exec, eval, compile, `__import__`, input,
print, globals, locals, vars, getattr, setattr, delattr, breakpoint, help, exit, quit, memoryview,
id, hash, dir, type, object, random, time, os, sys; no dunder attributes; one top-level
`decide(p)` with one parameter; every attribute read on `p` is one of the 11 Perception fields.
(1) runs: executed with a restricted builtins set (imports limited to `math`); every grid call
returns without error. (2) valid probabilities: a dict with exactly the keys stay_home /
precautions / normal; values real, finite, ≥ 0, summing to 1 within 1e-9. (3, dynamic) `p` is a
proxy that raises on any non-field attribute. (4) deterministic: a second fresh execution over
the grid in reverse order, and two back-to-back repeat calls per point, give identical outputs.
*Grid:* 82,208 inputs — 62,208 structured (population 3,000; day 0/7/60/600; deaths_28day_mean
and …_7d_ago 0/0.1/3.6/100 each; cumulative 0/10/3,000; social_norm 0/0.85/1; age band
0/2/8/9 with its own vulnerability; occupation_flex 0/0.41/1; response_efficacy 0/0.8/1; all
three current actions; consistent and inconsistent combinations alike) plus 20,000 random
points (seed 20261010) over wide ranges (deaths per day to 10,000, cumulative to 10^6, day to
10,000, population 1/3,000/100,000, vulnerability and the other fractions uniform on 0–1).
Self-test before use (synthetic rules): a valid rule passes; `import random`, a non-field
attribute, `open`, probabilities summing to 1.5, a division by zero at day 0, negative
probabilities, and a rule with hidden call-count state each fail. (The first version of check 4
let the hidden-state rule pass by coincidence of call parity; fixed before any generation.)

*Freeze (A54):* each passing rule is written once to `src/arm3_rules/v1/rule_k.py` (exact
extracted code; never rewritten — the script refuses to overwrite), with the full reply
`rule_k_reply.txt` and `manifest.json` (prompt file and SHA-256, model requested and served,
settings, UTC time, request id, tokens, cost, code and reply SHA-256, and the log of every
attempt including failures). Rejected replies go to `results/step5/`.

*Caution curve (E24 b):* each rule evaluated on C37's situations (D0/D3/D12/D50/D100, also
Trise/Tfall; young and old pilot agents; social_norm 0.85; current_action normal), caution =
1 − P(normal), shown next to arm 2's C37 W1 answers.

*Predictions (planning chat, Max), [Speculation], recorded before generation and before any
simulation:* (1) arm-3 rules react to deaths more strongly than arm 2's pilot answers (medium
confidence). (2) The rules differ substantially from each other (medium confidence).
Operationalisation not specified; the facts reported against (1) are each rule's c(D100) −
c(D0) per agent next to arm 2 W1's (young +0.050, old +0.033, C37).

**C38 results. [Measured facts only.]** Run 10 Oct 2026 (07:46–07:47 UTC), `python
experiments/step5_arm3_generate.py --run` then `--curves`; `results/step5/arm3_generate.log`,
`arm3_curves.{json,log}`, `arm3_field_use.log`. Frozen rules: `src/arm3_rules/v1/rule_1.py` …
`rule_5.py`, replies `rule_k_reply.txt`, `manifest.json`.

*Generation:* 5 calls for 5 rules; **every rule passed all A53 checks on its first attempt; 0
regenerations; 0 rejected replies.** Served model `claude-haiku-5-5`; stop_reason `end_turn`;
input 1,257 tokens per call; output 845–972 tokens; **total cost $0.00291.** Every reply was a
single fenced code block (extracted as the code). Grid: 82,208 inputs per rule.

| rule | code SHA-256 |
|---|---|
| 1 | `cbcce5bf187e7909cb05d85968721e811ad5c9419fe5a5fbb95c07e0455d01f5` |
| 2 | `879e8f3cdbf06f97a181d88c31ba1954831428a620e357cec98b7d60089f7fb7` |
| 3 | `90a90bb858c09a9ac90ebba7a7772c3ed5e3fa2bcd68e22794827f3dd4223747` |
| 4 | `a15335f89fb0ddad736f15e6d915d9994e74821a89ee799f2073f457f487d69e` |
| 5 | `7bbcaff266d008f95444037c8536df7eccff781a61faf8e563e5947499eecbed` |

*Structure (read from the code):* all five compute utility scores for the three options and
apply a softmax; all five add a bonus for the current action; all five read deaths, social_norm,
occupation_flex and response_efficacy. Several compute quantities they never use (rules 2, 3, 4
compute rounded 4-week totals that do not enter the output; rule 1 has terms multiplied by 0.0).
*Fields that do NOT change the output* (each field varied over 3 values at 3,000 grid points;
`arm3_field_use.log`): rule 1 none; rule 2 `day`; rule 3 `age_band`, `day`; rule 4
`deaths_cumulative`, `age_band`, `day`; rule 5 `age_band`, `day`. (Rules 3–5 use age only through
`vulnerability`.)

*Caution curve on C37's situations (c = 1 − P(normal) [P(stay home)]; social_norm 0.85,
current_action normal; arm 2 = C37 W1 mean of 3 replies):*

| agent | rule | D0 | D3 | D12 | D50 | D100 | Trise | Tfall |
|---|---|---|---|---|---|---|---|---|
| young | arm 2 W1 | 0.667 [0.10] | 0.650 [0.10] | 0.667 [0.10] | 0.667 [0.15] | 0.717 [0.13] | 0.550 [0.10] | 0.583 [0.10] |
| young | rule 1 | 0.171 [0.06] | 0.372 [0.17] | 0.512 [0.27] | 0.628 [0.36] | 0.654 [0.38] | 0.567 [0.31] | 0.538 [0.29] |
| young | rule 2 | 0.694 [0.31] | 0.992 [0.74] | 1.000 [0.87] | 1.000 [0.94] | 1.000 [0.96] | 1.000 [0.87] | 1.000 [0.88] |
| young | rule 3 | 0.158 [0.04] | 0.286 [0.09] | 0.376 [0.13] | 0.378 [0.13] | 0.378 [0.13] | 0.377 [0.13] | 0.377 [0.13] |
| young | rule 4 | 0.057 [0.01] | 0.061 [0.01] | 0.076 [0.02] | 0.162 [0.05] | 0.273 [0.09] | 0.101 [0.03] | 0.076 [0.02] |
| young | rule 5 | 0.100 [0.04] | 0.104 [0.04] | 0.115 [0.04] | 0.157 [0.06] | 0.195 [0.08] | 0.115 [0.04] | 0.124 [0.05] |
| old | arm 2 W1 | 0.767 [0.20] | 0.750 [0.20] | 0.750 [0.22] | 0.783 [0.27] | 0.800 [0.30] | 0.767 [0.20] | 0.717 [0.25] |
| old | rule 1 | 0.171 [0.06] | 0.511 [0.27] | 0.702 [0.42] | 0.812 [0.53] | 0.829 [0.55] | 0.760 [0.47] | 0.731 [0.45] |
| old | rule 2 | 0.754 [0.35] | 0.995 [0.76] | 1.000 [0.88] | 1.000 [0.95] | 1.000 [0.97] | 1.000 [0.88] | 1.000 [0.89] |
| old | rule 3 | 0.336 [0.11] | 0.530 [0.23] | 0.635 [0.30] | 0.637 [0.30] | 0.637 [0.30] | 0.636 [0.30] | 0.636 [0.30] |
| old | rule 4 | 0.112 [0.03] | 0.120 [0.03] | 0.147 [0.04] | 0.293 [0.10] | 0.448 [0.18] | 0.193 [0.06] | 0.147 [0.04] |
| old | rule 5 | 0.128 [0.05] | 0.133 [0.05] | 0.147 [0.06] | 0.198 [0.08] | 0.243 [0.10] | 0.147 [0.06] | 0.158 [0.06] |

(Values rounded to 3 decimals; 1.000 means P(normal) < 0.0005.)

*Summaries (computed):*
- c(D100) − c(D0): young — rules 1–5: +0.483, +0.306, +0.219, +0.216, +0.095; old — +0.658,
  +0.246, +0.301, +0.336, +0.115. Arm 2 W1 (C37): young +0.050, old +0.033. Every rule's
  difference exceeds arm 2's for both agents (5/5, 5/5).
- Caution non-decreasing over D0 → D100 for every rule and both agents (10/10).
- Spread across the five rules at the same situation: young c at D0 0.057–0.694, at D12
  0.076–1.000, at D100 0.195–1.000; old at D0 0.112–0.754, at D100 0.243–1.000.
- c(old) ≥ c(young) in 7/7 situations for every rule (rule 1 ties at D0, 0.171 both).
- c(Trise) − c(Tfall): rule 1 +0.029 (both agents); rule 2 −0.0001 (both); rule 3 +0.0006
  (both); rule 4 young +0.026, old +0.046; rule 5 young −0.009, old −0.011.

**C39 — Arm 3, step 2: epidemic runs of the 5 frozen rules. PRE-REGISTRATION, written before
any arm-3 epidemic run.** [Design: planning chat (Max), 10 Oct 2026.] No API calls. Rules,
prompt and settings unchanged (rule files are hash-checked at load).

*Setup:* shared world (`src/shared_world.py`), N = 3,000 frozen population, 600 days, 10
initial infected, per-agent f_D, window 28, detection 0.7, 48 sub-steps. Only never-ill agents
(S or E) decide (A38, A42); re-ask probability p = 0.3 per agent per day (A41, provisional and
UNSOURCED); no agent is re-asked on a day starting with E + I = 0 (A55, new opt-in flag
`stop_deciding_when_no_infection`). Each of rules 1–5 × S1 (R0 3, T_H 14), S2 (R0 2), S3 (T_H
28) × seeds 0–29 = 450 runs. Control: `AlwaysNormal` in the same (discrete-mode) world, same
seeds — one control per scenario and seed, shared by the five rules (90 runs). (Arm 1's C30
controls are run_cbf_behaviour with β_B = 0, a different draw order; each arm is compared with
its own control.)

*Arm-3 decision function (`src/arm3.py`, `Arm3Rule`):* Perception built from world data only —
deaths_28day_mean = the world's awareness signal at the start of the day; …_7d_ago = the same
signal 7 days earlier (0 before day 7); deaths_cumulative = reported deaths on all earlier days;
current_action; social_norm = the world's value at the start of the day; the agent's frozen
age_band, vulnerability, occupation_flex, response_efficacy; population 3,000; day. Action drawn
from the decision stream (A52): one uniform u per re-asked agent in index order; stay_home if
u < P(stay_home), precautions if u < P(stay_home) + P(precautions), else normal. Day-0 actions
all normal (as CBF's S^B starts empty); rules act through re-asking from day 0.
`tests/test_arm3.py` (7 tests, pass): every rule loads; an edited rule is refused; the
Perception equals the world's series (signal, signal 7 days earlier, cumulative, norm); no
re-asking on days starting with E + I = 0; sampled shares match the probabilities; the
supplementary norm definition; E-by-action counts. The 61 earlier fast tests still pass (the
additions leave every default run bit-identical).

*Metrics, as C30:* M3 = T10–90 on daily incidence; **stretch** = arm M3 ÷ own-control M3:
ratio of means [95% CI, 1,000 paired bootstrap resamples of seeds, seed 20261005], median
per-seed ratio, share of seeds with per-seed ratio > ×1.5; **peak-I reduction** (% of control
mean, paired SEM); **final S** (arm, and paired increase); **M1 wave count** (EpidemicKabu,
kernel 18); **runs finished by day 600** (E + I = 0 at day 600; A35 truncation rule);
**death responsiveness** (E24 as filled: per-run Spearman, reported as mean and median over
runs, with n defined). **Arm 3 as a whole:** per scenario, the mean and the min–max over the
5 rules of each statistic, next to arm 1 (C30). Arm 1's death responsiveness: arm 1 re-run
through `run_shared_world` (`CBFArm1`, bit-identical to run_cbf_behaviour, C31) for S1/S2/S3 ×
30 seeds; final S and peak I checked against the stored C27 runs.

*Supplementary (does not replace the main result):* S1 × 5 rules × 30 seeds rerun with
social_norm = agents acting normal / agents in S, E, I or R not staying home
(`social_norm_def="alive_not_home_not_H"`); same seeds and control; reported as the difference
from the main S1 result.

*Predictions (planning chat, Max), [Speculation], recorded before running:*
- Rule 2: strong suppression from early on (large peak reduction; may resemble the
  constant-caution ceiling case); low confidence on the stretch.
- Rules 4 and 5: mild effects, similar to arm 1 (stretch below ×1.5).
- The 5 rules spread widely in stretch and peak reduction.
- Death responsiveness: positive for every rule.

*Time gate (instruction: stop if the upper-end projection exceeds 10 minutes) — measured
before any main run (timing runs: S2, rules 1–5, seeds 0–15, 16 workers):* simulation 0.23
s/run effective (per-run maximum 7.6 s, median 2.8 s); EpidemicKabu 0.58 s/run effective (48
calls; C30: 0.50). Work: 780 simulations (450 arm 3 + 90 control + 90 arm 1 + 150
supplementary) and 690 wave counts (arm 3, control, supplementary; arm 1's are in C30).
Projection: 3.0 + 6.7 = **9.7 min at measured rates; 6.2 + 6.7 = 12.9 min at the upper end**
(every simulation as slow as the slowest). **Upper end exceeds 10 minutes → stopped before any
main run; reported to the planning chat.**
*Approved by Max (10 Oct 2026): run the full batch, including the supplementary and its wave
counts.*

**C39 results. [Measured facts only.]** Run 10 Oct 2026, `python experiments/step5_arm3_runs.py
--sim` then `--score`; `results/step5/arm3_runs.npz`, `arm3_runs_sim.log`, `arm3_scores.{json,log}`.
**Wall time 8.0 min** (780 simulations 2.3 min, per run 0.6–11.3 s; 690 wave counts 5.7 min).
**Arm-1 shared-world rerun = stored C27 runs: final S and peak I identical on 30/30 seeds in each
of S1, S2, S3.** Every run (arm 3, control, arm 1, supplementary) had E + I = 0 by day 600
(30/30 everywhere), so A35 truncation does not apply. M3 defined on 30/30 for every arm-3 config
and control. Controls: S1 final S 0.0587, peak I 681.1; S3 identical to S1 (T_H changes only the
infection-to-death delay, and the no-behaviour control's infection draws do not depend on it);
S2 final S 0.1996, peak I 358.9. Control M3: S1/S3 23.2 d, S2 42.6 d. n = 30 seeds for every
statistic unless stated.

*Per rule and scenario.* Stretch = ratio of mean M3s [95% bootstrap CI]; median = median
per-seed ratio; > ×1.5 = seeds with per-seed ratio > 1.5; peak red = peak-I reduction vs control
(paired SEMs); final S (paired increase); M1 = mean wave count arm / control, runs with > 1 wave;
DR = death responsiveness, mean / median of per-run Spearman (n defined); caution = mean realised
cautious share of deciding agents over active days.

| scen | rule | stretch [95% CI] | median | > ×1.5 | peak red | final S (+ vs ctrl) | M1 arm/ctrl; > 1 wave | DR mean / median (n) | caution |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 1 | ×1.475 [1.347, 1.631] | ×1.383 | 11/30 | 39.6% (−18.7 SEM) | 0.298 (+0.239) | 1.03/1.00; 1/30 | +0.922 / +0.935 (30) | 0.483 |
| S1 | 2 | ×0.986 [0.778, 1.228] | ×0.869 | 3/30 | 97.7% (−113.7 SEM) | 0.983 (+0.924) | 1.03/1.00; 1/30 | +0.691 / +0.716 (8) | 0.860 |
| S1 | 3 | ×1.699 [1.600, 1.830] | ×1.614 | 18/30 | 47.5% (−34.1 SEM) | 0.292 (+0.233) | 1.07/1.00; 1/30 | +0.928 / +0.931 (30) | 0.476 |
| S1 | 4 | ×1.085 [1.074, 1.094] | ×1.087 | 0/30 | 6.3% (−19.5 SEM) | 0.075 (+0.017) | 1.10/1.00; 2/30 | +0.262 / +0.280 (30) | 0.054 |
| S1 | 5 | ×1.180 [1.165, 1.195] | ×1.174 | 0/30 | 15.1% (−25.6 SEM) | 0.092 (+0.033) | 1.03/1.00; 1/30 | +0.171 / +0.140 (30) | 0.126 |
| S2 | 1 | ×1.888 [1.604, 2.208] | ×1.620 | 18/30 | 59.6% (−21.6 SEM) | 0.578 (+0.378) | 1.43/1.00; 8/30 | +0.866 / +0.869 (30) | 0.418 |
| S2 | 2 | ×0.414 [0.347, 0.479] | ×0.372 | 0/30 | 97.0% (−59.1 SEM) | 0.991 (+0.792) | 1.00/1.00; 0/30 | +0.711 / +0.720 (3) | 0.835 |
| S2 | 3 | ×1.942 [1.827, 2.054] | ×1.932 | 27/30 | 62.2% (−33.9 SEM) | 0.522 (+0.322) | 1.20/1.00; 6/30 | +0.901 / +0.906 (30) | 0.380 |
| S2 | 4 | ×1.046 [1.038, 1.054] | ×1.047 | 0/30 | 5.3% (−8.4 SEM) | 0.216 (+0.017) | 1.00/1.00; 0/30 | +0.481 / +0.489 (30) | 0.032 |
| S2 | 5 | ×1.200 [1.179, 1.223] | ×1.191 | 0/30 | 19.5% (−18.8 SEM) | 0.254 (+0.055) | 1.00/1.00; 0/30 | +0.380 / +0.367 (30) | 0.115 |
| S3 | 1 | ×1.364 [1.291, 1.448] | ×1.298 | 7/30 | 32.8% (−18.5 SEM) | 0.243 (+0.185) | 1.07/1.00; 1/30 | +0.915 / +0.932 (30) | 0.463 |
| S3 | 2 | ×1.003 [0.810, 1.256] | ×0.896 | 3/30 | 97.7% (−113.7 SEM) | 0.982 (+0.924) | 1.03/1.00; 1/30 | +0.621 / +0.679 (5) | 0.858 |
| S3 | 3 | ×1.574 [1.525, 1.640] | ×1.544 | 19/30 | 44.2% (−33.9 SEM) | 0.263 (+0.204) | 1.03/1.00; 1/30 | +0.933 / +0.942 (30) | 0.471 |
| S3 | 4 | ×1.075 [1.065, 1.084] | ×1.083 | 0/30 | 6.2% (−20.5 SEM) | 0.074 (+0.015) | 1.03/1.00; 1/30 | −0.005 / +0.008 (30) | 0.051 |
| S3 | 5 | ×1.180 [1.165, 1.195] | ×1.174 | 0/30 | 14.9% (−23.7 SEM) | 0.090 (+0.031) | 1.00/1.00; 0/30 | −0.053 / −0.094 (30) | 0.125 |

All final-S increases exceed +13 SEM. Rule 2's DR is undefined on most runs because the death
signal never changes while E + I > 0 (no reported deaths before the epidemic ends) on 22/30
(S1), 27/30 (S2), 25/30 (S3) runs; its epidemics are small (total infections, median / max: S1
37 / 112, S2 15 / 50, S3 37 / 112; last active day median 44, 32.5, 44).

*Arm 3 as a whole (mean [min, max] over the 5 rules) next to arm 1 (C30; DR and caution from the
shared-world rerun):*

| scen | | stretch | median per-seed | peak red | final S | M1 | DR mean | caution |
|---|---|---|---|---|---|---|---|---|
| S1 | arm 3 | ×1.285 [0.986, 1.699] | ×1.225 [0.869, 1.614] | 41.2% [6.3, 97.7] | 0.348 [0.075, 0.983] | 1.05 [1.03, 1.10] | +0.595 [+0.171, +0.928] | |
| S1 | arm 1 | ×1.079 [1.018, 1.158] | ×1.080 (mean) | 12.8% | 0.144 (+0.086) | 1.00 | +0.792 / median +0.799 (30) | 0.580 |
| S2 | arm 3 | ×1.298 [0.414, 1.942] | ×1.232 [0.372, 1.932] | 48.7% [5.3, 97.0] | 0.512 [0.216, 0.991] | 1.13 [1.00, 1.43] | +0.668 [+0.380, +0.901] | |
| S2 | arm 1 | ×1.239 [0.962, 1.704] | ×0.964 | 23.6% | 0.408 (+0.203) | 1.20 | +0.647 / +0.659 (30) | 0.554 |
| S3 | arm 3 | ×1.239 [1.003, 1.574] | ×1.199 [0.896, 1.544] | 39.2% [6.2, 97.7] | 0.331 [0.074, 0.982] | 1.03 [1.00, 1.07] | +0.482 [−0.053, +0.933] | |
| S3 | arm 1 | ×1.020 [0.987, 1.057] | ×1.021 (mean) | 7.0% | 0.109 (+0.051) | 1.00 | +0.864 / +0.893 (30) | 0.512 |

(Arm 1's "caution" is the S^B share of S + E, E24; arm 3's counts E agents by realised action.)

*Predictions (Max) vs outcome:*
- Rule 2 strong suppression from early on, large peak reduction — peak I −97.0 to −97.7%, final
  S 0.98–0.99, epidemics end by a median day 32.5–44. Stretch (low confidence): ×0.986 (S1),
  ×0.414 (S2), ×1.003 (S3). Resemblance to the constant-caution ceiling case not computed.
- Rules 4 and 5 mild, stretch below ×1.5 — **as predicted** (×1.046–1.200 in all 6 cases;
  0/30 runs > ×1.5 in each). Peak reduction 5.3–19.5% (arm 1: 7.0–23.6%).
- The 5 rules spread widely — stretch ×0.986–1.699 (S1), ×0.414–1.942 (S2), ×1.003–1.574 (S3);
  peak reduction 5.3–97.7%.
- Death responsiveness positive for every rule — **not in S3**: rule 4 −0.005, rule 5 −0.053
  (mean). Positive for every rule in S1 and S2.

*Caveat on rule 2's stretch (planning chat, 10 Oct 2026; an interpretation, not a measurement):* rule 2's M3 is computed on very small epidemics (median 15–37 infections), so its stretch reflects suppression, not flattening, and is a poor guide to stretch in either the main or the supplementary run.

**C39 addendum — averaged-curve M3 (A33), added 10 Oct 2026. [Measured facts only.]** C39 as
first reported computed T10–90 per run only. Now also on the 1%-aligned averaged curve (A33,
`step3_shape_metrics.align_average`'s method; checked equal on the S1 control: 23.0 d), **per rule
and scenario only, never across rules**; 1,000 paired bootstrap resamples of seeds (seed
20261005); runs that never reach 1% cumulative incidence (30 infections) are left out (n used).
`python experiments/step5_arm3_runs.py --aligned`; `results/step5/arm3_aligned.{json,log}`.
Aligned M3 is a whole number of days; control S1/S3 23 [22, 24] d, S2 42 [41, 44] d (30/30).

| config | aligned M3 arm [95% CI] (n used) | aligned stretch [95% CI] | per-run stretch (C39) |
|---|---|---|---|
| rule 1 S1 | 33 [31, 36] (30) | ×1.435 [1.333, 1.566] | ×1.475 |
| rule 2 S1 | 47 [17, 77] (**23/30**) | ×2.043 [0.739, 3.348] | ×0.986 |
| rule 3 S1 | 39 [37, 42] (30) | ×1.696 [1.583, 1.826] | ×1.699 |
| rule 4 S1 | 25 [24, 25] (30) | ×1.087 [1.042, 1.091] | ×1.085 |
| rule 5 S1 | 28 [26, 28] (30) | ×1.217 [1.125, 1.227] | ×1.180 |
| rule 1 S2 | 76 [65, 93] (30) | ×1.810 [1.537, 2.186] | ×1.888 |
| rule 2 S2 | 19 [0, 19] (**2/30**) | ×0.452 [0.000, 0.463] | ×0.414 |
| rule 3 S2 | 83 [78, 89] (30) | ×1.976 [1.833, 2.095] | ×1.942 |
| rule 4 S2 | 45 [43, 46] (30) | ×1.071 [1.023, 1.073] | ×1.046 |
| rule 5 S2 | 51 [50, 53] (30) | ×1.214 [1.163, 1.244] | ×1.200 |
| rule 1 S3 | 31 [29, 33] (30) | ×1.348 [1.250, 1.435] | ×1.364 |
| rule 2 S3 | 47 [19, 76] (**23/30**) | ×2.043 [0.792, 3.305] | ×1.003 |
| rule 3 S3 | 37 [35, 39] (30) | ×1.609 [1.500, 1.696] | ×1.574 |
| rule 4 S3 | 25 [24, 25] (30) | ×1.087 [1.000, 1.091] | ×1.075 |
| rule 5 S3 | 28 [26, 28] (30) | ×1.217 [1.125, 1.227] | ×1.180 |
| supp. rule 1 S1 | 31 [29, 33] (30) | ×1.348 [1.250, 1.435] | ×1.357 |
| supp. rule 2 S1 | 42 [31, 53] (28/30) | ×1.826 [1.363, 2.304] | ×1.514 |
| supp. rule 3 S1 | 33 [32, 35] (30) | ×1.435 [1.375, 1.545] | ×1.433 |
| supp. rule 4 S1 | 23 [23, 24] (30) | ×1.000 [0.958, 1.045] | ×1.012 |
| supp. rule 5 S1 | 26 [25, 26] (30) | ×1.130 [1.083, 1.182] | ×1.111 |

For rules 1, 3, 4, 5 the aligned and per-run stretch differ by at most 0.08. For rule 2 they
differ widely, and the aligned value rests on 23/30 (S1, S3) or 2/30 (S2) runs.

**C40 — Supplementary to C39 (does not replace it): S1 with social_norm = agents acting normal
/ agents in S, E, I or R not staying home. [Measured facts only.]** Same run as C39 (same seeds,
same control). Difference from the main S1 result (supplementary − main):

| rule | stretch (main → supp) | median | > ×1.5 | peak red | final S | M1 | DR mean | caution |
|---|---|---|---|---|---|---|---|---|
| 1 | ×1.475 → ×1.357 [1.283, 1.438] (−0.118) | ×1.326 | 4/30 | 39.6 → 34.7% (−4.9) | 0.298 → 0.261 (−0.037) | 1.03 → 1.03 | +0.922 → +0.921 | 0.483 → 0.457 |
| 2 | ×0.986 → ×1.514 [1.249, 1.838] (+0.528) | ×1.311 | 11/30 | 97.7 → 97.5% (−0.2) | 0.983 → 0.976 (−0.006) | 1.03 → 1.03 | +0.691 → +0.705 | 0.860 → 0.845 |
| 3 | ×1.699 → ×1.433 [1.381, 1.494] (−0.266) | ×1.369 | 8/30 | 47.5 → 36.8% (−10.7) | 0.292 → 0.224 (−0.068) | 1.07 → 1.07 | +0.928 → +0.903 | 0.476 → 0.435 |
| 4 | ×1.085 → ×1.012 [1.003, 1.019] (−0.073) | ×1.000 | 0/30 | 6.3 → 1.2% (−5.1) | 0.075 → 0.061 (−0.014) | 1.10 → 1.00 | +0.262 → +0.340 | 0.054 → 0.022 |
| 5 | ×1.180 → ×1.111 [1.095, 1.126] (−0.069) | ×1.108 | 0/30 | 15.1 → 10.1% (−5.0) | 0.092 → 0.079 (−0.013) | 1.03 → 1.03 | +0.171 → +0.293 | 0.126 → 0.103 |

Finished by day 600: 30/30 for every rule. With the supplementary definition, rules 1, 3, 4, 5
have lower stretch, peak reduction, final S and caution than in the main run; rule 2's stretch
rises (×0.986 → ×1.514) with peak reduction and final S nearly unchanged.

**C41 — Arm 3 side tests T1–T3 (S1 only). PRE-REGISTRATION, written before any side-test run
(timing runs only).** [Design: planning chat (Max), 10 Oct 2026.] No API calls; no rule or
prompt changed. `experiments/step5_arm3_side.py`. Rules 1–5 × seeds 0–29, S1, everything else as
C39 (Perception, sampling, A55 stop, N 3,000, 600 days). Baseline = C39 S1 (p = 0.3). Control =
C39's S1 `AlwaysNormal` runs (no decisions are made in a control, so it is the same for every
test; reused from `results/step5/arm3_runs.npz`).

- **T1 — re-decide rate (E2):** p = 0.1 and p = 1.0 per agent per day.
- **T2 — "variant A-physical" (E21):** currently-ill agents (I) keep deciding with the SAME rule,
  which cannot see illness (`run_shared_world(ill_decide=True)`). Choices (Max): staying home now
  also stops an ill agent spreading (an I agent at home leaves the force of infection);
  precautions do NOT reduce an ill agent's infectiousness (consistent with A39/A57); a newly ill
  agent keeps its last action until re-asked. Implementation choice (Claude Code, following A42):
  agents leaving I (to R or H) are reset to normal. The LLM-judgement version (new instruction
  with own_health) is deferred until after the supervisor meeting.
- **T3 — no stay-home button:** P(stay_home) is added to P(precautions) (intention kept, option
  removed). **A choice, UNSOURCED** (`Arm3Rule(merge_stay_home=True)`).

*Reported per rule and test, next to the C39 S1 baseline:* stretch (ratio of mean M3s [95% CI],
median per-seed ratio, share > ×1.5) and the aligned averaged-curve stretch (A33, per rule);
peak-I reduction; final S; **attack size = 1 − final S** (fraction of the population ever
infected, including the 10 initial cases); M1 wave count; death responsiveness (E24 as filled:
caution among S + E — in T2 too, although I agents also decide there); runs finished by day 600.

*Code and tests:* `run_shared_world(ill_decide=...)` and `Arm3Rule(merge_stay_home=...)`, both
off by default. `tests/test_arm3.py` adds 4 tests (merge never draws stay_home; default
unchanged; with everyone home and p = 1.0 the ill-decide world stops the epidemic at ≤ 12
infections; recovered agents act normal). 72 fast tests pass.

*Predictions (planning chat, Max), [Speculation]:*
- T1: p = 0.1 gives milder effects (slower reactions); p = 1.0 gives somewhat stronger effects;
  low confidence.
- T2: stronger suppression for every rule, largest for rules 1–3.
- T3: milder effects; rule 2's suppression weakens most.

*Time gate (stop if the upper-end projection exceeds 15 minutes):* timing runs (each test × each
rule × seeds 0–1, 40 runs, 16 workers): 0.26 s/run effective; per-run maximum 6.5 s (T1 p = 1.0).
Work: 600 simulations + 600 wave counts (0.58 s/run effective, C39). Projection: 2.6 + 5.8 =
**8.4 min at measured rates; 7.1 + 5.8 = 12.9 min at the upper end** (every simulation as slow
as C39's slowest single run, 11.3 s). Under 15 minutes → run.

**C41 results. [Measured facts only.]** Run 10 Oct 2026, `python experiments/step5_arm3_side.py
--sim` then `--score`; `results/step5/arm3_side_runs.npz`, `arm3_side_sim.log`,
`arm3_side_scores.{json,log}`. **Wall 6.6 min** (600 simulations 1.7 min, per run 0.5–7.1 s; 600
wave counts 4.9 min). Every run finished by day 600 (30/30 in every test). M3 defined on 30/30
everywhere. The C39 baseline rows below are recomputed from the C39 runs and equal C39 and its
addendum. Control M1 1.00. n = 30 seeds.

| rule | test | stretch [95% CI] | median | > ×1.5 | aligned stretch (n used) | peak red (SEM) | final S (paired +) | attack size | M1; > 1 wave | DR mean / median (n) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | C39 p 0.3 | ×1.475 [1.347, 1.631] | ×1.383 | 11/30 | ×1.435 (30) | 39.6% (−18.7) | 0.298 (+0.239) | 0.702 | 1.03; 1/30 | +0.922 / +0.935 (30) |
| 1 | T1 p 0.1 | ×1.196 [1.159, 1.236] | ×1.191 | 1/30 | ×1.217 (30) | 29.8% (−23.6) | 0.263 (+0.205) | 0.737 | 1.07; 2/30 | +0.887 / +0.902 (30) |
| 1 | T1 p 1.0 | ×1.646 [1.542, 1.770] | ×1.609 | 21/30 | ×1.696 (30) | 47.9% (−22.8) | 0.321 (+0.263) | 0.679 | 1.17; 5/30 | +0.912 / +0.924 (30) |
| 1 | T2 ill decide | ×1.712 [1.513, 1.916] | ×1.544 | 17/30 | ×1.565 (30) | 53.9% (−21.7) | 0.456 (+0.397) | 0.544 | 1.17; 4/30 | +0.907 / +0.914 (30) |
| 1 | T3 no home | ×1.289 [1.250, 1.335] | ×1.255 | 1/30 | ×1.304 (30) | 25.1% (−20.2) | 0.153 (+0.094) | 0.847 | 1.07; 1/30 | +0.913 / +0.927 (30) |
| 2 | C39 p 0.3 | ×0.986 [0.778, 1.228] | ×0.869 | 3/30 | ×2.043 (23) | 97.7% (−113.7) | 0.983 (+0.924) | 0.018 | 1.03; 1/30 | +0.691 / +0.716 (8) |
| 2 | T1 p 0.1 | ×1.263 [1.176, 1.356] | ×1.182 | 6/30 | ×1.174 (30) | 93.3% (−91.1) | 0.929 (+0.870) | 0.071 | 1.00; 0/30 | +0.420 / +0.438 (23) |
| 2 | T1 p 1.0 | ×0.863 [0.678, 1.069] | ×0.842 | 1/30 | ×0.783 (4) | 98.5% (−116.0) | 0.992 (+0.933) | 0.008 | 1.03; 1/30 | +0.772 / +0.772 (1) |
| 2 | T2 ill decide | ×0.443 [0.354, 0.556] | ×0.383 | 1/30 | ×0.391 (3) | 98.2% (−114.3) | 0.991 (+0.932) | 0.009 | 1.00; 0/30 | +0.777 / +0.787 (3) |
| 2 | T3 no home | **×2.849 [2.740, 2.967]** | ×2.828 | **30/30** | ×2.826 (30) | 71.4% (−56.2) | 0.383 (+0.324) | 0.617 | 1.03; 1/30 | +0.801 / +0.824 (30) |
| 3 | C39 p 0.3 | ×1.699 [1.600, 1.830] | ×1.614 | 18/30 | ×1.696 (30) | 47.5% (−34.1) | 0.292 (+0.233) | 0.708 | 1.07; 1/30 | +0.928 / +0.931 (30) |
| 3 | T1 p 0.1 | ×1.367 [1.329, 1.408] | ×1.326 | 4/30 | ×1.348 (30) | 37.8% (−36.7) | 0.271 (+0.212) | 0.729 | 1.03; 1/30 | +0.891 / +0.904 (30) |
| 3 | T1 p 1.0 | ×1.781 [1.677, 1.897] | ×1.689 | 24/30 | ×1.783 (30) | 48.5% (−30.0) | 0.274 (+0.216) | 0.726 | 1.07; 2/30 | +0.952 / +0.954 (30) |
| 3 | T2 ill decide | ×1.958 [1.815, 2.108] | ×1.833 | 26/30 | ×1.957 (30) | 57.4% (−36.6) | 0.368 (+0.310) | 0.632 | 1.10; 3/30 | +0.923 / +0.934 (30) |
| 3 | T3 no home | ×1.364 [1.330, 1.398] | ×1.375 | 2/30 | ×1.348 (30) | 28.3% (−27.8) | 0.150 (+0.091) | 0.850 | 1.00; 0/30 | +0.892 / +0.896 (30) |
| 4 | C39 p 0.3 | ×1.085 [1.074, 1.094] | ×1.087 | 0/30 | ×1.087 (30) | 6.3% (−19.5) | 0.075 (+0.017) | 0.925 | 1.10; 2/30 | +0.262 / +0.280 (30) |
| 4 | T1 p 0.1 | ×1.043 [1.031, 1.054] | ×1.043 | 0/30 | ×1.043 (30) | 4.3% (−18.1) | 0.076 (+0.018) | 0.924 | 1.00; 0/30 | +0.627 / +0.653 (30) |
| 4 | T1 p 1.0 | ×1.095 [1.083, 1.106] | ×1.087 | 0/30 | ×1.087 (30) | 8.0% (−22.1) | 0.074 (+0.015) | 0.926 | 1.03; 1/30 | +0.110 / +0.094 (30) |
| 4 | T2 ill decide | ×1.102 [1.090, 1.114] | ×1.091 | 0/30 | ×1.087 (30) | 8.1% (−20.3) | 0.081 (+0.022) | 0.919 | 1.03; 1/30 | +0.252 / +0.228 (30) |
| 4 | T3 no home | ×1.053 [1.044, 1.061] | ×1.043 | 0/30 | ×1.043 (30) | 4.6% (−19.9) | 0.071 (+0.012) | 0.929 | 1.00; 0/30 | +0.243 / +0.251 (30) |
| 5 | C39 p 0.3 | ×1.180 [1.165, 1.195] | ×1.174 | 0/30 | ×1.217 (30) | 15.1% (−25.6) | 0.092 (+0.033) | 0.908 | 1.03; 1/30 | +0.171 / +0.140 (30) |
| 5 | T1 p 0.1 | ×1.151 [1.136, 1.166] | ×1.136 | 0/30 | ×1.174 (30) | 13.2% (−29.8) | 0.099 (+0.040) | 0.901 | 1.00; 0/30 | +0.680 / +0.732 (30) |
| 5 | T1 p 1.0 | ×1.167 [1.152, 1.181] | ×1.174 | 0/30 | ×1.174 (30) | 14.4% (−19.9) | 0.086 (+0.028) | 0.914 | 1.00; 0/30 | −0.033 / −0.040 (30) |
| 5 | T2 ill decide | ×1.252 [1.234, 1.269] | ×1.250 | 0/30 | ×1.261 (30) | 20.4% (−26.0) | 0.108 (+0.049) | 0.893 | 1.03; 1/30 | +0.225 / +0.252 (30) |
| 5 | T3 no home | ×1.108 [1.096, 1.120] | ×1.108 | 0/30 | ×1.130 (30) | 9.6% (−19.9) | 0.077 (+0.019) | 0.923 | 1.00; 0/30 | +0.091 / +0.091 (30) |

*Predictions (Max) vs outcome (facts against each; no verdict beyond the stated direction):*
- T1 p = 0.1 milder: peak reduction lower than baseline for 5/5 rules; final S lower for rules
  1–3, slightly higher for rules 4 (0.076 vs 0.075) and 5 (0.099 vs 0.092); stretch lower for
  rules 1, 3, 4, 5, higher for rule 2 (×1.263 vs ×0.986, larger epidemics: attack 0.071 vs 0.018).
- T1 p = 1.0 somewhat stronger: peak reduction higher for rules 1–4, lower for rule 5 (14.4 vs
  15.1%); final S higher for rules 1–2, lower for rules 3–5; stretch higher for rules 1, 3, 4,
  lower for rules 2 and 5.
- T2 stronger suppression for every rule: **peak reduction and final S higher for 5/5 rules.**
  Gain in final S: rule 1 +0.158, rule 3 +0.077, rule 5 +0.016, rule 2 +0.009, rule 4 +0.006;
  gain in peak reduction (points): 1 +14.3, 3 +9.9, 5 +5.3, 4 +1.8, 2 +0.5 (rule 2 starts at
  97.7%). So the largest gains are rules 1 and 3, not rule 2.
- T3 milder: **peak reduction and final S lower for 5/5 rules.** Rule 2 changes most (peak
  reduction 97.7 → 71.4%, final S 0.983 → 0.383), and its stretch becomes the largest measured
  in this project (×2.849, 30/30 runs > ×1.5).
- Death responsiveness (not predicted): at p = 0.1, rules 4 and 5 rise to +0.627 / +0.680 (from
  +0.262 / +0.171); at p = 1.0 they fall to +0.110 / −0.033.

**C42 — E23 plateau-reachability check. A CAPABILITY TEST, NOT AN ARM. PRE-REGISTRATION,
written before any step is run.** [Design: planning chat (Max), 10 Oct 2026.] No API calls; no
arm, rule or prompt changed. `experiments/step6_plateau_check.py`; outputs `results/step6/`.
Purpose: whether a Weitz-style plateau can occur in the shared world (A37–A39) when healthy
agents stay home in response to deaths.

*Test rule (test case only):* Weitz's g = 1/(1 + (δ/δ_c)^k), k = 2 (figseir_Hlong_k2D.m). Stay
home is one-sided (A39) and ill agents do not decide (A38), so each never-ill agent (S or E)
stays home with probability q = 1 − g; precautions unused. δ and δ_c in deaths per day in the
whole town (Weitz's N·δ_c; `model.run_weitz_behaviour`'s convention). **δ_c is CHOSEN to obtain
a plateau — allowed here because this is a reachability test, not a model of behaviour.**

*Choice rule for δ_c (fixed before Step A):* first candidate = Weitz's own per-capita value
Dcrit = 0.5×10⁻⁵ per day (figseir_Hdel_k2.m; K1/K2, C29) scaled to N = 3,000: **N·δ_c = 0.015
deaths/day**. It is used if Step A shows a plateau with it (A's criterion below). Otherwise the
largest value on the grid {0.005, 0.015, 0.05, 0.15, 0.5, 1.5, 5} that does. The whole grid is
reported for context. The same δ_c is used in B, C and C2.

- **A (equations):** Weitz model B ODE with this g; N = 3,000; S1 (R0 3, latent 2 d, infectious
  6 d, T_H 14); f_D = the frozen population's mean IFR 0.009718 (B–C2 use per-agent f_D, whose
  population mean this is; Weitz's 0.01 would differ from the ABM); I(0) = 10/N, as the ABM;
  δ = γ_H·N·H. Control: the same ODE without behaviour. **A's plateau criterion:** T10–90 stretch
  ≥ ×10 against the no-behaviour ODE, or E + I ≥ 1 person at day 600 ("still active").
- **B (ideal):** shared world, N = 3,000, S1, seeds 0–29; δ = n_H/T_H (Weitz's own, zero lag);
  q recomputed and every never-ill agent's action redrawn each sub-step (new test-only mode
  `"substep"` in `run_shared_world`; never used by an arm; all 72 fast tests still pass).
- **C (arms' real constraints):** same δ_c; δ = the perceived signal, the 28-day mean of 70%-
  reported deaths (A24/A25); decisions once per day at the start of the day, p = 1.0 (everyone);
  A55 stop.
- **C2:** as C with p = 0.3.
Controls for B, C, C2: `AlwaysNormal` in the same world, same seeds (= C39's S1 control).

*Reported for A, B, C, C2:* δ_c; stretch (ratio of mean T10–90 [95% CI, 1,000 paired bootstrap
resamples, seed 20261005], median per-seed ratio, share > ×1.5); peak-I reduction; final S;
attack size (1 − final S); M1 wave count (EpidemicKabu, kernel 18); runs still active at day 600
(E + I > 0). For runs still active, T10–90 is computed on cumulative incidence up to day 600 and
is a lower bound (A35: truncated). One example curve per step against its control: **seed 0**
(fixed here, not chosen after looking), daily incidence on a log-type axis.

*Pass mark for "plateau reachable" (Max):* Step B stretch ≥ ×10, OR a majority of runs (> 15/30)
still active at day 600 with peak reduction ≥ 80%.

*Predictions (planning chat, Max), [Speculation]:* B reproduces a plateau close to A (low-medium
confidence; small-count noise may break it at N = 3,000). C is much weaker than B because of the
delayed signal (medium confidence).

*Time gate:* stop if the upper-end projection exceeds 10 minutes (timing recorded below before
the main run).
*Step A done before timing (it decides δ_c; `results/step6/plateau_ode.{json,log}`):* N·δ_c =
0.015 meets A's criterion (see results), so **δ_c = 0.015 deaths/day** for B, C, C2. *Timing*
(each step × 4 runs, 16 workers, `plateau_timing.log`): per run control 1.0–1.1 s, B 1.6–1.9 s,
C 1.0–1.1 s, C2 0.9–1.1 s. Work: 120 simulations + 122 wave counts (0.58 s/run effective, C39).
Upper end (every simulation at twice the slowest, 3.8 s): 0.5 + 1.2 = **1.7 min** → run.

**C42 results. [Measured facts only.]** Run 10 Oct 2026, `python experiments/step6_plateau_check.py
--ode`, `--sim`, `--score`, `--plot`; `results/step6/plateau_ode.{json,log}`, `plateau_runs.npz`,
`plateau_sim.log`, `plateau_scores.{json,log}`, `plateau_examples.png`. Wall: simulations 0.2
min, wave counts 1.0 min. δ_c = **0.015 deaths/day** (N·δ_c; Weitz's per-capita Dcrit at N =
3,000), chosen by the pre-registered rule: it meets Step A's criterion.

*Step A grid (ODE, N = 3,000, S1; control T10–90 23 d, final S 0.0593, peak I 668.2):*

| N·δ_c | T10–90 (d) | stretch | peak-I red | final S | E + I at day 600 (persons) |
|---|---|---|---|---|---|
| 0.005 | 496 | ×21.57 | 97.6% | 0.855 | 5.14 (active) |
| **0.015** | **502** | **×21.83** | **94.7%** | **0.626** | **11.50 (active)** |
| 0.05 | 387 | ×16.83 | 84.8% | 0.307 | 3.27 (active) |
| 0.15 | 142 | ×6.17 | 62.1% | 0.266 | 0.00 |
| 0.5 | 33 | ×1.43 | 23.8% | 0.203 | 0.00 |
| 1.5 | 24 | ×1.04 | 4.2% | 0.084 | 0.00 |
| 5 | 23 | ×1.00 | 0.4% | 0.062 | 0.00 |

(Stretch for active rows is truncated at day 600, A35: a lower bound.)

*Results at δ_c = 0.015 (B, C, C2: n = 30 seeds; control = shared-world AlwaysNormal, T10–90
23.2 d, peak I 681.1, final S 0.0587, 0/30 active at 600, waves 1.00):*

| step | stretch [95% CI] | median | > ×1.5 | ≥ ×10 | peak-I red | final S | attack | waves (> 1) | active at 600 |
|---|---|---|---|---|---|---|---|---|---|
| A (ODE) | ×21.83 (truncated) | — | — | — | 94.7% | 0.626 | 0.374 | 4 (control 1) | yes (11.5 persons) |
| B | ×1.827 [1.198, 2.510] | ×0.764 | 11/30 | 0/30 | 71.8% (−26.2 SEM) | 0.767 ± 0.031 | 0.233 | 1.63 (12/30) | **0/30** |
| C | ×1.370 [0.760, 2.194] | ×0.652 | 5/30 | 0/30 | 53.6% (−13.3 SEM) | 0.662 ± 0.033 | 0.338 | 1.27 (5/30) | 0/30 |
| C2 | ×0.827 [0.664, 1.127] | ×0.659 | 1/30 | 0/30 | 48.3% (−12.0 SEM) | 0.630 ± 0.031 | 0.370 | 1.03 (1/30) | 0/30 |

Last day with E + I > 0, median (max): B 75.5 (220), C 69 (245), C2 67 (166); control 92.
Mean stay-home share of S while E + I > 0: B 0.616, C 0.623, C2 0.629.

**Pass mark: NOT MET.** B stretch ×1.83 < ×10, and 0/30 runs are active at day 600 (peak
reduction 71.8% < 80%).

*Arithmetic of the signal at N = 3,000 (computed):* in B one hospitalised agent gives δ = 1/14 =
0.071 deaths/day = 4.8 δ_c, so q = 0.958 (two agents: 0.989); with none, q = 0. In C one reported
death in the 28-day window gives a signal of 0.7/28 = 0.025, q = 0.735. The ODE plateau runs at
about 1.5–2 new infections per day (Step A curve), i.e. under one hospitalisation at a time.
The seed-0 example curves (`plateau_examples.png`) show B alternating between bursts and zero
incidence and ending by about day 85; C and C2 end by about day 70.

*Predictions (Max) vs outcome:* "B reproduces a plateau close to A" — **not as predicted** (A
×21.8 and active at 600; B ×1.83, 0/30 active). "C much weaker than B" — C is weaker than B on
every measure (stretch ×1.37 vs ×1.83, peak reduction 53.6 vs 71.8%, final S 0.662 vs 0.767);
C2 weaker again.

**C43 — C42 SUPPLEMENTARY: town-size sweep of Step B. PRE-REGISTRATION, written before the
sweep is run (one timing run per size only).** [Design: planning chat (Max), 10 Oct 2026.] A
capability test, not an arm; no API calls; no arm, rule or prompt changed.
`experiments/step6_plateau_size_sweep.py`. Step B exactly as C42 (ideal signal δ = n_H/T_H, zero
lag; every never-ill agent's action redrawn each sub-step; k = 2), S1, the SAME per-capita
δ_c = 0.5×10⁻⁵ per day, i.e. **N·δ_c = 0.05 / 0.15 / 0.5 deaths/day at N = 10,000 / 30,000 /
100,000.** Population = the frozen quota population built at each N (seed 0; mean IFR 0.009719 /
0.009719 / 0.009718), per-agent f_D. 10 seeds (0–9) per N, each with its own AlwaysNormal control
on the same seeds.

*Reported per N:* stretch (ratio of mean T10–90 [95% CI, 1,000 paired bootstrap resamples, seed
20261005], median per-seed ratio, share > ×1.5, share ≥ ×10); peak-I reduction; final S; attack
size; wave count (EpidemicKabu, kernel 18); runs still active at day 600 (T10–90 then truncated, a
lower bound); **mean number of people in H during the main phase** (main phase = days whose
end-of-day E + I > 0; daily mean of the sub-step H counts, logged by the decision function, which
already reads n_H; no change to any draw); **run-to-run SD of final S** (arm and control). One
example curve per N: seed 0 (fixed here), per 1,000 people, log-type axis. The C42 pass mark
(stretch ≥ ×10, or > half the runs active at day 600 with peak reduction ≥ 80%) is applied per N
as a description.

*Predictions (planning chat, Max), [Speculation], medium confidence:* N = 10,000 still no
plateau (jumpy, about 1 person in H); N = 30,000 borderline; N = 100,000 plateau (stretch ≥ ×10
or most runs active at day 600).

*Time gate (stop and report if the upper end exceeds 30 minutes; if so, first drop to 5 seeds
at N = 100,000):* timing, seed 0, 6 runs in parallel (`plateau_size_timing.log`): B 8.1 s
(N 10,000; last active day 302), 34.4 s (30,000; active at day 600), 90.6 s (100,000; active at
day 600); controls 3.0 / 6.6 / 30.4 s. Upper end: every run at 1.5× its size's timing, B runs at
N = 10,000 doubled for full length, ×2 for 16 parallel workers sharing memory bandwidth, the 20
N = 100,000 tasks in two rounds: about **10 min** including about 0.5 min of wave counts → run
with 10 seeds at every N.

**C43 results. [Measured facts only.]** Run 10 Oct 2026, `python experiments/step6_plateau_size_sweep.py
--sim`, `--score`, `--plot`; `results/step6/plateau_size_runs.npz`, `plateau_size_sim.log`,
`plateau_size_scores.{json,log}`, `plateau_size_examples.png`. Wall: 60 simulations 5.5 min (per
run 3.4–306.7 s; the slowest single run exceeded the 1.5× timing assumption but the batch stayed
far under the gate), 60 wave counts 0.5 min. n = 10 seeds (0–9) at every N; controls same seeds.
Stretch is truncated (a lower bound, A35) wherever runs are still active at day 600.

| | N = 10,000 | N = 30,000 | N = 100,000 |
|---|---|---|---|
| N·δ_c (deaths/day) | 0.05 | 0.15 | 0.5 |
| stretch [95% CI] | ×11.99 [7.97, 16.72] | ×19.54 [17.25, 21.26] | ×20.23 [19.46, 20.92] |
| median per-seed ratio | ×11.03 | ×20.31 | ×20.57 |
| runs > ×1.5 / ≥ ×10 | 9/10 / 5/10 | 10/10 / 10/10 | 10/10 / 10/10 |
| T10–90 arm vs control (d) | 281.7 vs 23.5 | 457.2 vs 23.4 | 475.3 vs 23.5 |
| peak-I reduction | 83.5% (−34.9 SEM) | 92.2% (−280.7 SEM) | 93.6% (−160.1 SEM) |
| final S (SD over runs) | 0.685 (0.157) | 0.613 (0.059) | 0.597 (0.026) |
| control final S (SD) | 0.0585 (0.0034) | 0.0598 (0.0027) | 0.0591 (0.0009) |
| attack size | 0.316 | 0.387 | 0.403 |
| waves (runs > 1; control) | 5.10 (8/10; 1.00) | 7.80 (10/10; 1.00) | 8.80 (10/10; 1.00) |
| runs active at day 600 | 3/10 | 9/10 | 10/10 |
| last active day, per run | 64, 92, 219, 302, 312, 369, 502, 600, 600, 600 | 315, then 600 ×9 | 600 ×10 |
| mean people in H, main phase (per-run range) | 1.22 (0.91–1.62) | 2.73 (2.41–3.11) | 8.41 (7.93–8.71) |

Standard error of mean final S at n = 10 (SD/√10): 0.050 / 0.019 / 0.008 at N = 10,000 /
30,000 / 100,000. C42 (N = 3,000, same per-capita δ_c, n = 30): final S 0.767 (SD 0.171 =
0.0313 × √30), 0/30 active at day 600, stretch ×1.83.

*C42 pass mark applied per N (description):* stretch ≥ ×10 at all three N (×12.0, ×19.5, ×20.2);
"> half active at day 600 with peak reduction ≥ 80%": N = 10,000 no (3/10), N = 30,000 yes
(9/10, 92.2%), N = 100,000 yes (10/10, 93.6%).

*Example curves (seed 0, `plateau_size_examples.png`, per 1,000 people):* N = 10,000 — bursts
separated by zero-incidence gaps, ending about day 300; N = 30,000 — continuous incidence of
roughly 0.1–3 per 1,000 per day with recurring bumps to day 600; N = 100,000 — the same with
smaller dips, about 0.1–2.5 per 1,000 per day to day 600. Control peaks at about 45 per 1,000.

*Predictions (Max) vs outcome:* N = 10,000 "still no plateau (jumpy, about 1 person in H)" — 1.22
people in H on average and bursts with gaps (seed 0), 3/10 active at day 600, but mean stretch
×12.0 (median ×11.0) meets the ×10 criterion. N = 30,000 "borderline" — **not borderline**: ×19.5,
10/10 runs ≥ ×10, 9/10 active at day 600. N = 100,000 "plateau" — **as predicted**: ×20.2, 10/10
active at day 600.

**C44 — Arm-2 cost estimate at N = 30,000 (computed in an earlier session; recorded 16 Oct 2026
as given, not recomputed). [Measured facts / computed figures.]**
- *Method:* C32's call-count method rerun at N = 30,000, 10 seeds, p = 0.3, A55 stop rule; cost
  per call $0.0000427 (C34 pilot: ~361 input tokens at $0.10/M + 13 output at $0.50/M).
- *Now (N = 3,000, 30 runs × 3 scenarios):* 3,588,962 calls (no-behaviour reference) to 4,630,971
  (arm-1 reference) = $153–$198.
- *N = 30,000, 10 runs × 3 scenarios:* 16,807,753 to 32,116,277 calls = $718–$1,371 (×4.7–6.9).
  The ratio is above 3.3 because epidemics last longer in a bigger town (asking days per run: S1
  control ~95 → 125; S2 control ~139 → 188; arm-1 S2 average 289 days; one S2 run alone needed
  4.0M calls).
- *Plateau case (assumption: arm 2 plateaus):* ~0.3 × 600 × 19,500 = 3.5M calls per run, ~105M
  for 30 runs, about $4,500. Ceiling (everyone asked every day): ~162M calls, about $6,900.
- Batch API would halve these (A63); whether batching fits the day-by-day loop is open.
- *Against the budget (A67, about $100, provisional):* arm 2 as currently designed exceeds it
  **even at N = 3,000** ($153–$198 for 90 runs, before retries), and at N = 30,000 by ×7–14
  ($718–$1,371), or ×45 in the plateau case.

**C45 — Can a plateau be reached more cheaply than N = 30,000? A CAPABILITY TEST, NOT AN ARM.
PRE-REGISTRATION, written before any Part 1 run (ODE grid not yet solved; only a reproduction
check of C42's Step A was run: the new ODE code gives ×21.83 / ×16.83 / ×6.17 at N·δ_c = 0.015 /
0.05 / 0.15, equal to C42).** [Design: planning chat (Max), 16 Oct 2026; supervisor approval to
tune, A70.] No API calls; no arm, rule or prompt changed. `experiments/step7_cheaper_plateau.py`;
outputs `results/step7/`. Test rule as C42/C43: Weitz's g = 1/(1 + (δ/δ_c)^k), k = 2; never-ill
agents (S or E) stay home with q = 1 − g; precautions unused; δ_c tuned.

*1a — Route B (higher death rate at N = 3,000).* f_D ∈ {0.025, 0.05, 0.10}: **tuning values given
by the planning chat, NOT sourced** (Weitz/Gozzi: 0.01 / 0.009718).
- **Equations:** Weitz model B ODE, S1 (R₀ 3, latent 2 d, infectious 6 d, T_H 14), N = 3,000,
  flat f_D, I(0) = 10/N, δ = γ_H·N·H (C42 Step A's code with f_D as a parameter). **Search rule
  (fixed now):** N·δ_c = the LARGEST value on the log grid 0.005 × 10^(j/20), j = 0…80 (0.005 to
  50 deaths/day, 20 points per decade) that meets C42 Step A's plateau criterion (T10–90 stretch
  ≥ ×10 against the no-behaviour ODE with the same f_D, OR E + I ≥ 1 person at day 600). The grid
  values next to the chosen one are reported. The same search is reported for f_D = 0.009718 as
  a reference (C42's grid had 0.05 meeting the criterion and 0.15 not).
- **Step B:** shared world, N = 3,000, S1, seeds 0–9, δ = n_H/T_H (zero lag), every never-ill
  agent redrawn each sub-step (mode "substep"), at the chosen δ_c. Per-agent f_D =
  IFR_10age[band] × f_D / 0.009718 (age pattern kept), capped at 1.0; capped bands reported
  (computed in advance: the largest band, 80+, gives 0.078 × 10.29 = 0.80 at f_D = 0.10, so no
  band is expected to be capped). Control: AlwaysNormal with the same f_D array, same seeds.
- **Step C, best f_D only.** Best = the f_D with the largest step-B mean stretch (ratio of mean
  T10–90); tie → the smaller f_D. Same δ_c; δ = the agents' 28-day mean of 70%-reported deaths
  (A24/A25); decisions once per day at the start of the day, p = 1.0; A55 stop. Seeds 0–9;
  control = that f_D's step-B control.

*1b — Route A (middle town size, normal death rate).* Step B at N = 15,000 and 20,000, seeds 0–9,
per-agent f_D unscaled, the same per-capita δ_c as C43 (0.5 × 10⁻⁵/day) → N·δ_c = 0.075 / 0.10.
Frozen quota population built at each N (seed 0). Own AlwaysNormal controls, same seeds.

*Reported per case:* stretch (ratio of mean T10–90 [95% CI, 1,000 paired bootstrap resamples,
seed 20261005], median per-seed ratio, runs ≥ ×10); peak-I reduction (paired SEM); final S
(mean, SD); attack size (1 − final S); runs still active at day 600 (E + I > 0; stretch then
truncated, a lower bound, A35); mean number of people in H over the main phase (days with
end-of-day E + I > 0) — for step B the daily mean of sub-step H counts (C43's measure); for
step C the end-of-day H count (step C's decision function does not see H; H = N − S − E − I − R
− cumulative deaths). No wave counts (not requested). As information only, E26's three
criteria are also reported for every C45 case (C46).

*Design note, recorded before running (Claude Code):* choosing the LARGEST δ_c that still meets
the ODE criterion places the ODE at the edge of that criterion (ODE stretch near ×10, or barely
active at day 600). Step B can therefore at best reproduce about that stretch, so a step-B result
below ×10 at that δ_c does not by itself show that a stronger plateau is unreachable at that f_D.
Reported, not changed.

*Predictions (planning chat, Max), [Speculation]:* 1a — a plateau becomes reachable at N = 3,000
for f_D = 0.05 or 0.10 in step B, weaker in step C (medium-low confidence). 1b — 20,000 reliable,
15,000 borderline (low confidence).

*Predictions (Claude Code), [Speculation]:*
- ODE: the chosen N·δ_c rises roughly in proportion to f_D (H scales with f_D, and g depends on
  H only through H/δ_c) — about 0.3 / 0.6 / 1.2 deaths/day (medium-high).
- Step B: the death signal grows with f_D (about 2.6× / 5.1× / 10.3× as many people in H), but the
  infection process on the ODE plateau still runs at the same few new infections per day as at
  f_D = 0.009718 (the ODE's incidence barely depends on f_D at matched δ_c/f_D), so stochastic
  fade-out (E + I reaching 0) is not removed. f_D = 0.10: mean stretch ≥ ×10 but at most 5/10 runs
  active at day 600 (low). f_D = 0.025: mean stretch < ×10 (medium-low).
- Step C weaker than step B on stretch and peak reduction (medium).
- 1b: N = 20,000 mean stretch ≥ ×10 with ≥ 7/10 active at day 600; N = 15,000 mean stretch ≥ ×10
  with 4–7/10 active (low; C43: ×12.0 with 3/10 active at 10,000, ×19.5 with 9/10 at 30,000).

*Time gate:* stop and report if the upper-end projection exceeds 20 minutes (timing recorded
below before the main run).
*ODE search done before timing (it fixes δ_c; `results/step7/cheaper_plateau_ode.{json,log}`):*
chosen N·δ_c = **0.2233 / 0.4456 / 0.8891** deaths/day for f_D = 0.025 / 0.05 / 0.10 (reference
f_D = 0.009718: 0.0889). *Timing* (seed 0 of each kind, 9 runs in parallel,
`cheaper_plateau_timing.log`): N = 3,000 step B 2.5–3.8 s, step C 0.9 s, control 0.6 s; N = 15,000
B 9.9 s, N = 20,000 B 15.6 s, controls 2.8–3.1 s. Upper end (every run at about 2× its timing,
×2 for 16 workers sharing memory, plus Part 2's reruns: 10 × N = 30,000 at C43's 34 s × 3 and 60
ceiling runs): about **5 min** → run.

**C45 results. [Measured facts only.]** Run 16 Oct 2026, `python experiments/step7_cheaper_plateau.py
--ode`, `--timing`, `--sim`, `--simC`, `--score`; `results/step7/cheaper_plateau_ode.{json,log}`,
`cheaper_plateau_runs.npz`, `cheaper_plateau_sim.log`, `cheaper_plateau_scores.{json,log}`. Wall:
324 ODE solves 4 s; 100 main simulations 1.1 min (per run 1.2–44.8 s); 10 step-C runs < 0.1 min.
n = 10 seeds (0–9) in every ABM case; controls same seeds.

*ODE search (S1, N = 3,000; no-behaviour T10–90 23 d).* At the chosen value, and the next grid
value up (first failing):

| f_D | chosen N·δ_c | ODE stretch | peak-I red | final S | E + I at day 600 | ODE mean H (E + I ≥ 1) | next value up: stretch, E + I at 600 |
|---|---|---|---|---|---|---|---|
| 0.009718 (reference) | 0.0889 | ×10.09 | 75.0% | 0.2827 | 0.06 | 0.64 | 0.0998: ×9.04, 0.03 |
| 0.025 | **0.2233** | ×10.35 | 75.5% | 0.2834 | 0.08 | 1.61 | 0.2506: ×9.26, 0.03 |
| 0.05 | **0.4456** | ×10.35 | 75.5% | 0.2835 | 0.08 | 3.22 | 0.5000: ×9.30, 0.03 |
| 0.10 | **0.8891** | ×10.39 | 75.6% | 0.2836 | 0.08 | 6.42 | 0.9976: ×9.30, 0.03 |

At every chosen value the criterion is met by stretch ≥ ×10, not by activity at day 600 (E + I
0.08 persons). *Scaling of f_D:* no band capped at any f_D (largest band value 0.2007 / 0.4013 /
0.8026); realised population mean f_D 0.025000 / 0.050000 / 0.099999.

*ABM results.* Stretch = ratio of mean T10–90 [95% CI]; H = mean people in H over the main phase
(step B: sub-step mean, C43's measure; step C: end-of-day count).

| case | N·δ_c | stretch [95% CI] | median | ≥ ×10 | peak-I red (SEM) | final S (SD) | attack | active at 600 | last active day, per run | H (per-run range) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1a B, f_D 0.025 | 0.2233 | ×8.10 [6.97, 9.34] | ×7.88 | 1/10 | 69.5% (−19.0) | 0.315 (0.051) | 0.685 | 0/10 | 220, 285, 308, 320, 321, 322, 333, 349, 419, 424 | 2.02 (1.63–2.53) |
| 1a B, f_D 0.05 | 0.4456 | ×9.44 [8.18, 10.78] | ×9.27 | 4/10 | 74.6% (−23.5) | 0.298 (0.039) | 0.702 | 0/10 | 295, 296, 302, 361, 378, 399, 399, 424, 445, 520 | 3.76 (2.62–4.45) |
| 1a B, f_D 0.10 | 0.8891 | ×9.57 [8.25, 10.87] | ×8.43 | 4/10 | 75.2% (−32.0) | 0.313 (0.032) | 0.687 | 0/10 | 271, 306, 306, 311, 314, 341, 415, 422, 438, 552 | 8.11 (6.26–10.18) |
| 1a C, f_D 0.10 | 0.8891 | ×0.84 [0.82, 0.87] | ×0.83 | 0/10 | 19.3% (−9.0) | 0.334 (0.045) | 0.666 | 0/10 | 79, 80, 82, 86, 87, 89, 97, 104, 105, 128 | 29.84 (18.96–37.01), end of day |
| 1b B, N = 15,000 | 0.075 | ×13.43 [8.23, 17.72] (truncated) | ×14.44 | 7/10 | 87.0% (−69.7) | 0.679 (0.132) | 0.321 | 5/10 | 78, 179, 186, 355, 455, 600 ×5 | 1.72 (1.34–2.46) |
| 1b B, N = 20,000 | 0.10 | ×16.20 [12.32, 19.78] (truncated) | ×19.20 | 7/10 | 91.6% (−122.0) | 0.662 (0.122) | 0.338 | 7/10 | 182, 254, 322, 600 ×7 | 2.04 (1.73–2.46) |

Controls: N = 3,000 final S 0.0566, T10–90 23.2 d (the same infections at every f_D: f_D only
routes I-leavers to H or R); N = 15,000 final S 0.0597, T10–90 23.5 d; N = 20,000 0.0602, 23.3 d.
Every 1a step-B run has per-seed stretch > ×1.5 (10/10 at each f_D); 1b: 9/10 (15,000), 10/10
(20,000). **Best f_D by the pre-registered rule: 0.10** (×9.57 vs ×9.44 and ×8.10).

*C42 pass mark applied as a description* (stretch ≥ ×10, or > half the runs active at day 600
with peak reduction ≥ 80%): 1a step B — not met at any f_D (×8.10 / ×9.44 / ×9.57; 0/10 active);
1b — met at N = 15,000 (×13.43; 5/10 active) and N = 20,000 (×16.20; 7/10 active, 91.6%).

*Predictions vs outcome:*
- Max, 1a: "a plateau becomes reachable at N = 3,000 for f_D = 0.05 or 0.10 in step B" — the C42
  pass mark is not met (×9.44 and ×9.57, CIs [8.18, 10.78] and [8.25, 10.87]; 4/10 runs ≥ ×10
  each; 0/10 active at day 600). The ODE at the same δ_c gives ×10.35 / ×10.39. "Weaker in step
  C" — **as predicted** (×0.84, peak reduction 19.3%).
- Max, 1b: "20,000 reliable, 15,000 borderline" — 20,000: ×16.20, 7/10 ≥ ×10, 7/10 active;
  15,000: ×13.43, 7/10 ≥ ×10, 5/10 active.
- Claude Code: chosen N·δ_c rising in proportion to f_D — proportional (0.2233 / 0.4456 / 0.8891,
  ×2.0 per doubling); the guessed values (0.3 / 0.6 / 1.2) were too high. f_D 0.10 "mean
  stretch ≥ ×10, at most 5/10 active" — **stretch wrong** (×9.57), activity 0/10. f_D 0.025
  "< ×10" — as predicted (×8.10). Step C weaker than B — as predicted. 1b: 20,000 "≥ ×10 with
  ≥ 7/10 active" — as predicted (×16.20, 7/10); 15,000 "≥ ×10 with 4–7/10 active" — as
  predicted (×13.43, 5/10).

**C46 — "Real plateau" check (E26, proposed). PRE-REGISTRATION: the definition, cases and
predictions are in E26, written before any Part 2 computation.** `experiments/step7_real_plateau_check.py`;
outputs `results/step7/real_plateau_*`.

**C46 results. [Measured facts only.]** Run 16 Oct 2026, `python experiments/step7_real_plateau_check.py
--sim`, `--score`; `results/step7/real_plateau_runs.npz`, `real_plateau_sim.log`,
`real_plateau_scores.{json,log}`. 70 reruns, 1.2 min. **Reproduction checks:** C43 N = 30,000
step B rerun — incidence bit-identical to the stored runs on 10/10 seeds; C31 ceiling reruns —
mean final S 0.40774 (S1) and 0.95254 (S2), equal to C31. C39 and arm-1 cases read from the C39
cache (`results/step5/arm3_runs.npz`); C45 cases from C45's runs.

| case | n | DR mean / median (n defined) | caution SD, mean | attack, mean | runs meeting (i) / (ii) / (iii) / all | verdict |
|---|---|---|---|---|---|---|
| **should PASS:** Weitz rule, N = 30,000 (C43 step B) | 10 | +0.187 / +0.134 (10) | 0.282 | 0.387 | 2 / 10 / 10 / 2 | **FAIL** |
| **should FAIL:** C31 ceiling (a) S1, all precautions | 30 | −0.021 / −0.019 (30, see note) | 0.000 | 0.592 | 0 / 0 / 30 / 0 | FAIL |
| **should FAIL:** C31 ceiling (c) S2, all precautions | 30 | undefined (0) | 0.000 | 0.047 | 0 / 0 / 6 / 0 | FAIL |
| **should FAIL:** C39 rule 2, S1 | 30 | +0.691 / +0.716 (8) | 0.158 | 0.017 | 8 / 30 / 0 / 0 | FAIL |
| **should FAIL:** C39 rule 2, S2 | 30 | +0.711 / +0.720 (3) | 0.174 | 0.009 | 3 / 30 / 0 / 0 | FAIL |
| **should FAIL:** C39 rule 2, S3 | 30 | +0.621 / +0.679 (5) | 0.156 | 0.018 | 5 / 30 / 0 / 0 | FAIL |
| arm 1 (CBF), S1 | 30 | +0.792 / +0.799 (30) | 0.377 | 0.856 | 30 / 30 / 30 / 30 | PASS |
| arm 1, S2 | 30 | +0.647 / +0.659 (30) | 0.360 | 0.593 | 28 / 30 / 30 / 28 | PASS |
| arm 1, S3 | 30 | +0.864 / +0.893 (30) | 0.387 | 0.891 | 30 / 30 / 30 / 30 | PASS |
| rule 1, S1 / S2 / S3 | 30 each | +0.922 / +0.866 / +0.915 (means; 30 each) | 0.187 / 0.147 / 0.186 | 0.702 / 0.422 / 0.757 | all 30/30 | PASS ×3 |
| rule 3, S1 / S2 / S3 | 30 each | +0.928 / +0.901 / +0.933 | 0.138 / 0.083 / 0.137 | 0.708 / 0.478 / 0.737 | all 30/30 | PASS ×3 |
| rule 4, S1 | 30 | +0.262 / +0.280 (30) | 0.045 | 0.925 | 13 / 4 / 30 / 4 | FAIL |
| rule 4, S2 | 30 | +0.481 / +0.489 (30) | 0.016 | 0.784 | 24 / 0 / 30 / 0 | FAIL |
| rule 4, S3 | 30 | −0.005 / +0.008 (30) | 0.043 | 0.926 | 2 / 3 / 30 / 0 | FAIL |
| rule 5, S1 | 30 | +0.171 / +0.140 (30) | 0.034 | 0.908 | 8 / 0 / 30 / 0 | FAIL |
| rule 5, S2 | 30 | +0.380 / +0.367 (30) | 0.019 | 0.746 | 19 / 0 / 30 / 0 | FAIL |
| rule 5, S3 | 30 | −0.053 / −0.094 (30) | 0.034 | 0.910 | 1 / 0 / 30 / 0 | FAIL |
| C45 1a step B, f_D 0.025 / 0.05 / 0.10 | 10 each | +0.554 / +0.678 / +0.677 (10 each) | 0.269 / 0.254 / 0.237 | 0.685 / 0.702 / 0.687 | all 10/10 | PASS ×3 |
| C45 1a step C, f_D 0.10 | 10 | +0.996 / +0.996 (10) | 0.380 | 0.666 | 10 / 10 / 10 / 10 | PASS |
| C45 1b step B, N = 15,000 | 10 | +0.288 / +0.211 (10) | 0.344 | 0.321 | 3 / 10 / 9 / 2 | FAIL |
| C45 1b step B, N = 20,000 | 10 | +0.146 / +0.135 (10) | 0.311 | 0.338 | 1 / 10 / 10 / 1 | FAIL |

(Rule 1 and 3 rows: DR means listed per scenario; every run meets every criterion.)

**Known-case validation: one should-PASS case lands on the wrong side.** Weitz's rule at N =
30,000 (C43) FAILs, on criterion (i) only: death responsiveness +0.187 mean (2/10 runs ≥ 0.3),
while (ii) and (iii) hold on 10/10 runs. Reported; **the thresholds were NOT adjusted.** All
should-FAIL cases FAIL: the ceiling cases on (i) and (ii) (S2 also on (iii)), rule 2 on (iii) in
all three scenarios (and on (i) for most runs).

*Data-correctness note (E24 implementation), measured:* in the C31 ceiling S1 runs the caution
share is constant up to floating-point rounding (largest spread on active days 3.3 × 10⁻¹⁶,
from S-fraction × N not being an exact integer, max error 2.3 × 10⁻¹³). E24's code
(`step5_arm3_runs.death_resp`, an exact `ptp == 0` test) therefore treats the series as
non-constant and returns a Spearman value on 30/30 runs (−0.021 mean) instead of "undefined". No
verdict changes (the runs fail (i) and (ii) either way). In the C39 cache, 0 of 780 runs have a
spread in (0, 10⁻⁹), so no C39 value is affected. Not fixed (the E24 code is unchanged).

*Predictions (Claude Code, E26) vs outcome:* ceiling "SD exactly 0 and DR undefined on every
run" — SD 0 (to rounding) in both; DR undefined on 30/30 in S2, **but "defined" on 30/30 in S1**
(the rounding note above). Rule 2 FAILs (iii) in all three — as predicted. C43 N = 30,000 meets
(ii) and (iii) — as predicted; (i) given ~50% — failed (+0.187). Arm 1 PASSes in S1–S3 — as
predicted. Rules 1 and 3 PASS — as predicted. Rules 4 and 5 FAIL in S1 and S3 on (i) — FAIL in
S1 and S3, on (i) and also on (ii) (caution SD 0.034–0.045); they also FAIL in S2, on (ii).

**C47–C50 — Step 8. PRE-REGISTRATION, written before any step-8 run, including the 8b equations.**
[Design: planning chat (Max), 16 Oct 2026.] Capability tests and measure revisions, not arms; no
API calls; no arm, rule or prompt changed. `experiments/step8_plateau_followup.py` (reuses the
step-7 code); outputs `results/step7/step8_*`. Test rule as C42/C43/C45 (Weitz's g, k = 2,
never-ill agents stay home with q = 1 − g). n = 10 seeds (0–9) per case unless stated; each case
compared with its own AlwaysNormal control on the same seeds. Reported per case as C45 (stretch
[95% CI], median, runs ≥ ×10; peak-I reduction; final S; attack size; runs active at day 600;
mean people in H over the main phase) and as C46 (E26 criteria, in C50). **Pass mark for 8a and
8b cases: C42's** (stretch ≥ ×10, OR more than half the runs active at day 600 with peak
reduction ≥ 80%), applied per case.

*Code change (8c), made before any step-8 run:* the cautious share is now computed from whole
agents — deciders = Σ `S_by_action` + Σ `E_by_action`, cautious = the precautions + stay-home
counts (arm 1: `S_by_action[precautions]`) — in `step5_arm3_runs.run_one`,
`step7_cheaper_plateau.run_one` and `step7_real_plateau_check.run_ceiling`, replacing
S-fraction × N + E. `step7_cheaper_plateau.run_one` also accepts an optional window length
(default 28, unchanged) and now records daily deaths.

**C47 (8a) — Real information at larger towns.** Step C (δ = the agents' own mean of
70%-reported deaths; decisions once per day at the start of the day, p = 1.0; A55 stop) at
N = 15,000 / 20,000 / 30,000, normal per-agent f_D, C43's per-capita δ_c (N·δ_c = 0.075 / 0.10
/ 0.15), 28-day mean (A24). At N = 30,000 also the same with a **7-DAY mean — a test of
reverting A24 at large N** (the world's `window` = 7; nothing else changed). Controls: one
AlwaysNormal run per N and seed (no decisions, so the window does not affect it).
*Predictions (Max), [Speculation], medium-low confidence:* the 28-day step C fails the C42 pass
mark at all three sizes; the 7-day version does better.
*Predictions (Claude Code), [Speculation]:* 28-day step C fails at all three sizes with mean
stretch below ×3 (medium; C42 step C at N = 3,000 gave ×1.37 and C45 step C ×0.84). The 7-day
version has a larger stretch and peak reduction than the 28-day one at N = 30,000 (medium-low)
but does not reach ×10 (low).

**C48 (8b) — Route B retry at half the edge δ_c.** N = 3,000, f_D ∈ {0.05, 0.10} (IFR_10age
scaled as C45, no band capped). **Rule (recorded now): N·δ_c = half the C45 edge value**, i.e.
0.4456 / 2 = 0.2228 (f_D 0.05) and 0.8891 / 2 = 0.4446 (f_D 0.10). Equations first (C45's ODE:
stretch, peak reduction, final S, E + I at day 600), then step B and step C (as C45) at those
values. Controls as C45 (same f_D array, same seeds).
*Predictions (Claude Code), [Speculation]:* ODE — about ×18 and still active at day 600 (high;
the C45 grid point 0.2233 at f_D 0.05 gave ×18.43, 5.94 persons). Step B — mean stretch ≥ ×10 at
both f_D (medium-low) but at most half the runs active at day 600, because the plateau now runs
at fewer infections per day and fades out (low). Step C fails the pass mark at both f_D, stretch
below ×2 (medium).

**C49 (8c) — E24 rounding fix.** Pass mark (Claude Code's operationalisation of "no C39 verdict
changes"): on the C39 cache converted to whole agents (cautious = rint(caution × (S·N + E)),
deciders = rint(S·N) + E — exact, since both are integers; the conversion is checked against
fresh reruns of 5 C39 runs with the fixed code), (a) no run changes between defined and
undefined death responsiveness, (b) no per-run value changes by more than 10⁻⁹, (c) no E26
verdict on a C39 case changes (C50 reports both the original and the revised criterion with the
fix). *Prediction (Claude Code):* all three hold; the C31 ceiling S1 runs become "undefined" on
30/30 (high).

**C50 (8d) — E26 criterion (i) REVISED AFTER the C46 should-PASS case failed (not
pre-specified; recorded as such).** Revised (i): death responsiveness = the MAXIMUM over lags
L = −42 … +42 days of the Spearman correlation between `deaths_28day_mean` on day t (start of
day, as E24) and the cautious share on day t + L (end of day); L < 0 means caution leads the
signal. *Operationalisation (Claude Code, fixed now):* at each lag, pairs over days t with both
t and t + L active (end-of-day E + I > 0) and inside the run; a lag is skipped if it has < 3 pairs
or either series is constant; the run's value is the largest correlation over the remaining lags
(signed, not absolute), with its lag reported; undefined if no lag qualifies. Threshold 0.3
unchanged; (ii) and (iii), their thresholds and the majority-of-runs verdict unchanged.
Whole-agent caution (8c) throughout. For the 7-day C47 case, `deaths_28day_mean` is recomputed
from the run's daily deaths (and checked equal to the world's signal on every 28-day case).
*Fact, by construction:* the maximum over 85 lags is at least the lag-0 value, so the revised (i)
can only pass more runs than the original. Same known cases as C46: should PASS — Weitz rule
N = 30,000 (C43); should FAIL — C31 ceiling (a) S1, (c) S2; rule 2 (S1–S3). Information: arm 1
and rules 1, 3, 4, 5 (S1–S3), all C45 cases, all C47/C48 cases. **If a known case is still on
the wrong side, it is reported and nothing else is changed.**
*Predictions (Claude Code), [Speculation]:* C43 N = 30,000 PASSes the revised check, with the best
lag negative (caution leads the 28-day signal), median best lag between −35 and −10 days
(medium-low). Ceiling still FAILs ((i) undefined, (ii) SD 0) and rule 2 still FAILs on (iii)
(high). Arm 1 and rules 1, 3 PASS (high). Rules 4 and 5 still FAIL, on (ii) (high).

*Time gate:* stop if the upper-end projection exceeds 25 minutes; if so, first drop to 5 seeds at
N = 30,000.
*8b equations, run before timing (`results/step7/step8_ode.{json,log}`):* f_D 0.05, N·δ_c 0.2228:
T10–90 424 d, ×18.43, peak reduction 86.6%, final S 0.3240, E + I at day 600 5.98 persons, ODE
mean H 2.35; f_D 0.10, N·δ_c 0.4446: 425 d, ×18.48, 86.6%, 0.3243, 6.03 persons, H 4.69.
*Timing* (seed 0 of each of 13 kinds, 16 workers, `step8_timing.log`): step C N = 15,000 22.2 s,
20,000 6.3 s, 30,000 18.4 s (28-day) and 36.2 s (7-day, active to day 600); controls 6.0–9.6 s;
N = 3,000 runs 1.3–9.3 s. Upper end (each run at 1.5× the slowest full-length timing of its kind,
×2 for 16 workers sharing memory, plus scoring and the 8c reruns): about **9 min** → run with 10
seeds everywhere.

**C47–C50 results. [Measured facts only.]** Run 16 Oct 2026, `python experiments/step8_plateau_followup.py
--ode`, `--timing`, `--sim`, `--score`, `--e24`, `--e26`; `results/step7/step8_runs.npz`,
`step8_{ode,timing,sim,scores,e24,e26}.{json,log}`. 130 simulations 1.7 min (per run 1.1–65.1 s).
n = 10 seeds per ABM case.

*C47 (8a) and C48 (8b), C45's measures* (H: step B = sub-step mean over the main phase; step C =
end-of-day count):

| case | N·δ_c | stretch [95% CI] | median | ≥ ×10 | peak-I red (SEM) | final S (SD) | attack | active at 600 | H (range) | C42 pass mark |
|---|---|---|---|---|---|---|---|---|---|---|
| 8a C 28-day, N = 15,000 | 0.075 | ×4.07 [0.88, 8.51] (truncated) | ×0.78 | 2/10 | 74.3% (−25.7) | 0.730 (0.140) | 0.270 | 1/10 | 3.68 (1.47–6.41) | NOT MET |
| 8a C 28-day, N = 20,000 | 0.10 | ×3.25 [0.72, 7.34] | ×0.80 | 1/10 | 69.1% (−20.6) | 0.707 (0.124) | 0.293 | 0/10 | 7.13 (2.78–13.94) | NOT MET |
| 8a C 28-day, N = 30,000 | 0.15 | ×4.21 [0.73, 8.72] (truncated) | ×0.75 | 1/10 | 68.8% (−25.9) | 0.685 (0.115) | 0.315 | 1/10 | 9.11 (4.10–14.75) | NOT MET |
| **8a C 7-DAY, N = 30,000** | 0.15 | **×20.03 [19.28, 20.83]** (truncated) | ×20.27 | **10/10** | 84.8% (−50.9) | 0.459 (0.024) | 0.541 | **10/10** | 3.50 (3.06–4.19) | **MET** |
| 8b B, f_D 0.05 | 0.2228 | ×10.94 [7.01, 14.24] | ×13.61 | 7/10 | 82.2% (−24.0) | 0.492 (0.208) | 0.508 | 0/10 | 3.24 (2.16–4.80) | MET (stretch) |
| 8b C, f_D 0.05 | 0.2228 | ×2.47 [0.77, 5.02] | ×0.80 | 1/10 | 45.2% (−13.0) | 0.506 (0.101) | 0.494 | 0/10 | 9.07 (2.89–12.75) | NOT MET |
| 8b B, f_D 0.10 | 0.4446 | ×13.13 [10.33, 15.86] (truncated) | ×14.05 | 7/10 | 84.6% (−41.7) | 0.405 (0.112) | 0.595 | 1/10 | 5.80 (4.08–7.65) | MET (stretch) |
| 8b C, f_D 0.10 | 0.4446 | ×1.27 [0.77, 2.24] | ×0.80 | 0/10 | 43.2% (−13.1) | 0.516 (0.059) | 0.484 | 0/10 | 21.91 (10.38–28.74) | NOT MET |

Last active day per run: 8a 28-day N = 15,000: 71, 77, 80, 83, 91, 94, 103, 191, 327, 600;
20,000: 82, 83, 84, 88, 90, 90, 102, 112, 210, 572; 30,000: 86, 89, 91, 99, 102, 105, 115, 207,
309, 600; 7-day: 600 ×10. 8b B f_D 0.05: 70, 129, 147, 435, 436, 478, 480, 495, 554, 581; f_D
0.10: 186, 246, 284, 448, 482, 484, 505, 568, 579, 600; step C: all ≤ 405 (f_D 0.05), ≤ 204
(0.10). Controls: T10–90 23.2–23.5 d; final S 0.0566 (N = 3,000), 0.0597 / 0.0602 / 0.0598 (N =
15,000 / 20,000 / 30,000). In the three 28-day step-C cases the mean stretch is carried by 1–3
runs (median per-seed ratio ×0.75–0.80, i.e. most runs end SOONER than their control) while peak
reduction is 69–74% and final S 0.68–0.73.

*C49 (8c), E24 rounding fix:* the conversion of the C39 cache equals fresh reruns with the fixed
code on 5/5 checked runs (arm1 S1 s0, rule1 S1 s0, rule2 S2 s3, rule4 S3 s7, supp_rule3 S1 s5;
incidence identical on all 5); largest distance of a recovered count from a whole number
2.3 × 10⁻¹³. Over the 27 C39 configs (780 runs): (a) **0 runs change between defined and
undefined — met**; (b) **largest per-run change in death responsiveness 6.4 × 10⁻⁴ — NOT met (the
pre-set bound was 10⁻⁹)**: rounding noise split rank ties in the caution series. Config means
change by at most 2.7 × 10⁻⁵ (rule 4 S3 −0.005391 → −0.005418), so every DR value printed in C39,
C40 and C46 (3 decimals) is unchanged; (c) **no E26 verdict on a C39 case changes — met** (C50,
"orig" column). The C31 ceiling S1 runs are now "undefined" on 30/30 (C46: "defined", −0.021).
*Correction made after the pre-registration (C50 scoring):* the step-8 signal recomputed from
daily deaths differed from the world's signal only on days after a run had ended (the world stops
updating it; max difference on active days 3.2 × 10⁻¹⁵), so the pre-set equality check first read
0/7. It now compares active days only (7/7 equal); the 28-day cases use the world's own signal and
the 7-day case uses the recomputed signal rounded to 12 decimals. In the first pass that same
~10⁻¹⁵ noise moved four step-8 values in the third decimal (largest: 8b step B f_D 0.05, mean DR
lag-0 +0.335 → +0.341); no verdict changed; every other row was identical
(`step8_e26_first.log` kept).

*C50 (8d), revised E26 criterion (i) (max over lags −42…+42 d; whole-agent caution).* Best lag L:
caution on day t + L vs signal on day t; L < 0 = caution leads.

| case | n | max-lag DR mean / median (n def) | best lag, median [range] | lag-0 DR mean | caution SD | attack | runs meeting (i-rev) / (i-lag 0) / (ii) / (iii) | verdict revised (original) |
|---|---|---|---|---|---|---|---|---|
| **should PASS:** Weitz rule N = 30,000 (C43) | 10 | +0.504 / +0.494 (10) | −14 [−21, −9] | +0.187 | 0.282 | 0.387 | 10 / 2 / 10 / 10 | **PASS** (FAIL) |
| **should FAIL:** C31 ceiling (a) S1 | 30 | undefined (0) | — | undefined | 0.000 | 0.592 | 0 / 0 / 0 / 30 | FAIL (FAIL) |
| **should FAIL:** C31 ceiling (c) S2 | 30 | undefined (0) | — | undefined | 0.000 | 0.047 | 0 / 0 / 0 / 6 | FAIL (FAIL) |
| **should FAIL:** rule 2, S1 | 30 | +0.832 / +0.830 (8) | +2 [−40, +8] | +0.691 | 0.158 | 0.017 | 8 / 8 / 30 / 0 | FAIL (FAIL) |
| **should FAIL:** rule 2, S2 | 30 | +0.823 / +0.807 (3) | −10 [−28, +10] | +0.711 | 0.174 | 0.009 | 3 / 3 / 30 / 0 | FAIL (FAIL) |
| **should FAIL:** rule 2, S3 | 30 | +0.836 / +0.826 (5) | +4 [−40, +9] | +0.621 | 0.156 | 0.018 | 5 / 5 / 30 / 0 | FAIL (FAIL) |
| arm 1, S1 / S2 / S3 | 30 each | +0.938 / +0.899 / +0.947 | +12 / +18 / +10 | +0.792 / +0.647 / +0.864 | 0.38 / 0.36 / 0.39 | 0.86 / 0.59 / 0.89 | 30, 30, 30 meet all | PASS ×3 (PASS ×3) |
| rule 1, S1 / S2 / S3 | 30 each | +0.933 / +0.891 / +0.923 | +1 / +2.5 / +1 | +0.922 / +0.866 / +0.915 | 0.19 / 0.15 / 0.19 | 0.70 / 0.42 / 0.76 | 30 meet all, each | PASS ×3 (PASS ×3) |
| rule 3, S1 / S2 / S3 | 30 each | +0.940 / +0.919 / +0.942 | +1 / +2 / +1 | +0.928 / +0.901 / +0.933 | 0.14 / 0.08 / 0.14 | 0.71 / 0.48 / 0.74 | 30 meet all, each | PASS ×3 (PASS ×3) |
| rule 4, S1 / S2 / S3 | 30 each | +0.881 / +0.852 / +0.835 | −21.5 / −20.5 / −28 | +0.262 / +0.481 / −0.005 | 0.045 / 0.016 / 0.043 | 0.93 / 0.78 / 0.93 | (i-rev) 30/30 each; (ii) 4 / 0 / 3; all 4 / 0 / 3 | FAIL ×3 (FAIL ×3) |
| rule 5, S1 / S2 / S3 | 30 each | +0.839 / +0.774 / +0.849 | −24 / −26 / −31.5 | +0.171 / +0.380 / −0.053 | 0.034 / 0.019 / 0.034 | 0.91 / 0.75 / 0.91 | (i-rev) 30/30 each; (ii) 0 each | FAIL ×3 (FAIL ×3) |
| C45 1a B, f_D 0.025 / 0.05 / 0.10 | 10 each | +0.772 / +0.846 / +0.876 | −14.5 / −12 / −14 | +0.554 / +0.678 / +0.677 | 0.27 / 0.25 / 0.24 | 0.69 / 0.70 / 0.69 | 10 meet all, each | PASS ×3 (PASS ×3) |
| C45 1a C, f_D 0.10 | 10 | +0.996 | 0 | +0.996 | 0.380 | 0.666 | 10 / 10 / 10 / 10 | PASS (PASS) |
| C45 1b B, N = 15,000 | 10 | +0.516 / +0.474 | −13 [−15, +14] | +0.288 | 0.344 | 0.321 | 10 / 3 / 10 / 9 | PASS (FAIL) |
| C45 1b B, N = 20,000 | 10 | +0.455 / +0.458 | −15.5 [−29, −9] | +0.146 | 0.311 | 0.338 | 9 / 1 / 10 / 10 | PASS (FAIL) |
| 8a C 28-day, N = 15,000 / 20,000 / 30,000 | 10 each | +0.995 / +0.998 / +0.998 | 0 / 0 / 0 | same | 0.39 / 0.41 / 0.40 | 0.27 / 0.29 / 0.32 | 10 meet all, each | PASS ×3 (PASS ×3) |
| 8a C 7-day, N = 30,000 | 10 | +0.702 / +0.701 | −10 [−14, −5] | +0.612 | 0.341 | 0.541 | 10 / 10 / 10 / 10 | PASS (PASS) |
| 8b B, f_D 0.05 / 0.10 | 10 each | +0.681 / +0.698 | −15 / −15 | +0.341 / +0.365 | 0.27 / 0.24 | 0.51 / 0.60 | (i-rev) 10, 10; (i-lag 0) 7, 6; all others 10 | PASS ×2 (PASS ×2) |
| 8b C, f_D 0.05 / 0.10 | 10 each | +0.996 / +0.994 | 0 / 0 | same | 0.38 / 0.39 | 0.49 / 0.48 | 10 meet all, each | PASS ×2 (PASS ×2) |

**Known-case validation under the revised (i): every known case is on its expected side** —
C43 N = 30,000 PASSes (10/10 runs meet all three; best lag −14 d median), the ceiling cases FAIL
((i) undefined, (ii) SD 0; S2 also (iii)), rule 2 FAILs on (iii) in S1–S3. Other measured facts:
under the revised (i), rules 4 and 5 meet (i) on 30/30 runs in every scenario (max-lag DR
0.77–0.88, best lags −20.5 to −31.5 d; at lag 0: 1–24 runs) and FAIL only on (ii); arm 1's best
lag is positive (+10 to +18 d: caution lags the signal), rules 1 and 3 at +1 to +2.5 d, every
Weitz-rule step-B case negative (−10 to −15.5 d). The three 28-day step-C cases of C47 and the
step-C cases of C45/C48 PASS E26 (both versions) while not meeting the C42 pass mark (median
per-seed stretch ×0.75–0.83).

*Predictions vs outcome:*
- C47, Max: 28-day step C fails at all three sizes — **as predicted**; the 7-day version does
  better — **as predicted** (×20.03 vs ×4.21; 10/10 vs 1/10 active). Claude Code: 28-day mean
  stretch below ×3 — **wrong** (×4.07 / ×3.25 / ×4.21; medians ×0.75–0.80); 7-day better — as
  predicted; 7-day does not reach ×10 — **wrong** (×20.03).
- C48, Claude Code: ODE about ×18 and active — as predicted (×18.43 / ×18.48; 5.98 / 6.03 persons).
  Step B mean stretch ≥ ×10 at both f_D — as predicted (×10.94, ×13.13); at most half active —
  as predicted (0/10, 1/10). Step C fails at both — as predicted; "below ×2" — **wrong at f_D
  0.05** (×2.47), right at 0.10 (×1.27).
- C49, Claude Code: (a) and (c) hold — as predicted; (b) — **wrong** (6.4 × 10⁻⁴ > 10⁻⁹); ceiling
  S1 undefined on 30/30 — as predicted.
- C50, Claude Code: C43 PASSes with a negative median best lag between −35 and −10 d — as
  predicted (−14). Ceiling and rule 2 FAIL — as predicted. Arm 1, rules 1 and 3 PASS — as
  predicted. Rules 4 and 5 FAIL on (ii) — as predicted (they now meet the revised (i)).

**C51 — Step 9: the 7-day signal at smaller towns and with a deadlier disease. A CAPABILITY TEST,
NOT AN ARM. PRE-REGISTRATION, written before any step-9 run (timing included).** [Design:
planning chat (Max), 16 Oct 2026.] No API calls; no arm, rule or prompt changed.
`experiments/step9_7day_signal.py` (reuses `step7_cheaper_plateau.run_one` and step 8's summary
and E26 code); outputs `results/step7/step9_*`. **Every case:** step C — δ = the agents' own mean
of 70%-reported deaths over the last **7 days** (the world's `window` = 7, instead of A24's 28;
as C47's 7-day case), decisions once per day at the start of the day, p = 1.0, A55 stop; Weitz's
g, k = 2, never-ill agents stay home with q = 1 − g; S1; seeds 0–9; own AlwaysNormal control on
the same seeds.
- **9a** N = 15,000 and 20,000, normal per-agent f_D, C43's per-capita δ_c → N·δ_c 0.075 / 0.10.
- **9b** N = 3,000, f_D ∈ {0.05, 0.10} (IFR_10age scaled as C45, no band capped), N·δ_c = half the
  C45 edge, as C48: 0.2228 / 0.4446.
- **9c** N = 3,000, normal per-agent f_D, C43's per-capita δ_c → N·δ_c 0.015 (= C42's value).
*Pass mark:* C42's (stretch ≥ ×10, OR more than half the runs active at day 600 with peak
reduction ≥ 80%), per case. *Reported:* C47/C48's measures (stretch [95% CI], median, runs ≥ ×10;
peak-I reduction; final S; attack size; runs active at day 600; mean end-of-day people in H over
the main phase) plus the E26 verdict as revised in C50 (`deaths_28day_mean` recomputed from the
run's daily deaths, rounded to 12 decimals, as C50's 7-day case).
*Predictions (planning chat, Max), [Speculation], low-medium confidence:* 9a — 20,000 passes,
15,000 borderline; 9b — f_D 0.10 passes, 0.05 borderline; 9c fails.
*Predictions (Claude Code), [Speculation]:* 9a — both sizes meet the pass mark (20,000 medium-low;
15,000 low), with fewer runs active at day 600 at 15,000 than at 20,000. 9b — f_D 0.10 mean
stretch ×5–12 (borderline; low), f_D 0.05 fails (low): at N = 3,000 the 7-day window holds only a
few deaths, so the signal moves in large steps. 9c fails, stretch below ×3 (medium): one reported
death in the 7-day window gives 0.1/day = 6.7 δ_c, i.e. q ≈ 0.98, so the response is on/off (C42
arithmetic). E26: every case meets (iii) except possibly 9c (low).
*Time gate:* stop if the upper-end projection exceeds 25 minutes. *Timing* (seed 0 of each of the
10 kinds, 16 workers, `step9_timing.log`): N = 15,000 15.5 s, 20,000 24.3 s (active to day 600),
N = 3,000 1.6–4.1 s, controls 0.9–5.4 s. Upper end (every run at 1.5× the slowest of its kind, ×2
for workers sharing memory): about **3 min** → run.

**C51 results. [Measured facts only.]** Run 16 Oct 2026, `python experiments/step9_7day_signal.py
--timing`, `--sim`, `--score`; `results/step7/step9_runs.npz`, `step9_{timing,sim,scores}.log`,
`step9_scores.json`. 100 simulations 1.1 min (per run 1.1–41.5 s). n = 10 seeds per case. All
cases step C with the 7-day signal. H = mean end-of-day people in H over the main phase.

| case | N·δ_c | stretch [95% CI] | median | ≥ ×10 | peak-I red (SEM) | final S (SD) | attack | active at 600 | H (range) | C42 pass mark |
|---|---|---|---|---|---|---|---|---|---|---|
| 9a N = 15,000 | 0.075 | ×17.71 [15.21, 19.57] (truncated) | ×18.85 | 10/10 | 79.9% (−41.9) | 0.448 (0.069) | 0.552 | 8/10 | 1.92 (1.61–2.53) | **MET** |
| 9a N = 20,000 | 0.10 | ×16.86 [12.68, 19.88] (truncated) | ×19.78 | 8/10 | 76.5% (−43.6) | 0.475 (0.107) | 0.525 | 7/10 | 2.65 (2.02–3.93) | **MET** |
| 9b N = 3,000, f_D 0.05 | 0.2228 | ×10.24 [7.81, 12.79] (truncated) | ×10.40 | 6/10 | 66.1% (−18.3) | 0.375 (0.096) | 0.625 | 1/10 | 4.30 (2.88–7.37) | **MET** (stretch; CI includes values below ×10) |
| 9b N = 3,000, f_D 0.10 | 0.4446 | ×9.44 [6.65, 11.77] | ×10.17 | 5/10 | 64.0% (−23.9) | 0.400 (0.131) | 0.600 | 0/10 | 9.01 (4.30–22.06) | NOT MET |
| 9c N = 3,000, normal f_D | 0.015 | ×4.43 [2.60, 6.28] | ×4.45 | 1/10 | 44.1% (−7.2) | 0.436 (0.113) | 0.565 | 0/10 | 1.50 (0.55–3.68) | NOT MET |

Last active day per run: 9a 15,000: 339, 437, 600 ×8; 20,000: 190, 283, 589, 600 ×7; 9b f_D 0.05:
150, 187, 291, 302, 377, 430, 446, 448, 455, 600; f_D 0.10: 66, 147, 311, 329, 367, 432, 433, 442,
445, 597; 9c: 59, 84, 88, 187, 188, 217, 224, 246, 260, 455. Controls: T10–90 23.2–23.5 d; final
S 0.0566 (N = 3,000), 0.0597 (15,000), 0.0602 (20,000).

*E26 (as revised in C50):* every case PASSes, with 10/10 runs meeting all three criteria in each.
Max-lag DR mean (best lag, median [range]): 9a 15,000 +0.652 (−8 [−10, −2]); 20,000 +0.708 (−9.5
[−14, −6]); 9b f_D 0.05 +0.738 (−7 [−11, −3]); f_D 0.10 +0.845 (−10 [−16, −7]); 9c +0.672 (−12
[−21, 0]). Caution SD 0.301–0.465; attack 0.525–0.625. 9c PASSes E26 while not meeting the C42
pass mark.

*Predictions vs outcome:*
- Max: 9a 20,000 passes — **as predicted** (×16.86); 15,000 borderline — **not borderline** (×17.71,
  10/10 runs ≥ ×10, 8/10 active). 9b f_D 0.10 passes — **not met** (×9.44, CI [6.65, 11.77],
  median ×10.17); f_D 0.05 borderline — met at ×10.24 with a CI from ×7.81 to ×12.79. 9c fails —
  **as predicted** (×4.43).
- Claude Code: 9a both sizes meet — as predicted; fewer runs active at 15,000 than at 20,000 —
  **wrong** (8/10 vs 7/10). 9b f_D 0.10 ×5–12 — as predicted (×9.44); f_D 0.05 fails — **wrong**
  (×10.24, met). 9c fails — as predicted; stretch below ×3 — **wrong** (×4.43). E26 (iii) met
  everywhere — as predicted (9c attack 0.565).

**C52 — Step 10: graded-ness at N = 15,000 with the 7-day signal (10a); exact arm-2 call count
by a stub dry run (10b); step C with the 7-day signal at N = 10,000 (10c). PRE-REGISTRATION,
written before any step-10 run (timing included).** [Design: planning chat (Max), 16 Oct 2026.]
No API calls (arm 2's LLM is replaced by a fixed stub; nothing is sent anywhere); no arm, rule or
prompt changed. `experiments/step10_graded_and_calls.py`; outputs `results/step7/step10_*`.

*10a — dial test.* Shared world, S1, N = 15,000 (frozen quota population, per-agent f_D), seeds
0–9, step C with the **7-day** signal (agents' own mean of 70%-reported deaths, decisions once a
day, p = 1, A55 stop), Weitz's q = 1 − g, k = 2. Per-capita δ_c grid {1e-6, 2e-6, 5e-6, 1e-5,
2e-5, 5e-5, 1e-4, 2e-4, 3e-4, 5e-4} (N·δ_c = δ_c × 15,000). Reported: mean final S (SD) and runs
active at day 600 per grid point; **spread = max − min over grid points of the mean final S**
(C5's arithmetic, checked on C5's rows: 0.407 − 0.084 = 0.323 at N = 3,000, 0.819 − 0.080 = 0.739
at 30,000). **Pass rule (written now): GRADED if the spread over C7's range [1e-6, 3e-4] (the
nine grid points within it) ≥ 0.593.** Also reported, not used for the verdict: spread over C5's
grid {1e-6, 5e-6, 2e-5, 1e-4, 5e-4} (500×) and over C5's 20× sub-range {1e-6, 5e-6, 2e-5}.
*Recorded discrepancies (Claude Code):* (1) the instruction says "the same 20× range used in C5";
C5's grid spans 500× and C7's spread is over [1e-6, 3e-4] (300×); "20×" in C5 refers to its first
three points. C7's range is made primary because the reference values (0.629, 0.593) are C7
spreads. (2) The C5/C7 script is not in the repo, so C7's interior grid points are unknown. (3)
C5/C7 used the pilot rule (`experiments/abm.py`: two-sided stay home, every agent deciding, raw
deaths, 7-day or 28-day mean), not step C in the shared world (one-sided, never-ill agents only,
70% reporting). The comparison with 0.629 / 0.593 is therefore across different mechanisms.

*10b — exact arm-2 call count, no API.* Arm 2's decision loop in the shared world — never-ill
agents (S, E; A38/A42) re-asked with p = 0.3/day (A41), A55 stop, S1, 600 days, 28-day signal,
frozen population, per-agent f_D — with the LLM replaced by a stub returning a fixed answer, the
action drawn from the decision stream (A52/A56). One call = one agent asked; the stub is always
valid, so no retries (A61) are counted. Stubs: **A/B/C = 10/60/30** and **40/50/10** (cautious).
N = 3,000 (seeds 0–29; seeds 0–9 also reported alone), N = 10,000 and N = 15,000 (seeds 0–9).
Cost = calls × $0.0000427 (C34 measured mean, thinking OFF), with a ±30% band. S1 only (S2, S3
not counted). The stub ignores the signal, so the window length does not affect its counts.

*10c — register check, then run.* N = 10,000 has NOT been run with the step-C setup and the 7-day
signal: C1/C5/C7's N = 10,000 rows used the pilot rule (`experiments/abm.py`), C43's N = 10,000
was step B (ideal signal), and C47/C51 ran N = 15,000–30,000. So it is run exactly as C51 9a:
step C, 7-day, S1, N·δ_c = 0.05 (C43 per-capita), seeds 0–9, own AlwaysNormal control; C51's
columns; C42 pass mark; E26 as revised in C50. Included in 10b's count.

*Predictions (Claude Code), [Speculation]:* 10a — GRADED (primary spread ≥ 0.593; medium-low);
final S not monotone over the whole grid (low). 10b — stub 10/60/30 per run: N = 3,000 30k–60k
calls, N = 15,000 about 5–7× that (low; C32 control S1 29,868, arm 1 S1 36,157 per run);
cautious stub more calls than 10/60/30 at every N (medium; slower epidemic, more asking days).
10c — meets the C42 pass mark (low-medium; C43 step B at 10,000: ×12.0, 3/10 active; C51 at
15,000: ×17.7).
*Timing* (seed 0 of each of 19 kinds, 16 workers, `step10_timing.log`; no time gate was set for
this step): dial runs 6.2–23.7 s, 10c 3.8 s, controls 5.0–6.4 s, stub runs 2.2–11.7 s. Upper end
(every run at 1.5× the slowest of its kind, ×2 for workers sharing memory): about 13 min → run.

**C52 results. [Measured facts only.]** Run 16 Oct 2026, `python experiments/step10_graded_and_calls.py
--timing`, `--sim`, `--score`; `results/step7/step10_runs.npz`, `step10_calls.json`,
`step10_{timing,sim,scores}.log`, `step10_scores.json`. 130 simulations + 100 stub runs, 2.6 min.
(The first `--score` stopped on a leftover unused line in the scoring code; it was removed and
scoring rerun on the same cached runs.)

*10a — dial test, N = 15,000, step C, 7-day signal, S1, n = 10 per point (control final S 0.0597):*

| per-capita δ_c | N·δ_c | mean final S (SD) | active at day 600 |
|---|---|---|---|
| 1e-6 | 0.015 | 0.7338 (0.1172) | 2/10 |
| 2e-6 | 0.030 | 0.7082 (0.1404) | 2/10 |
| 5e-6 | 0.075 | 0.4477 (0.0691) | 8/10 |
| 1e-5 | 0.150 | 0.4142 (0.1388) | 7/10 |
| 2e-5 | 0.300 | 0.2956 (0.0130) | 4/10 |
| 5e-5 | 0.750 | 0.2696 (0.0262) | 0/10 |
| 1e-4 | 1.500 | 0.2028 (0.0257) | 0/10 |
| 2e-4 | 3.000 | 0.1093 (0.0114) | 0/10 |
| 3e-4 | 4.500 | 0.0831 (0.0077) | 0/10 |
| 5e-4 | 7.500 | 0.0688 (0.0049) | 0/10 |

Spread (max − min of mean final S): **C7 range [1e-6, 3e-4] (primary) 0.651 → GRADED** (≥ 0.593);
C5 grid (500×) 0.665; C5 20× sub-range 0.438. Mean final S is non-increasing in δ_c over the whole
grid. (The 5e-6 point is C51 9a's case; final S 0.4477 equal.) References (C7, pilot rule): N =
10,000 + 7-day 0.629; N = 3,000 + 28-day 0.593 — different mechanism (see the pre-registration).

*10b — arm-2 call count, stub dry run, S1 only, p = 0.3, A55 stop; $0.0000427 per call (C34),
±30% band.*

| stub A/B/C | N | seeds | calls per run, mean (SD; min–max) | asking days, mean | total calls | cost of these runs [−30%, +30%] | cost per run | stub final S |
|---|---|---|---|---|---|---|---|---|
| 10/60/30 | 3,000 | 10 (0–9) | 70,701 (8,743; 59,690–83,628) | 150.9 | 707,006 | $30.19 [$21.13, $39.25] | $3.02 | 0.260 |
| 10/60/30 | 3,000 | 30 (0–29) | 70,998 (6,970; 59,690–83,628) | 153.1 | 2,129,952 | $90.95 [$63.66, $118.23] | $3.03 | 0.265 |
| 10/60/30 | 10,000 | 10 | 294,127 (6,808; 284,456–305,430) | 177.7 | 2,941,272 | $125.59 [$87.91, $163.27] | $12.56 | 0.281 |
| 10/60/30 | 15,000 | 10 | 481,498 (28,392; 448,910–530,681) | 197.4 | 4,814,977 | $205.60 [$143.92, $267.28] | $20.56 | 0.284 |
| 40/50/10 | 3,000 | 10 (0–9) | 143,577 (69,813; 26,746–254,461) | 175.9 | 1,435,766 | $61.31 [$42.92, $79.70] | $6.13 | 0.875 |
| 40/50/10 | 3,000 | 30 (0–29) | 128,728 (63,744; 26,746–254,461) | 155.7 | 3,861,845 | $164.90 [$115.43, $214.37] | $5.50 | 0.893 |
| 40/50/10 | 10,000 | 10 | 883,865 (309,376; 308,568–1,200,308) | 317.0 | 8,838,650 | $377.41 [$264.19, $490.63] | $37.74 | 0.896 |
| 40/50/10 | 15,000 | 10 | 1,080,936 (784,413; 188,208–2,375,173) | 258.0 | 10,809,361 | $461.56 [$323.09, $600.03] | $46.16 | 0.930 |

Retries are not included (the stub is always valid). Against the provisional ~$100 budget (A67),
computed: S1 alone at N = 15,000 × 10 seeds is $205.60 (10/60/30) to $461.56 (40/50/10); at N =
3,000 × 30 seeds $90.95 to $164.90. The cautious stub has the larger run-to-run spread (SD 64k–784k
calls per run) because its epidemics are near critical and their length varies.

*10c — step C, 7-day signal, N = 10,000 (N·δ_c 0.05), C51's columns, n = 10 (control final S
0.0585):* stretch **×10.23 [5.99, 14.14]** (truncated), median ×12.63, runs ≥ ×10 6/10; peak-I
reduction 66.5% (−18.3 SEM); final S 0.514 (SD 0.148); attack 0.486; active at day 600 4/10 (last
active days 89, 96, 159, 224, 393, 416, 600 ×4); mean end-of-day people in H over the main phase
2.30 (1.11–4.36); **C42 pass mark MET** (stretch ≥ ×10; the CI includes values below ×10). E26
(C50): max-lag DR +0.691 (best lag −8 [−11, 0]), caution SD 0.434, 10/10 runs meet all three →
PASS. Its stub call counts are in 10b (N = 10,000 rows).

*Predictions (Claude Code) vs outcome:* 10a GRADED — as predicted (0.651); final S not monotone —
**wrong** (non-increasing over all 10 points). 10b 10/60/30 at N = 3,000 30k–60k calls per run —
**wrong** (70,998); N = 15,000 5–7× that — as predicted (×6.8); cautious stub more calls at every
N — as predicted. 10c meets the C42 pass mark — as predicted (×10.23, CI [5.99, 14.14]).

**C53 — Step 11: how many DISTINCT arm-2 prompts are there? PRE-REGISTRATION, written before any
step-11 run (the verification run included).** [Design: planning chat (Max), 16 Oct 2026.] A
counting tool only: no API calls; no arm-2 code path for real runs is changed; the exact-reuse
cache is not used by any real run. `experiments/step11_prompt_reuse.py`; outputs
`results/step7/step11_*`.
*Setup:* C52 10b's stub dry run — arm 2's decision loop (never-ill agents re-asked with p =
0.3/day, A55 stop, 600 days), stubs A/B/C = 10/60/30 and 40/50/10 (action drawn from the decision
stream, as 10b), world window **7 days** as instructed. S1 at N = 3,000 / 10,000 / 15,000; S2 and
S3 at N = 15,000; seeds 0–9; both stubs.
*Prompt:* the frozen v1 arm-2 template (renderer `step4_prompt_tokens.render`, asserted
byte-equal to `prompts/frozen_v1/arm2_template_v1.txt`), filled for every decision. A prompt is
identified by the tuple of its rendered field values — per day: population, day, the two death
sentences, cumulative deaths, social-norm %; per agent: age-band text, vulnerability text,
occupation_flex 0–10, response_efficacy 0–10, current action. **Check before use:** on one
complete run per stub (S1, N = 3,000, seed 0) every decision is also rendered in full with the
real renderer; distinct tuples, distinct strings and distinct (tuple, string) pairs must be equal
(one-to-one).
*Recorded design point, NOT decided (Claude Code):* the frozen v1 template states 4-week death
totals ("In the past four weeks, n people…"), and the arm code fills `deaths_28day_mean` from the
world's signal. With the world's window at 7 days a real arm 2 would therefore print a 7-day mean
as a 4-week total. For this count the v1 text is filled exactly as v1 defines it (4-week totals
from 28-day means of reported deaths, A58/A59); the 7-day world signal changes nothing here,
because the stub ignores it. **A 7-day arm 2 would need a new template — a design question for
the planning chat.**
*Reported:* (a) total decisions (S1: checked equal to C52 10b per run); (b) distinct prompts per
run (exact-match reuse within a run: one LLM call per distinct string); (c) distinct prompts
across all 10 seeds of a configuration; (d) distinct rendered values per field. (a)–(c) as cost
at $0.0000427 per call, ±30%. Also the mean number of asking days per stub (days with ≥ 1 agent
asked).
*Predictions (Claude Code), [Speculation]:*
- (a) equals C52's count on every S1 run (high: the stub ignores the signal and the decision
  draws are the same). S3's decisions equal S1's on every seed (high: T_H changes only when H
  agents die; no deciding agent, infection or social-norm count depends on it).
- (b) Reuse within a run is small at N = 3,000 (distinct ≥ 70% of decisions; medium) and larger
  at N = 15,000 (distinct 25–55%; low): the dynamic part is shared by all agents on a day, and
  there are at most 10 × 11 × 11 × 3 = 3,630 agent contexts, against about 900 (N = 3,000) or
  4,500 (N = 15,000) agents asked per day.
- (c) Reuse across seeds is small: distinct across seeds ≥ 95% of the sum of the per-run counts
  (medium), because day, deaths and the norm differ between seeds.
- (d) Most distinct values: day (hundreds), then social-norm %, cumulative deaths and the death
  sentences; static fields at most 10 / 10 / 11 / 11 / 3; population 1.

**C53 results. [Measured facts only.]** Run 16 Oct 2026, `python experiments/step11_prompt_reuse.py
--verify`, `--sim`, `--score`; `results/step7/step11_{verify,sim,scores}.log`, `step11_counts.json`.
100 runs, 0.9 min. No API calls.
*Check:* S1, N = 3,000, seed 0, every decision rendered in full — 10/60/30: 63,868 decisions,
39,145 distinct tuples = 39,145 distinct strings = 39,145 distinct pairs; 40/50/10: 254,461
decisions, 140,385 = 140,385 = 140,385 → one-to-one on both.

*(a)–(c), 10 seeds per row; cost at $0.0000427 per call [−30%, +30%]:*

| stub | scen | N | (a) decisions total (per run) | (b) distinct per run, mean (sum; share of (a)) | (c) distinct across seeds (share of (a)) | cost (a) | cost (b) | cost (c) |
|---|---|---|---|---|---|---|---|---|
| 10/60/30 | S1 | 3,000 | 707,006 (70,701) | 43,850 (438,497; 0.620) | 379,454 (0.537) | $30.19 [$21.13, $39.25] | $18.72 [$13.11, $24.34] | $16.20 [$11.34, $21.06] |
| 10/60/30 | S1 | 10,000 | 2,941,272 (294,127) | 112,684 (1,126,842; 0.383) | 954,621 (0.325) | $125.59 [$87.91, $163.27] | $48.12 [$33.68, $62.55] | $40.76 [$28.53, $52.99] |
| 10/60/30 | S1 | 15,000 | 4,814,977 (481,498) | 151,438 (1,514,381; 0.315) | 1,321,724 (0.275) | $205.60 [$143.92, $267.28] | $64.66 [$45.26, $84.06] | $56.44 [$39.51, $73.37] |
| 10/60/30 | S2 | 15,000 | 14,643,596 (1,464,360) | 380,938 (3,809,383; 0.260) | 3,419,533 (0.234) | $625.28 [$437.70, $812.87] | $162.66 [$113.86, $211.46] | $146.01 [$102.21, $189.82] |
| 10/60/30 | S3 | 15,000 | 4,814,977 (481,498) | 151,438 (1,514,381; 0.315) | 1,292,744 (0.268) | $205.60 [$143.92, $267.28] | $64.66 [$45.26, $84.06] | $55.20 [$38.64, $71.76] |
| 40/50/10 | S1 | 3,000 | 1,435,766 (143,577) | 80,123 (801,229; 0.558) | 697,078 (0.486) | $61.31 [$42.92, $79.70] | $34.21 [$23.95, $44.48] | $29.77 [$20.84, $38.69] |
| 40/50/10 | S1 | 10,000 | 8,838,650 (883,865) | 281,234 (2,812,336; 0.318) | 2,432,094 (0.275) | $377.41 [$264.19, $490.63] | $120.09 [$84.06, $156.11] | $103.85 [$72.70, $135.01] |
| 40/50/10 | S1 | 15,000 | 10,809,361 (1,080,936) | 267,953 (2,679,531; 0.248) | 2,375,170 (0.220) | $461.56 [$323.09, $600.03] | $114.42 [$80.09, $148.74] | $101.42 [$70.99, $131.85] |
| 40/50/10 | S2 | 15,000 | 2,153,850 (215,385) | 51,068 (510,683; 0.237) | 304,161 (0.141) | $91.97 [$64.38, $119.56] | $21.81 [$15.26, $28.35] | $12.99 [$9.09, $16.88] |
| 40/50/10 | S3 | 15,000 | 10,809,361 (1,080,936) | 267,953 (2,679,531; 0.248) | 2,328,429 (0.215) | $461.56 [$323.09, $600.03] | $114.42 [$80.09, $148.74] | $99.42 [$69.60, $129.25] |

S1 decisions equal C52 10b on every run (60/60). S3 equals S1 run by run in (a) and (b) (20/20).
**Why (b) is the same in S3 and S1:** `day` is printed in every prompt, so no two days of one run
share a prompt; within a run, reuse happens only among agents asked on the same day, and (b) is
the sum over days of the distinct agent contexts asked that day. Cross-seed reuse ((c) ÷ sum of
(b)): 0.847–0.898 in every row except 40/50/10 S2 (0.596, where epidemics are short — mean 48
asking days — and many seeds share the same early-day prompts).

*(d) distinct rendered values per field, across the 10 seeds* (static fields: age-band text 10,
vulnerability text 10, occupation_flex 11, response_efficacy 11, current action 3 in every row;
population 1):

| stub | scen | N | day | recent-deaths sentence | earlier-deaths sentence | cumulative deaths | social norm % | day contexts | agent contexts |
|---|---|---|---|---|---|---|---|---|---|
| 10/60/30 | S1 | 3,000 | 187 | 13 | 14 | 19 | 58 | 1,317 | 1,398 |
| 10/60/30 | S1 | 10,000 | 199 | 31 | 32 | 62 | 54 | 1,540 | 1,674 |
| 10/60/30 | S1 | 15,000 | 227 | 44 | 45 | 84 | 53 | 1,756 | 1,740 |
| 10/60/30 | S2 | 15,000 | 541 | 19 | 20 | 45 | 34 | 3,476 | 1,740 |
| 10/60/30 | S3 | 15,000 | 227 | 36 | 37 | 82 | 53 | 1,722 | 1,740 |
| 40/50/10 | S1 | 3,000 | 310 | 5 | 6 | 7 | 36 | 1,438 | 1,398 |
| 40/50/10 | S1 | 10,000 | 443 | 7 | 8 | 13 | 30 | 2,661 | 1,674 |
| 40/50/10 | S1 | 15,000 | 578 | 10 | 11 | 26 | 32 | 2,253 | 1,740 |
| 40/50/10 | S2 | 15,000 | 119 | 4 | 5 | 3 | 26 | 261 | 1,740 |
| 40/50/10 | S3 | 15,000 | 578 | 9 | 10 | 26 | 32 | 2,198 | 1,740 |

"Day contexts" = distinct per-day tuples (day, death sentences, cumulative, norm) across the 10
seeds; "agent contexts" = distinct (age, occupation_flex, response_efficacy, action) combinations
asked (the frozen population has 1,398 / 1,674 / 1,740 of the 3,630 possible at N = 3,000 /
10,000 / 15,000, all three actions included).

*Asking days (days with ≥ 1 agent asked), mean per run:* stub 10/60/30 (10% stay home) — S1 150.9
/ 177.7 / 197.4 at N = 3,000 / 10,000 / 15,000; S2 391.4 (15,000). Stub 40/50/10 (40% stay home)
— S1 175.9 / 317.0 / 258.0; S2 48.0 (15,000). S3 = S1.

*Predictions (Claude Code) vs outcome:* (a) equals C52 on every S1 run — as predicted; S3 = S1 —
as predicted. (b) N = 3,000 distinct ≥ 70% — **wrong** (0.620, 0.558); N = 15,000 25–55% — as
predicted for 10/60/30 (0.315), **just below** for 40/50/10 (0.248). (c) across seeds ≥ 95% of the
per-run sum — **wrong** (0.596–0.898). (d) day the most distinct field — as predicted; social norm
second at N = 3,000, cumulative deaths second at N = 10,000–15,000 (10/60/30).

**C54–C57 — Step 12. PRE-REGISTRATION, written before any step-12 run (timing included).**
[Design: planning chat (Max), 31 Oct 2026.] **Everything here is PROVISIONAL: N = 15,000 with a
7-day signal is proposed, not adopted; A24 (28-day window) and A7/A30 (N = 3,000) still stand.**
No API calls (no Anthropic, no Qwen). `experiments/step12_n15k_checks.py` (Parts 1–3, Part 4's
prompt sample) and `experiments/step12_qwen_tokens.py` (Part 4's offline token count, run in a
separate environment with `tokenizers`); outputs `results/step7/step12_*`. Code changes made
first, behaviour-neutral: `step7_cheaper_plateau.run_one` accepts an optional re-decide rate p
(default 1.0, unchanged); `step8_plateau_followup.e26()` split into `e26_cases()` + printing
(its output was re-run and is byte-identical to before). *Environment note:* `python` on PATH now
resolves to Python 3.12 (no numpy); every step-12 run uses the project interpreter, Python 3.14
(numpy 2.5.2, scipy 1.18.1), called explicitly.

**C54 (Part 1, gate) — C51 9a with re-decide rate p = 0.3.** Weitz test rule, step C, 7-day
signal, S1, N = 15,000, N·δ_c 0.075, seeds 0–9, own AlwaysNormal control; everything as C51 9a
except p = 0.3 (A41's provisional value) instead of 1.0. Reported: C51's columns + E26 (C50
version), beside C51 9a. Pass mark: C42's. *Prediction (Claude Code), [Speculation]:* weaker than
p = 1 on stretch and peak reduction (medium); still meets the C42 pass mark (low); E26 PASS
(medium).

**C55 (Part 2) — arm 1 (CBF, unchanged rule and parameters: β_B 0.5, μ_B 0.01, γ_beh 1, r 0.5) in
the shared world, N = 15,000, 7-day signal.** S1, S2, S3; seeds 0–9; each scenario with its own
AlwaysNormal control; frozen quota population at N = 15,000, per-agent f_D, detection 0.7.
Reported per scenario: stretch [95% CI], median, peak-I reduction, final S, attack, runs active at
day 600, EpidemicKabu wave count (kernel 18), death responsiveness (E24: lag-0 Spearman against
`deaths_28day_mean`, recomputed from the run's deaths since the world's signal is 7-day; the
correlation against the world's own 7-day signal also shown as information) and the E26 verdict
(C50 version). Scenario separation as C27 (per-seed difference of the behaviour effects of S2 and
S3 vs S1, in SEM; final S and peak I). C30 (N = 3,000, 28-day, 30 seeds) beside it. Note:
arm 1 never stays home, so its strongest effect is r = 0.5 on adopters (A37: 3 × 0.5 = 1.5 > 1).
*Predictions (Claude Code), [Speculation]:* stretch below ×2 in every scenario (high); peak
reduction larger than C30's in each scenario (medium; more deaths per day at N = 15,000 and a
shorter window both raise CBF's adoption rate); E26 PASS in all three (medium); about 1 wave
(medium); separation: S2's final-S effect larger than S1's by > 2 SEM (medium), S3's smaller by
> 2 SEM (low).

**C56 (Part 3) — E26 robustness to the lag window.** Criterion (i) rescored as the maximum
Spearman over |L| ≤ W for W = 21, 28, 42, 63 days (C50's pairing rule otherwise; ±42 is C50's
version); (ii), (iii), thresholds and the majority verdict unchanged; whole-agent caution. Cases:
every C50 case, every C51 case, C52 10c, C54 and C55. Reported: per case and window, runs
meeting (i), runs meeting all three, verdict; and every case whose verdict differs from its ±42
verdict. *Prediction (Claude Code), [Speculation]:* no verdict changes in any window (medium).
Rules 4 and 5 have best lags of −20 to −31 days and may lose (i) at ±21, but they already fail on
(ii); C43 N = 30,000's best lags lie in [−21, −9], so it keeps (i) at ±21.

**C57 (Part 4) — Qwen cost, offline.** *Tokenizer:* no Alibaba page read states which tokenizer
the API model `qwen3.8-flash` uses, and Model Studio offers no tokenizer download for it. The
closest official tokenizer is the one in the Qwen team's open-weight repository
**Qwen/Qwen3.8-Flash-Next** on Hugging Face (commit `de4b8e4d43b917e7706784d8bb445c9af86a3540`,
last modified 27 Aug 2026), whose model card states: "Qwen3.8-Flash is the official version based
on Qwen3.8-Flash-Next with more production features". Its `tokenizer.json` and
`chat_template.jinja` are downloaded to the scratchpad (data files only, no model code run).
Counted: (a) the 42 C37 pilot prompts (14 situations × W1/W2/W3); (b) a uniform random sample of
1,000 decisions from all 61,6xx,xxx decisions of C53's dry run (all 10 configurations × 10 seeds;
sample seed 20261031; the sampled prompts are re-rendered with the real v1 renderer by re-running
C53's stub runs, whose decision counts are checked against C53); (c) the reply "A=10, B=60,
C=30". Each prompt raw and wrapped by the repo's chat template (one user message,
add_generation_prompt, enable_thinking False). Cost per call at **$0.15 / $0.47 per M input /
output tokens** (Model Studio pricing page, `qwen3.8-flash`, Singapore, International scope,
read 31 Oct 2026; page last updated 30 Oct 2026), and C53's column (c) redone for Qwen beside
Haiku's ($0.0000427 per call), ±30%. *Thinking (Alibaba docs only):* "Use deep thinking models via
API" (https://www.alibabacloud.com/help/en/model-studio/deep-thinking, last updated 29 Oct
2026) lists "Qwen3.8 Flash series (Hybrid thinking mode, thinking mode enabled by default):
qwen3.8-flash"; the parameter is `enable_thinking` ("Set to `false`: the model responds
directly"); the DashScope API reference
(https://www.alibabacloud.com/help/en/model-studio/qwen-api-via-dashscope, last updated 27 Oct
2026) gives `enable_thinking` true/false for hybrid models, placed in `parameters` over HTTP. A
sentence on that page saying "`enable_thinking` only accepts `true`; passing `false` causes the
API request to fail" refers to glm-5.3, not qwen3.8-flash. *Prediction (Claude Code),
[Speculation]:* v1 prompts 220–260 raw tokens (low-medium); cost per call within ±25% of Haiku's
$0.0000427 (low).

*Time gate:* stop and report if the upper-end projection exceeds 25 minutes. *Timing* (seed 0 of
each of 8 kinds, 16 workers, `step12_timing.log`): Part 1 step C 21.6 s (active to day 600),
control 5.5 s; arm 1 6.3 / 10.4 / 9.0 s (S1/S2/S3), controls 5.5–7.8 s. Upper end (each run at
1.5× the slowest of its kind, S2 arm-1 runs stretched to 600 days, ×2 for shared memory; plus wave
counts, Part 3's lag rescoring, Part 4's re-sampling run (C53: 0.9 min) and the tokenizer set-up):
about **10 min** → run.

**C54–C57 results. [Measured facts only; PROVISIONAL setting, see above.]** Run 31 Oct 2026 with
Python 3.14: `step12_n15k_checks.py --timing`, `--sim`, `--score`, `--lags`, `--sample`; then
`step12_qwen_tokens.py` in a separate venv (tokenizers 0.23.3, jinja2 3.1.6). Outputs
`results/step7/step12_{timing,sim,scores,lags,sample,qwen_tokens,qwen_c53c}.log`, `step12_runs.npz`,
`step12_scores.json`, `step12_lags.json`, `step12_prompts.json`, `step12_qwen_tokens.json`. 80
simulations 1.3 min (per run 6.4–41.4 s), 60 wave counts 0.8 min; lag rescoring 12 s; sampling
89 s. n = 10 seeds per case.

*C54 (Part 1) — Weitz test rule, step C, 7-day, S1, N = 15,000, N·δ_c 0.075:*

| | p = 0.3 (C54) | p = 1.0 (C51 9a) |
|---|---|---|
| stretch [95% CI] | ×18.41 [17.15, 19.49] (truncated) | ×17.71 [15.21, 19.57] (truncated) |
| median per-seed; runs ≥ ×10 | ×18.67; 10/10 | ×18.85; 10/10 |
| peak-I reduction (SEM) | 77.7% (−52.2) | 79.9% (−41.9) |
| final S (SD); attack | 0.426 (0.039); 0.574 | 0.448 (0.069); 0.552 |
| active at day 600 | 8/10 (last active 439, 519, 600 ×8) | 8/10 (339, 437, 600 ×8) |
| mean end-of-day people in H (range) | 1.91 (1.46–2.51) | 1.92 (1.61–2.53) |
| C42 pass mark | **MET** | MET |
| E26 (C50): max-lag DR (best lag); lag-0 DR; caution SD; runs meeting all | +0.801 (−5 [−7, −2]); +0.759; 0.338; 10/10 → PASS | +0.652 (−8 [−10, −2]); +0.567; 0.392; 10/10 → PASS |

Control final S 0.0597, T10–90 23.5 d (same control as C51).

*C55 (Part 2) — arm 1 (CBF unchanged), shared world, N = 15,000, 7-day signal; C30 (N = 3,000,
28-day, n = 30) beside:*

| | S1 N 15,000 7-d | S1 C30 | S2 N 15,000 7-d | S2 C30 | S3 N 15,000 7-d | S3 C30 |
|---|---|---|---|---|---|---|
| stretch [95% CI] | ×1.51 [1.36, 1.67] | ×1.079 [1.018, 1.158] | ×2.26 [1.52, 3.65] | ×1.239 [0.962, 1.704] | ×1.31 [1.15, 1.45] | ×1.020 [0.987, 1.057] |
| median per-seed | ×1.53 | ×1.000 | ×1.64 | ×0.964 | ×1.29 | ×0.980 |
| peak-I reduction (SEM) | 41.2% (−11.0) | 12.8% | 69.6% (−22.9) | 23.6% | 30.7% (−6.3) | 7.0% |
| final S (SD) | 0.280 (0.037) | 0.144 | 0.665 (0.041) | 0.408 | 0.243 (0.046) | 0.109 |
| attack | 0.720 | 0.856 | 0.335 | 0.593 | 0.757 | 0.891 |
| active at day 600 | 0/10 | 0/30 | 0/10 | 0/30 | 0/10 | 0/30 |
| waves, mean (runs > 1) | 1.10 (1/10) | 1.00 | 1.40 (2/10) | 1.20 | 1.00 (0/10) | 1.00 |
| death responsiveness E24 (lag 0, vs 28-day mean) | +0.919 (10) | +0.792 | +0.833 (10) | +0.647 | +0.907 (10) | +0.864 |
| E26 (C50): max-lag DR (best lag); verdict | +0.962 (+7 [5, 10]); PASS 10/10 | PASS | +0.907 (+13.5 [2, 34]); PASS 10/10 | PASS | +0.942 (+6 [4, 13]); PASS 10/10 | PASS |

Controls (N = 15,000): final S 0.0597 (S1, S3) and 0.2059 (S2); T10–90 23.5 / 43.2 / 23.5 d;
waves 1.00. C42 pass mark not met in any scenario. Mean end-of-day people in H over the main phase
9.14 / 2.86 / 19.84. Death responsiveness against the world's own 7-day signal (information):
+0.713 / +0.606 / +0.699. Last active day ≤ 210 (S1), ≤ 579 (S2; next-longest 258), ≤ 194 (S3).
*Scenario separation (C27 method, n = 10):* S2 vs S1 — final S **+0.2381 ± 0.0162 (+14.66 SEM)**,
peak I +163.2 ± 113.8 (+1.43 SEM); S3 vs S1 — final S **−0.0369 ± 0.0138 (−2.67 SEM)**, peak I
**+349.5 ± 140.4 (+2.49 SEM)**. C27 (N = 3,000, n = 30): S2 +0.1171 (+9.09), peak I +3.6 (+0.37);
S3 −0.0350 (−5.82), peak I +39.3 (+3.96).

*C56 (Part 3) — E26 verdict by lag window* (45 cases: 34 from C50, 5 from C51, C52 10c, C54, 3 from
C55): **no case changes verdict in any window (0/45)**. Runs meeting (i) do change in two cases at
±21 only: rule 4 S3 29/30 (30/30 at ±28 and wider), rule 5 S3 26/30 (30/30); both FAIL on (ii) in
every window. All should-PASS / should-FAIL known cases keep their expected side in all four
windows.

*C57 (Part 4) — Qwen tokens, offline.* Tokenizer: `Qwen/Qwen3.8-Flash-Next` commit `de4b8e4`
(`tokenizer.json` SHA-256 `0997f410c57a1f4e53b09e4be8f4a172d90edd9564368fb0847030937229b9f3`,
class Qwen2Tokenizer; `chat_template.jinja` SHA-256
`c3cf9e34abf4f9e36c2d72165aa9c132d3e2a725b6c2586aaa3a8af9d7a81041`). Chat framing with
enable_thinking = False: `<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n`
(+12 tokens; with thinking on, the template instead opens `<think>\n` and, with the default
effort, adds no system text unless tools are passed). Sample: 1,000 of C53's 61,968,816
decisions, drawn from 93 runs; every re-run's decision count equals C53's. (The pre-registration's
"61,6xx,xxx" was a placeholder written before the count; the total is 61,968,816.)

| set | n | mean characters | raw tokens, range (mean) | framed tokens, range (mean) | Haiku (count_tokens, C37) |
|---|---|---|---|---|---|
| C37 W1 | 14 | — | 292–303 | 304–315 | 358–363 |
| C37 W2 | 14 | — | 292–324 | 304–336 | 358–389 |
| C37 W3 | 14 | — | 290–301 | 302–313 | 346–351 |
| C37 all | 42 | 1,030 | 290–324 (302.5) | 302–336 (314.5) | |
| C53 random sample | 1,000 | 1,014 | 287–303 (294.6) | 299–315 (306.6) | |

Reply "A=10, B=60, C=30": 14 tokens; 15 with `<|im_end|>` (Haiku, C34: 13 output tokens). **Cost
per call** at $0.15 / $0.47 per M: C53 sample, framed mean + reply with end **$0.00005304
(×1.242 Haiku's $0.0000427)**; raw mean + reply $0.00005077 (×1.189); framed maximum $0.00005430.
C37: $0.00005423 (framed mean). Whether Alibaba bills the template framing exactly as counted here
is not stated on the pages read; the API's `usage` field is authoritative.

*Note 12 Dec 2026:* $0.113/$0.382 is qwen3.8-flash's Global-scope price; our endpoint (token-plan.ap-southeast-1) is the International scope, so $0.15/$0.47 is the applicable list price. Arm 2's pay-as-you-go equivalent is $210.34. (Prices read on the Model Studio pricing page, 12 Dec 2026; C84.)

*C53 column (c) at both prices (distinct prompts across 10 seeds; ±30%; Qwen at $0.00005304):*

| stub | scen | N | (c) | Haiku | Qwen 3.8 Flash |
|---|---|---|---|---|---|
| 10/60/30 | S1 | 3,000 | 379,454 | $16.20 [$11.34, $21.06] | $20.13 [$14.09, $26.16] |
| 10/60/30 | S1 | 10,000 | 954,621 | $40.76 [$28.53, $52.99] | $50.63 [$35.44, $65.82] |
| 10/60/30 | S1 | 15,000 | 1,321,724 | $56.44 [$39.51, $73.37] | $70.10 [$49.07, $91.13] |
| 10/60/30 | S2 | 15,000 | 3,419,533 | $146.01 [$102.21, $189.82] | $181.36 [$126.95, $235.77] |
| 10/60/30 | S3 | 15,000 | 1,292,744 | $55.20 [$38.64, $71.76] | $68.56 [$47.99, $89.13] |
| 40/50/10 | S1 | 3,000 | 697,078 | $29.77 [$20.84, $38.69] | $36.97 [$25.88, $48.06] |
| 40/50/10 | S1 | 10,000 | 2,432,094 | $103.85 [$72.70, $135.01] | $128.99 [$90.29, $167.69] |
| 40/50/10 | S1 | 15,000 | 2,375,170 | $101.42 [$70.99, $131.85] | $125.97 [$88.18, $163.76] |
| 40/50/10 | S2 | 15,000 | 304,161 | $12.99 [$9.09, $16.88] | $16.13 [$11.29, $20.97] |
| 40/50/10 | S3 | 15,000 | 2,328,429 | $99.42 [$69.60, $129.25] | $123.49 [$86.45, $160.54] |

*Thinking (Alibaba docs, read 31 Oct 2026):* qwen3.8-flash is listed as hybrid thinking with
**thinking enabled by default**; it is turned off with **`enable_thinking: false`** (OpenAI-
compatible Python SDK: `extra_body={"enable_thinking": False}`; DashScope HTTP: inside
`parameters`) — https://www.alibabacloud.com/help/en/model-studio/deep-thinking and
https://www.alibabacloud.com/help/en/model-studio/qwen-api-via-dashscope. The docs also state that
in thinking mode the thought process is billed as output tokens. The model-info page
(https://www.alibabacloud.com/help/en/model-studio/qwen3-8-flash, last updated 30 Oct 2026) lists
one output price ($0.47/M) for both modes and no input-length tiers.

*Predictions (Claude Code) vs outcome:*
- C54: weaker than p = 1 on stretch — **wrong** (×18.41 vs ×17.71; CIs overlap); on peak reduction
  — as predicted (77.7% vs 79.9%). Meets the C42 pass mark — as predicted. E26 PASS — as predicted.
- C55: stretch below ×2 in every scenario — **wrong in S2** (×2.26 [1.52, 3.65]); right in S1
  (×1.51) and S3 (×1.31). Peak reduction larger than C30 in each — as predicted (41.2 / 69.6 /
  30.7% vs 12.8 / 23.6 / 7.0%). E26 PASS in all three — as predicted. About 1 wave — as predicted
  (1.10 / 1.40 / 1.00). Separation: S2 > S1 by > 2 SEM — as predicted (+14.66); S3 < S1 by > 2
  SEM — as predicted (−2.67).
- C56: no verdict changes — as predicted (0/45).
- C57: v1 prompts 220–260 raw tokens — **wrong** (287–303 in the C53 sample). Cost within ±25% of
  Haiku — as predicted, narrowly (+24.2% framed; +18.9% raw).

**C58 — Step 13: prompt v2 draft, Qwen client, 20-call smoke test. PRE-REGISTRATION, written
26 Nov 2026 before any step-13 run and before any API call.** Settings A71–A74. Script
`experiments/step13_v2_smoke.py`; renderer `src/render_v2.py`; client `src/qwen_client.py`;
Perception `PerceptionV2` (`src/perception.py`); test `tests/test_render_v2.py`. Run with the
project's Python 3.14 (`py -3.14`).

*Part A — v2 draft and totality.* `prompts/v2/arm2_template_v2.txt` byte-identical to
`prompts/frozen_v1/arm2_template_v1.txt`; `prompts/v2/arm3_instruction_v2.txt` = v1 with the two
attribute lines replaced (A74), nothing else changed. Checks: every PerceptionV2 field maps to
exactly one placeholder, each placeholder occurs exactly once in the template, changing any one
field changes only the line holding its placeholder, and for equal non-death fields the v2 and
v1 renderings differ only in the deaths line. Examples at days 3, 10 and 45 from the C55 arm-1
S1 run (N = 15,000, seed 0, 7-day window), agent = the lowest-index agent in age band 7 who is
never-ill at the start of that day, current_action = that agent's action then (start-of-day
state is read without changing the run; the run's outputs are asserted equal to a plain run).
*Predictions:* all checks pass; day 3 and day 10 show 0 deaths (first deaths need ≈ 2 + 6 + 14
days); day 45 shows non-zero counts in both death sentences.

*Part B — Qwen client.* openai SDK 3.60.0; base URL and key read from
`C:\Users\Admin\Documents\QWENAPI\.env` at run time only (never printed, logged or copied);
model `qwen3.8-flash`; `extra_body={"enable_thinking": False}`; temperature, top_p and other
sampling parameters NOT sent (API defaults); `max_tokens` 1024 (A65's implementation cap); no
system prompt. Invalid replies: A64 parsing, A61 retries (up to 2, then keep current_action).
Transport errors (429, 5xx, connection): SDK retries off; the client waits 60 s (Alibaba: a
429 "usually recovers automatically within one minute") and retries up to 2 times. Every HTTP
request counts toward a hard cap of 25. Logged per request: prompt/completion/total tokens,
reasoning and cached tokens if returned, finish reason, seconds, HTTP status, response headers
(except set-cookie), and whether any reasoning text came back. Checked offline with a fake
client before any real call.

*Part C — smoke test (approved: up to 25 calls).* 10 rendered v2 prompts × 2 repeats, sent one
at a time: days 3, 10, 30, 45, 90 of the Part-A run × the lowest-index never-ill agent in age
band 2 (20–24) and in band 8 (70s), each with its actual start-of-day action. Planned: 20
requests (cap 25); pay-as-you-go equivalent ≈ 20 × $0.000053 ≈ $0.0011 (C57); Token Plan
Credits per call unknown. *Predictions:* ≥ 19/20 replies valid at the first attempt; reasoning
tokens 0 or absent on all; prompt tokens 295–315 per call; completion tokens 14–16; 0.4–3 s per
call; no 429; the band-8 agent's caution (1 − P(normal)) ≥ the band-2 agent's on at least 4 of
the 5 days; the two repeats of the same prompt give different answers on at least 3 of the 10
prompts (temperature default, not 0).

**C58 results, Parts A and B. [Measured facts only.]** Run 26 Nov 2026, `py -3.14
experiments/step13_v2_smoke.py --write-v2 / --examples / --offline / --plan`;
`py -3.14 -m pytest tests/test_render_v2.py tests/test_perception.py`. **No API call was made.**

*Part A.* `prompts/v2/arm2_template_v2.txt`: 997 characters, SHA-256
`fc75ff228eec760454b2a63f98a09a7be756791a50d6b54395f5029152533259` (= v1's, A66).
`prompts/v2/arm3_instruction_v2.txt`: 3,280 characters, SHA-256
`a4c50433aff063419169c3753e1569cb234dd60bc0690ce286a748f810bb7ed9` (v1 with the two attribute entries
replaced; 5 of their 6 lines change; 6 characters shorter). Both DRAFT, not frozen; `.gitattributes`
marks `prompts/v2/**` `-text`. Totality and v1-equality tests: 42 passed (tests/test_render_v2.py
and test_perception.py). Full suite (`py -3.14 -m pytest`, 56 min): 108 passed, 1 failed —
`test_meanfield_recovery`, the known Test-2 gap of C11/E16 (`src/model.py` is not changed in this
step). The re-run C55 arm-1 S1 seed-0 run equals the step-12 cache exactly
(incidence, prevalence, S, awareness signal, deaths), so reading start-of-day state did not change
it; the 7-day signal equals the mean of reported deaths over the days strictly before each day.
Examples (agent 11598, band 7, occupation_flex 1.0, response_efficacy 0.867): day 3 "Since the
outbreak began, 0 people in your town have died of it. A week ago, 0 people had died of it." /
social norm 100% / normal; day 10 "In the past week, 0 people in your town died of it. Between the
start of the outbreak and a week ago, 0 died." / 99% / normal; day 45 "In the past week, 9 people
in your town died of it. In the week before that, 4 died. In total, 16 people in your town have
died of it so far." (7-day means 1.30 and 0.50) / 34% / precautions. Full texts:
`results/step13/examples.log`. Predictions: all checks pass — as predicted; 0 deaths on days 3 and
10, non-zero on day 45 — as predicted.

*Part B.* Offline fake-API check passed: a valid reply, an A64-rescaled reply (sum 99) after one
invalid reply, a 429 followed by a 60 s wait and a valid reply, an A61 fallback after three invalid
replies, and the request cap; every request sent `model`, `messages`, `max_tokens`, `extra_body`
only (`{"enable_thinking": False}`), no sampling parameters. **Default sampling (Alibaba Chat
Completions reference, https://www.alibabacloud.com/help/en/model-studio/qwen-api-via-openai-chat-completions,
last updated 24 Nov 2026, read 26 Nov 2026):** temperature for "Qwen3.8 (non-thinking mode)" 0.7
(qwen3.8-flash is not named on that line; the family is); top_p 0.8 and presence_penalty 1.5 for
qwen3.8-flash in non-thinking mode (named); top_k 20 ("all other models"). Thinking-mode defaults
differ (temperature 1.0 for text, top_p 0.95). The Token Plan pages say nothing about sampling
defaults. `usage` fields per that page: prompt_tokens, completion_tokens, total_tokens;
completion_tokens_details (incl. reasoning_tokens) "usually returned only when the model outputs a
thinking process"; prompt_tokens_details.cached_tokens.

*Part C — NOT RUN (held by Claude Code, 26 Nov 2026, for Max's decision; see A72's flag).* The
key's base URL is a Token Plan endpoint, and the Token Plan terms read the same day forbid
automated scripts (A72). Planned and printed by `--plan`: 20 decisions, hard cap 25 requests,
≈ $0.0011 at pay-as-you-go prices; Token Plan Credits per call not published. Token Plan usage is
shown only in the console: Model Studio console → Token Plan → My Subscriptions / Usage Analysis
(https://modelstudio.console.alibabacloud.com/ap-southeast-1/subscription/token-plan; Team usage
analysis is visible to the owner or an administrator only, not to a member). The pages document
no credits field in API responses; an exhausted quota returns 429 "insufficient_quota" and is not
converted to pay-as-you-go.

**C58 Part C results = C59 step 1. [Measured facts only.]** Run 27 Nov 2026 on Max's approval
(up to 25 requests), `py -3.14 experiments/step13_v2_smoke.py --plan`, `--run`, `--score`; logs
`results/pilot/step1_run.log`, `step1_score.log`; ledger `results/pilot/step1/requests.jsonl` (20
lines, 20 distinct keys); per-request records `requests.responses.jsonl`; `smoke_log.json`. Lab
Token Plan key (A76, A77). Settings on every request (A79): model qwen3.8-flash, max_tokens 1024,
temperature 0.7, top_p 0.8, presence_penalty 1.5, `extra_body={"enable_thinking": False,
"top_k": 20}`. 10 v2 prompts × 2 repeats, one at a time.
- **Requests 20** (cap 25); decisions 20; **valid at the first attempt 20/20**; retries 0;
  fallbacks 0. HTTP status 200 on all 20; no error codes; finish_reason "stop" on all; model
  returned "qwen3.8-flash" on all.
- Tokens per request: **prompt 313–323**, **completion 12–14**. `completion_tokens_details` was
  null on all 20 (**no reasoning-token count returned**); reasoning text 0 characters on all 20;
  `prompt_tokens_details.cached_tokens` 0.
- **Seconds per request: min 0.71, median 0.94, max 1.25; wall time 19 s** for 20 sequential
  requests.
- Response header names: content-encoding, content-type, date, req-arrive-time, req-cost-time,
  resp-start-time, server, transfer-encoding, vary, x-dashscope-finished, x-dashscope-timeout,
  x-envoy-upstream-service-time, x-request-id. No header reports credits, quota or rate limits.

| id | current action | rep 0 | rep 1 | same | caution 0 / 1 |
|---|---|---|---|---|---|
| d3_b2 | normal | A=5, B=20, C=75 | A=5, B=25, C=70 | no | 0.25 / 0.30 |
| d3_b8 | normal | A=0, B=10, C=90 | A=0, B=10, C=90 | yes | 0.10 / 0.10 |
| d10_b2 | normal | A=5, B=15, C=80 | A=10, B=45, C=45 | no | 0.20 / 0.55 |
| d10_b8 | normal | A=0, B=5, C=95 | A=0, B=10, C=90 | no | 0.05 / 0.10 |
| d30_b2 | normal | A=5, B=40, C=55 | A=5, B=35, C=60 | no | 0.45 / 0.40 |
| d30_b8 | normal | A=10, B=25, C=65 | A=1, B=19, C=80 | no | 0.35 / 0.20 |
| d45_b2 | precautions | A=30, B=60, C=10 | A=15, B=70, C=15 | no | 0.90 / 0.85 |
| d45_b8 | precautions | A=60, B=35, C=5 | A=70, B=25, C=5 | no | 0.95 / 0.95 |
| d90_b2 | precautions | A=10, B=60, C=30 | A=15, B=60, C=25 | no | 0.70 / 0.75 |
| d90_b8 | precautions | A=10, B=85, C=5 | A=5, B=80, C=15 | no | 0.95 / 0.85 |

- Band-8 caution ≥ band-2 (mean over repeats) on **2/5 days** (d45, d90; not d3, d10, d30). The
  two agents differ in more than age: band-2 agent 3337 (3338 on day 90) has occupation_flex
  0.41 and response_efficacy 0.45 (0.21 and 0.03 on day 90); band-8 agent 13264 has 1.0 and 0.11.
- **The two repeats differ on 9 of 10 prompts** (identical only for d3_b8).
- *Predictions vs outcome:* ≥ 19/20 valid at the first attempt — as predicted (20/20); reasoning
  tokens 0 or absent — as predicted (absent); prompt tokens 295–315 — **wrong** (313–323);
  completion tokens 14–16 — **wrong** (12–14); 0.4–3 s per call — as predicted (0.71–1.25); no
  429 — as predicted; band 8 ≥ band 2 on at least 4 of 5 days — **wrong** (2/5); repeats differ
  on at least 3 of 10 — as predicted (9/10).
- *C59 go-on rule for step 2* (≥ 19/20 valid at the first attempt, no unrecovered transport
  error, reasoning tokens 0 or absent on every reply): **met** (20/20; no transport error;
  reasoning-token field absent and no reasoning text on every reply).
- Console Credits: **before step 1 — not taken**; after step 1 (= before step 2) — **not
  taken** (Max chose on 27 Nov 2026 to run step 2 without it).

**C59 — Pilot pre-registration, steps 1–4. Written 27 Nov 2026, before any call.** [Design:
planning chat (Max), 27 Nov 2026; settings A76–A81.] Each live step runs only after Max's
explicit go-ahead in chat and within its hard cap. Caps count HTTP requests, retries included, in
a ledger on disk that survives restarts. Before and after each live step, the console Credits
figure Max gives is recorded. Stop and report after every step.

*Step 1 — smoke test* exactly as C58 Part C (20 requests, cap 25), now with A79's settings. Go on
only if ≥ 19/20 replies are valid at the first attempt, there is no unrecovered transport error,
and reasoning tokens are 0 or absent on every reply.

*Step 2 — speed test:* 15 requests at each concurrency level 1, 2, 4, 8, in that order, cycling
the 10 smoke prompts; no retries in this step (every non-200 reply logged with its headers); if a
level has any error, finish that level and run no higher level; cap 60. Report per level: median
and 95th-percentile seconds per request, wall time, requests per second, errors. Operating
concurrency for steps 3 and 4 = the highest level with 0 errors.

*Step 3a — A62 checks on v2:* the 14 situations below × 3 repeats = 42 (cap 50). Scored as C37
(caution c = 1 − P(normal), mean over valid replies, strict comparison of means, ties pass "at
least"): (i) c(D125) > c(D0) for both agents; (ii) c(band 8) ≥ c(band 2) in all 7 histories;
(iii) c(Trise) ≥ c(Tfall) for both agents; (iv) every decision valid within A61's attempts
(first-attempt validity also reported). Freeze v2 (`prompts/frozen_v2/`, hashes recorded, as A66)
only if (i)–(iv) all pass. If any fails: report and STOP; no rewording (A66); Max decides.

*Step 3b — the 5 arm-3 rules regenerated with Qwen* from the frozen v2 instruction: A79's
settings, max_tokens 8192 (as `experiments/step5_arm3_generate.py`); finish_reason "length" counts
as a failed generation; A53 checks; regenerate only on a failed check (A51), each logged; cap 15;
freeze per A54 in a new folder (the Haiku rules stay untouched).

*Step 3c — repeat pilot:* the 20 situations below × 20 repeats = 400 (cap 420), sent in a
shuffled order (fixed, recorded seed) at the operating concurrency. Scored per A78 and A81.

*Step 4 — one end-to-end arm-2 run:* S1, N = 1,000 (its own frozen quota population), seed 0, 10
initial infected (1% of N, so a short growth phase, D8; this run tests the pipeline, not the
epidemic), p = 0.3, A55 stop, 600-day cap, frozen v2, m from A78/A81, answers stored per A80,
operating concurrency. Hard cap 50,000 requests; reaching it pauses the run (resumable), it does
not fail it. A transport error that survives the client's retries also pauses the run; it is not
turned into an A61 fallback (A61 covers invalid model replies only). Resume design: every reply is
appended to the store and flushed as it arrives; a restart replays the run from day 0 using stored
replies and sends only prompts not yet stored; replies are applied in a fixed agent order, so
arrival order under concurrency cannot change results. Offline test before any live run (fake
client): an uninterrupted run and a run interrupted partway then restarted give identical
outputs, and the fake client receives each key exactly once. Live check: stop the real run partway
with Ctrl+C and restart it; the ledger must show no repeated key. Report: requests, input/output
tokens, wall time, sustained requests per second, errors, last day, final S, Credits.

*Full-scenario estimate for the owner (after step 4):* C53 column (b) calls for S1 at 15,000 ×
(Σ min(m, k) ÷ Σ min(1, k) if m > 1) ÷ step 4's sustained requests per second, with the caveat
that calls can be about 3× higher if arm 2 keeps the epidemic going to day 600 (C52). Every input
labelled measured or assumed.

*Predictions (planning chat) [Speculation]:* step 2 level-1 median 0.4–3 s (medium), level-8
median within 1.5× level 1 (low-medium), 0 errors at every level (low-medium); step 3a (iv) pass
(high), (ii) pass (medium), (i) pass (medium), (iii) pass (low, about 50%); step 3c m = 1 passes
(low, close to even); step 4 17,000–48,000 requests (low), epidemic over before day 600
(medium-low).
*Predictions (Claude Code) [Speculation]:* step 1 20/20 valid at the first attempt (high) and
completion tokens 14–16 (medium); step 2 level-1 median 0.5–1.5 s (medium); step 3a (ii) fails
on at least one D history if it fails at all, not on T (low). No step-4 number is given: none has been
calculated.

*Situations (fixed before any call).*
**A62 set, 14** = 7 death histories × an agent in band 2 and one in band 8; day 60; population
15,000; social norm 0.85; current action normal; occupation_flex 0.4101759 (renders 4);
response_efficacy 0.7954036 (renders 8), as C37 (the full-precision C34 values are used).
Reported deaths fall only on days 25–59 and are constant within each 7-day week W1 (days 25–31)
to W5 (days 53–59); "past week" = W5, "week before" = W4.
- D-series: C37's flat histories at the same deaths per person (× 5 for 15,000): weekly totals
  0, 3.75, 15, 62.5, 125 (render 0, 4, 15, 63, 125); cumulative = 5 × weekly. Named D0, D4, D15,
  D63, D125.
- T-series, rebuilt: converting C37's Trise/Tfall directly gives past-week totals of 45 and 10,
  which breaks check (iii)'s "same death level". Instead both have W5 = 15 (= D15); Trise has
  W1–W4 = 5 each (cumulative 35) and Tfall W1–W4 = 31 each (cumulative 139). The week-before /
  past-week ratios 5/15 and 31/15 match C37's 4/12 and 25/12 (31/15 = 2.067 vs 25/12 = 2.083:
  close, not equal).
**Repeat-pilot set, 20**, drawn by code (seed 20261127) from C55's arm-1 S1 run at N = 15,000,
seed 0 (a read-only re-run as in step13 --examples, with outputs asserted equal to the step-12
cache). Phases as in A78, on this run's prevalence. Per phase, 4 draws made uniformly over all
(day, never-ill agent) pairs in that phase. Current action = the agent's start-of-day action,
except one randomly chosen draw per phase, which is set to stay_home (arm 1 never stays home;
arm-2 agents will). *Implementation choices (Claude Code, reported):* prevalence = the run's
end-of-day I count (`prevalence[t]`); t_max = the first day of the maximum; a "late" day t is one
after the falling phase whose start-of-day E + I > 0 (the A55 condition for being asked); draws
within a phase are without replacement; the generator is used in a fixed order (per phase, in
the order early, rising, peak, falling, late: the 4 draws, then the stay_home pick).

*Locked inputs, built 27 Nov 2026 (no API call). [Measured facts only.]* `py -3.14
experiments/step14_pilot_inputs.py` (log `results/pilot/inputs.log`); rendered with the v2 DRAFT
renderer; each situation stores its PerceptionV2 fields, prompt and prompt SHA-256.
- `results/pilot/situations_a62.json` (14 situations), SHA-256
  `5ba91ee7bf9e31121f7398a9f4696928030b3f842730f5e62d88a693b8a50f70`. Rendered past week / week
  before / cumulative, asserted in code: D0 0/0/0, D4 4/4/19, D15 15/15/75, D63 63/63/313, D125
  125/125/625, Trise 15/5/35, Tfall 15/31/139. Band 2 "about 3 in 10,000", band 8 "about 4 in 100".
- `results/pilot/situations_repeat.json` (20 situations), SHA-256
  `8ce24dc03aee1340e407485c3c223e81f041c61c82b47a74ea637601d7f327c0`. The re-run equals the
  step-12 cache (incidence, prevalence, S, awareness signal, deaths). Prevalence maximum 1,626 on
  day 39; first ≥ 10% of it on day 15, last on day 85; the run ends on day 141. Phases (days,
  count): early 0–14 (15), rising 15–35 (21), peak 36–42 (7), falling 43–85 (43), late 86–141 (56).
  Drawn days: early 11, 4, 5, 2; rising 30, 18, 34, 34; peak 36, 39, 41, 38; falling 80, 46, 47,
  81; late 135, 109, 126, 94. Set to stay_home: early1, rising3, peak1, falling0, late2.

*Clarifications (Max, 27 Nov 2026), answering Claude Code's step-14-prep questions:*
1. **Transport errors:** `src/qwen_client.py` stays unchanged (`ask()` still returns
   `fallback=True` with `transport_error` set when the retries are exhausted). The step-4 runner
   checks `transport_error` on every `ask()` result and pauses the run (resumable) instead of
   applying the A61 fallback.
2. **Check (iv):** "every decision valid within A61's attempts" is the freeze gate; first-attempt
   validity is reported alongside. This operationalises A62's "valid output every time". Note the
   difference: A62's wording could be read as every first attempt; C37 reported (iv) without
   using it as a gate.
3. **Step 4 at N = 1,000** is a deliberate pipeline-test exception to A71; its call counts are not
   used for the full-scenario estimate.
4. **"1 people":** the template is left unchanged (A74: the v2 template = v1 apart from the death
   sentences); recorded as a known limitation (section F).
5. **Phase implementation choices** (end-of-day prevalence, first day of the maximum, late = start-
   of-day E + I > 0, draws without replacement, generator order) are **approved**.

**C60 — Pilot step 2: speed test (C59 Step 2). [Measured facts only.]** Run 27 Nov 2026 on Max's
approval (up to 60 requests), `py -3.14 experiments/step15_speed_test.py --offline`, `--plan`,
`--run`, `--score`; logs `results/pilot/step2_run.log`, `step2_score.log`; ledger
`results/pilot/step2/requests.jsonl` (60 lines, 60 distinct keys); `speed_log.json`,
`speed_scores.json`. Lab Token Plan key; A79 settings; the 10 smoke prompts cycled; one HTTP
request per call, no retries (neither transport nor A61). Offline check first (fake client, fake
delay): 8 requests in flight at level 8, level wall time measured from request start/end times,
stop after an injected error (level finished, no higher level, no retry), cap 60 held with 50
earlier ledger lines. Console Credits before step 2: not taken (Max's choice, see C58 Part C).
- 60 requests, all HTTP 200, finish_reason "stop", 60/60 replies valid under A64; prompt tokens
  313–323, completion 12–14; `completion_tokens_details` null and reasoning text 0 characters on
  all 60. All four levels ran (no error at any level).

| concurrency | n | errors | median s | 95th pct s | min–max s | wall s | requests/s | server req-cost-time median s | x-envoy-upstream median s | client − envoy median s |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 15 | 0 | 0.895 | 1.171 | 0.70–1.24 | 14.09 | 1.06 | 0.849 | 0.841 | 0.035 |
| 2 | 15 | 0 | 0.872 | 1.019 | 0.68–1.06 | 6.79 | 2.21 | 0.824 | 0.824 | 0.044 |
| 4 | 15 | 0 | 0.857 | 1.296 | 0.74–1.43 | 3.86 | 3.88 | 0.818 | 0.818 | 0.042 |
| 8 | 15 | 0 | 0.947 | 1.091 | 0.74–1.22 | 2.02 | 7.44 | 0.891 | 0.891 | 0.040 |

- Total wall time 26.8 s. Server-side time (both headers) is 0.82–0.89 s median at every level;
  the client-measured total exceeds the envoy upstream time by a median of 0.035–0.044 s.
- **Operating concurrency for steps 3 and 4 (C59: highest level with 0 errors): 8.** Levels above 8
  were not tested.
- *Predictions vs outcome:* level-1 median 0.4–3 s (planning chat) — as predicted (0.895 s);
  level-8 median within 1.5× level 1 — as predicted (0.947 / 0.895 = 1.06×); 0 errors at every
  level — as predicted; level-1 median 0.5–1.5 s (Claude Code) — as predicted.
- Console Credits after step 2: **not available; requested from the key owner** (Max has no
  console access yet, 27 Nov 2026). The ledgers' timestamps allow usage to be matched later if
  the owner can see usage by hour or day.

**C61 — A78 group sizes from C53's stub dry runs, v2 prompts; A78 calculator built. [Measured
facts only.]** Run 27 Nov 2026, offline, no API: `py -3.14 experiments/step16_reuse_groups.py
--verify`, `--sim`, `--score` (logs `results/pilot/reuse_groups_verify.log`, `reuse_groups_score.log`;
group sizes `results/pilot/reuse_groups.npz`); calculator `src/reuse_rule.py`, tests
`tests/test_reuse_rule.py`. No predictions were recorded before this part.
- Runs: C53's stub dry runs re-run (S1, N = 15,000, seeds 0–9, stubs 10/60/30 and 40/50/10; p = 0.3,
  A55 stop, 7-day window). Decisions per run equal C53's for all 20 runs. Prompts identified by
  the v2 renderer's fields; full v2 rendering of every decision on seed 0 is one-to-one with the
  grouping key (10/60/30: 479,883 decisions, 146,380 distinct; 40/50/10: 1,253,695 and 301,916).
  A group = one (day, distinct prompt) of one run (A80); sums are over the 10 runs of a stub.
  Phases per A78 / C59 on each run's own prevalence (late = start-of-day E + I > 0); every
  decision day falls in a phase.

| stub | phase | groups | Σk | Σk² | K = Σk²/Σk | largest k |
|---|---|---|---|---|---|---|
| 10/60/30 | early | 309,531 | 1,356,469 | 19,490,329 | 14.368 | 95 |
| 10/60/30 | rising | 394,813 | 1,541,387 | 18,922,179 | 12.276 | 64 |
| 10/60/30 | peak | 59,880 | 186,741 | 1,625,993 | 8.707 | 43 |
| 10/60/30 | falling | 315,251 | 780,920 | 4,699,964 | 6.018 | 38 |
| 10/60/30 | late | 434,906 | 949,460 | 4,456,142 | 4.693 | 27 |
| 10/60/30 | all | 1,514,381 | 4,814,977 | 49,194,607 | 10.217 | 95 |
| 40/50/10 | early | 42,591 | 183,818 | 2,542,468 | 13.831 | 95 |
| 40/50/10 | rising | 919,852 | 3,824,253 | 48,082,053 | 12.573 | 95 |
| 40/50/10 | peak | 71,622 | 294,798 | 3,673,248 | 12.460 | 91 |
| 40/50/10 | falling | 1,355,942 | 5,419,136 | 64,360,520 | 11.877 | 59 |
| 40/50/10 | late | 289,524 | 1,087,356 | 11,797,898 | 10.850 | 54 |
| 40/50/10 | all | 2,679,531 | 10,809,361 | 130,456,187 | 12.069 | 95 |

*Σ min(m, k) over the 10 runs (A81), beside C53 column (b) (= Σ min(1, k), checked equal):*

| stub | m = 1 (column (b)) | m = 3 | m = 5 | m = 10 | m = 20 |
|---|---|---|---|---|---|
| 10/60/30 | 1,514,381 | 2,845,510 (×1.879) | 3,444,667 (×2.275) | 4,091,673 (×2.702) | 4,540,544 (×2.998) |
| 40/50/10 | 2,679,531 | 5,605,371 (×2.092) | 7,069,898 (×2.638) | 8,625,634 (×3.219) | 9,994,428 (×3.730) |

*Information only, not a rule change:* the boundary SD of A, √(m · mean b / (K − 1)), i.e. the root
of the phase's mean per-prompt variance at which R_f(m) = 1, in percentage points (a phase
passes below it). m = 1 at b = 0.15 equals m = 3 at b = 0.05 by construction (same m · b).

| stub | phase | m=1, b 0.05 | m=1, b 0.10 | m=1, b 0.15 | m=3, b 0.05 | m=3, b 0.10 | m=3, b 0.15 |
|---|---|---|---|---|---|---|---|
| 10/60/30 | early | 6.12 | 8.65 | 10.59 | 10.59 | 14.98 | 18.35 |
| 10/60/30 | rising | 6.66 | 9.42 | 11.53 | 11.53 | 16.31 | 19.98 |
| 10/60/30 | peak | 8.05 | 11.39 | 13.95 | 13.95 | 19.73 | 24.16 |
| 10/60/30 | falling | 9.98 | 14.12 | 17.29 | 17.29 | 24.45 | 29.94 |
| 10/60/30 | late | 11.64 | 16.45 | 20.15 | 20.15 | 28.50 | 34.91 |
| 40/50/10 | early | 6.24 | 8.83 | 10.81 | 10.81 | 15.29 | 18.73 |
| 40/50/10 | rising | 6.57 | 9.30 | 11.38 | 11.38 | 16.10 | 19.72 |
| 40/50/10 | peak | 6.61 | 9.34 | 11.44 | 11.44 | 16.18 | 19.82 |
| 40/50/10 | falling | 6.78 | 9.59 | 11.74 | 11.74 | 16.61 | 20.34 |
| 40/50/10 | late | 7.12 | 10.08 | 12.34 | 12.34 | 17.45 | 21.37 |

*Calculator (`src/reuse_rule.py`):* R_f(m) as A78; PASS = R_f(m) < 1 in every phase under every
stub (σ² = 0 passes); choice m = 1, else 3, else the smallest m > 3 that passes (searched upward,
A81); Σ min(m, k); ICC(1,1) with the Shrout & Fleiss F-based 95% CI; bootstrap interval for R_f.
A78's synthetic tests pass (σ = 0 → 0, all k = 1 → 0, a hand-computed case 0.08/0.96, m = 3 = one
third of m = 1), plus the choice of m, Σ min(m, k), the boundary SD and a hand-computed ICC: 9
passed. Implementation choices (Claude Code, for Max to confirm): identical repeats give σ² = 0
exactly (floating-point variance is not used for them); **the bootstrap resamples each
situation's repeats with replacement, situations and group sizes fixed** — A78 does not name the
resampling unit.
*Max's answers (27 Nov 2026):* (1) bootstrap — report both: repeats only (situations and group
sizes fixed), and two-level (resample the phase's 4 situations, then the repeats within each);
information only. (2) exact 0 for identical repeats — approved. (3) no predictions for this part —
fine: it is deterministic counting, and C59 already holds the reuse prediction.

**C62 — Pilot step 3 (C59 Steps 3a–3c). Implementation fixed before any step-3 request (27 Nov
2026).** Script `experiments/step17_pilot3.py`; Max approved up to 50 + 15 + 420 = 485 requests;
concurrency 8; A79 settings; one ledger per step (`results/pilot/step3a|step3b|step3c/requests.jsonl`).
Console Credits: **not available; requested from the key owner** (Max has no console access).
Situation files are checked against C59's SHA-256 and every prompt is re-rendered with the v2
renderer and compared before sending. 3a: 3 repeats × 14 situations, sent repeat by repeat. 3b:
`experiments/step5_arm3_generate.py`'s extraction and A53 checks reused unchanged except that
the attribute list is PerceptionV2's and the check grid uses the v2 field names with population
15,000 (grid A) and 15,000 in grid B's population choices (v1: 3,000); rules 1–5 are generated
in parallel, then every failed rule again, round by round, until all pass or the cap; rules are
staged and copied to `src/arm3_rules/qwen_v2/` (with a manifest per A54) only if all 5 pass. 3c:
400 decisions sent in the order of `numpy.random.default_rng(20261128).permutation(400)` over
(situation, repeat) pairs listed situation by situation. Offline check passed first (fake client):
3a scoring, 3b regeneration after a failed A53 check and after a "length" finish, the 3b cap stop
with nothing frozen, 3c shuffled order and full scoring.

**C62 results, step 3a. [Measured facts only.]** Run 27 Nov 2026, `py -3.14
experiments/step17_pilot3.py --plan3a`, `--run3a`, `--score3a`; logs `results/pilot/step3a_run.log`,
`step3a_score.log`; `results/pilot/step3a/run.json`, `scores.json`; ledger
`results/pilot/step3a/requests.jsonl` (42 lines). Planned 42 decisions, cap 50, ≈ $0.0022 at
pay-as-you-go prices. **Requests 42**; HTTP 200 on all; 0 errors; finish_reason "stop" on all;
**tokens in 13,371 (313–324 per request), out 575 (13–14)**; `completion_tokens_details` null and
reasoning text 0 characters on all; **wall time 5.8 s** at concurrency 8 (median 0.94 s per
request). Console Credits: not available; requested from the key owner.

| situation | replies (A/B/C) | caution c (SD) | P(stay home) | valid / first attempt |
|---|---|---|---|---|
| D0 band 2 | 5/60/35 5/30/65 10/45/45 | 0.517 (0.153) | 0.067 | 3/3 / 3/3 |
| D0 band 8 | 10/55/35 5/45/50 5/60/35 | 0.600 (0.087) | 0.067 | 3/3 / 3/3 |
| D4 band 2 | 10/65/25 10/60/30 5/40/55 | 0.633 (0.161) | 0.083 | 3/3 / 3/3 |
| D4 band 8 | 15/70/15 ×3 | 0.850 (0.000) | 0.150 | 3/3 / 3/3 |
| D15 band 2 | 10/70/20 20/70/10 15/70/15 | 0.850 (0.050) | 0.150 | 3/3 / 3/3 |
| D15 band 8 | 5/80/15 10/75/15 30/65/5 | 0.883 (0.058) | 0.150 | 3/3 / 3/3 |
| D63 band 2 | 10/75/15 20/60/20 15/60/25 | 0.800 (0.050) | 0.150 | 3/3 / 3/3 |
| D63 band 8 | 5/70/25 10/75/15 45/35/20 | 0.800 (0.050) | 0.200 | 3/3 / 3/3 |
| D125 band 2 | 25/60/15 10/75/15 15/70/15 | 0.850 (0.000) | 0.167 | 3/3 / 3/3 |
| D125 band 8 | 5/40/55 15/60/25 15/60/25 | 0.650 (0.173) | 0.117 | 3/3 / 3/3 |
| Trise band 2 | 10/60/30 5/70/25 10/60/30 | 0.717 (0.029) | 0.083 | 3/3 / 3/3 |
| Trise band 8 | 25/60/15 25/60/15 30/50/20 | 0.833 (0.029) | 0.267 | 3/3 / 3/3 |
| Tfall band 2 | 5/60/35 15/60/25 15/60/25 | 0.717 (0.058) | 0.117 | 3/3 / 3/3 |
| Tfall band 8 | 30/50/20 5/60/35 35/60/5 | 0.800 (0.150) | 0.233 | 3/3 / 3/3 |

*Checks (C59, scored as C37):*
- (i) c(D125) > c(D0) for both agents — **PASS** (band 2 0.850 vs 0.517; band 8 0.650 vs 0.600).
- (ii) c(band 8) ≥ c(band 2) in all 7 histories — **FAIL: 6/7; fails at D125** (0.650 vs 0.850);
  holds at D0, D4, D15, D63 (0.800 = 0.800, tie passes), Trise, Tfall.
- (iii) c(Trise) ≥ c(Tfall) for both agents — **PASS** (band 2 0.717 = 0.717, tie passes; band 8
  0.833 vs 0.800).
- (iv) every decision valid within A61's attempts — **PASS** (42/42; first attempt 42/42; 0
  retries, 0 fallbacks).
- **Not all of (i)–(iv) pass, so v2 is NOT frozen (`prompts/frozen_v2/` not created), and per C59
  and Max's instruction steps 3b and 3c were NOT run (0 requests). Reported to Max for decision;
  no rewording (A66).**
- *Predictions vs outcome:* (iv) pass (planning chat, high) — as predicted; (ii) pass (medium) —
  **wrong**; (i) pass (medium) — as predicted; (iii) pass (about 50%) — as predicted (passes, on a
  tie for band 2); (ii) fails on a D history if it fails at all, not on T (Claude Code, low) — as
  predicted (D125). Step 3c's prediction (m = 1 passes) is not scored: 3c not run.


**C63 — Step 3a re-score. PRE-REGISTRATION, written 27 Nov 2026 before any re-score request.**
[Decision, Max, 27 Nov 2026.] **Why:** 3 repeats are too few for Qwen's repeat noise (band 8 at
D125: SD 0.173 against a 0.20 gap, C62). **Decided after seeing the 3a result, and recorded as
such.**
- *Design:* the same 14 situations (`results/pilot/situations_a62.json`, SHA-256 checked against
  C59; every prompt re-rendered and compared), **20 fresh repeats each = 280 decisions, cap 300**,
  concurrency 8, A79 settings, ledger `results/pilot/step3a_rescore/requests.jsonl`.
- *Verdict:* checks (i)–(iv) scored exactly as C59 on the **20 fresh repeats only. This is the
  final 3a verdict; no further reruns.** Also reported, information only: the pooled 23 repeats
  (C62's 3 + these 20), and for every comparison the difference in mean caution with its standard
  error (√(s₁²/n₁ + s₂²/n₂), repeat SDs with ddof 1).
- *If all four pass:* freeze v2 per C59, then run 3b and 3c exactly as C59/C62 (caps 15 and 420).
- *If any fails:* freeze v2 anyway; record the failed check(s) as a finding about Qwen, and record
  in section D that the A62 checks become a reported diagnostic for v2 rather than a freeze gate
  (A66 closed rewording, so there is no alternative wording to select). Then run 3b and 3c as above.
- *Predictions (Claude Code) [Speculation]:* (iv) pass (high); (i) pass (medium-high); (ii) pass
  (low-medium, about 45%; all 7 comparisons must hold); (iii) pass (about 50%).

**C63 results — step 3a re-score, the final 3a verdict. [Measured facts only.]** Run 27 Nov 2026,
`py -3.14 experiments/step17_pilot3.py --plan3a-rescore`, `--run3a-rescore`, `--score3a-rescore`;
logs `results/pilot/step3a_rescore_run.log`, `step3a_rescore_score.log`; `step3a_rescore/run.json`,
`scores.json`, `scores_pooled23.json`; ledger `step3a_rescore/requests.jsonl` (280 lines). Planned
280 decisions, cap 300, ≈ $0.0149 at pay-as-you-go prices. **Requests 280**; HTTP 200 on all; 0
errors; finish "stop" on all; **tokens in 89,140 (313–324 per request), out 3,831 (12–14)**; no
reasoning-token count, 0 reasoning characters; **wall 29.9 s** (median 0.83 s per request).
Credits: not available; requested from the key owner.

| situation | c, 20 fresh (SD) | P(stay), 20 fresh | c, pooled 23 |
|---|---|---|---|
| D0 band 2 / band 8 | 0.635 (0.165) / 0.693 (0.160) | 0.071 / 0.095 | 0.620 / 0.680 |
| D4 band 2 / band 8 | 0.730 (0.119) / 0.792 (0.065) | 0.085 / 0.125 | 0.717 / 0.800 |
| D15 band 2 / band 8 | 0.767 (0.108) / 0.850 (0.079) | 0.120 / 0.130 | 0.778 / 0.854 |
| D63 band 2 / band 8 | 0.797 (0.062) / 0.855 (0.071) | 0.135 / 0.168 | 0.798 / 0.848 |
| D125 band 2 / band 8 | 0.722 (0.140) / 0.820 (0.113) | 0.103 / 0.140 | 0.739 / 0.798 |
| Trise band 2 / band 8 | 0.738 (0.160) / 0.842 (0.067) | 0.113 / 0.197 | 0.735 / 0.841 |
| Tfall band 2 / band 8 | 0.755 (0.089) / 0.845 (0.074) | 0.115 / 0.158 | 0.750 / 0.839 |

*Verdict on the 20 fresh repeats (C59 scoring):* **(i) PASS** (band 2 0.722 > 0.635; band 8 0.820 >
0.693); **(ii) PASS, 7/7**; **(iii) FAIL** (band 2 0.738 < 0.755; band 8 0.842 < 0.845); **(iv)
PASS** (280/280 valid; first attempt 280/280; 0 retries, 0 fallbacks). **Not all pass.** Pooled 23
(information only): (i) pass, (ii) 7/7, (iii) fails for band 2 (0.735 < 0.750) and passes for band
8 (0.841 ≥ 0.839), (iv) 322/322.

*Differences in mean caution, SE = √(s₁²/n₁ + s₂²/n₂) (information only):*

| comparison | 20 fresh: diff (SE) | pooled 23: diff (SE) |
|---|---|---|
| (i) D125 − D0, band 2 | +0.087 (0.048) | +0.120 (0.045) |
| (i) D125 − D0, band 8 | +0.127 (0.044) | +0.117 (0.042) |
| (ii) band 8 − band 2, D0 | +0.057 (0.051) | +0.061 (0.047) |
| (ii) D4 | +0.062 (0.030) | +0.083 (0.029) |
| (ii) D15 | +0.082 (0.030) | +0.076 (0.027) |
| (ii) D63 | +0.058 (0.021) | +0.050 (0.019) |
| (ii) D125 | +0.098 (0.040) | +0.059 (0.040) |
| (ii) Trise | +0.105 (0.039) | +0.107 (0.034) |
| (ii) Tfall | +0.090 (0.026) | +0.089 (0.025) |
| (iii) Trise − Tfall, band 2 | −0.017 (0.041) | −0.015 (0.036) |
| (iii) Trise − Tfall, band 8 | −0.003 (0.022) | +0.002 (0.022) |

**Finding about Qwen (C63):** on v2, qwen3.8-flash's caution does not differ between rising and
falling deaths at the same past-week total (check (iii) fails on the fresh repeats; the differences
are −0.017 and −0.003, each within one SE of 0). Per C63, **v2 is frozen anyway** (below), and the
A62 checks are a reported diagnostic for v2 (D18). *Predictions vs outcome (C63, Claude Code):*
(iv) pass — as predicted; (i) pass — as predicted; (ii) pass (about 45%) — as predicted; (iii) pass
(about 50%) — **wrong**.

*v2 frozen (C63), 27 Nov 2026* (`--freeze-v2-c63`, byte copies of the C58 drafts; `.gitattributes`
marks `prompts/frozen_v2/**` `-text`): **`prompts/frozen_v2/arm2_template_v2.txt`, 997 characters,
SHA-256 `fc75ff228eec760454b2a63f98a09a7be756791a50d6b54395f5029152533259`;
`prompts/frozen_v2/arm3_instruction_v2.txt`, 3,280 characters, SHA-256
`a4c50433aff063419169c3753e1569cb234dd60bc0690ce286a748f810bb7ed9`.**

**C62 results, step 3b — arm-3 rules regenerated with Qwen. [Measured facts only.]** `--plan3b`
(5 generations, cap 15, ≈ $0.003 at assumed sizes), `--run3b`; log `results/pilot/step3b_run.log`;
`step3b/run.json`; ledger `step3b/requests.jsonl` (15 lines); rejected replies in
`results/pilot/step3b/staged/`. Instruction `prompts/frozen_v2/arm3_instruction_v2.txt` (hash
checked); A79 settings, max_tokens 8192; A53 grid 82,208 points (62,208 structured + 20,000 random).
**Requests 15 = the cap**; HTTP 200 on all; 0 transport errors; finish "stop" on all 15 (no
"length"); **tokens in 15,255 (1,017 per request), out 31,742 (1,537–2,969)**; no reasoning-token
count, 0 reasoning characters; **wall 138.1 s**.

| rule | attempt | A53 result | output tokens |
|---|---|---|---|
| 1 | 1 | PASS | 1,993 |
| 2 | 1 | FAIL (2) probabilities: sum = 100.0 | 2,049 |
| 2 | 2 | FAIL (1) runs: OverflowError (math range error) | 1,537 |
| 2 | 3 | FAIL (1) runs: OverflowError (math range error) | 2,403 |
| 2 | 4 | FAIL (2) probabilities: sum = 100.0 | 2,203 |
| 2 | 5 | PASS | 2,276 |
| 3 | 1 | PASS | 1,852 |
| 4 | 1 | FAIL (2) probabilities: sum = 100.0 | 1,927 |
| 4 | 2 | FAIL (2) probabilities: sum = 1.000001 | 2,259 |
| 4 | 3 | FAIL (1) runs: UnboundLocalError | 1,914 |
| 4 | 4 | PASS | 2,969 |
| 5 | 1 | FAIL (2) probabilities: sum = 100.0 | 1,870 |
| 5 | 2 | FAIL (2) probabilities: sum = 100.0 | 2,239 |
| 5 | 3 | FAIL (2) probabilities: sum = 1.000001 | 1,637 |
| 5 | 4 | PASS | 2,614 |

- 10 of 15 generations failed an A53 check (5 × sums of 100 instead of 1, 2 × sums of 1.000001,
  2 × OverflowError, 1 × UnboundLocalError); every failure was regenerated (A51) and logged. **All
  5 rules passed within the cap (the 15th request produced the last one).**
- **Frozen per A54 in `src/arm3_rules/qwen_v2/`** (rule_k.py, rule_k_reply.txt, manifest.json with
  code and reply SHA-256, prompt file and hash, settings, model served "qwen3.8-flash" — the API
  returns no snapshot or version identifier — and the generation log; frozen 2026-11-27T08:13:07Z).
  Code SHA-256 (first 16 hex digits): rule 1 `8c8771f60c656735`, rule 2 `5a33e85640976993`, rule 3
  `ca94983ba20854e2`, rule 4 `c91ae77ccc41d48f`, rule 5 `9c6f8a40ac615bdb` (full values in the
  manifest). The Haiku rules (`src/arm3_rules/v1/`) are untouched. No C59 prediction for 3b.

**C62 results, step 3c — repeat pilot. [Measured facts only.]** `--plan3c` (400 decisions, cap 420,
≈ $0.0212), `--run3c`, `--score3c`; logs `results/pilot/step3c_run.log`, `step3c_score.log`;
`step3c/run.json` (incl. the sent order), `scores.json`; ledger `step3c/requests.jsonl` (400 lines,
400 distinct keys). Order = `default_rng(20261128).permutation(400)`. **Requests 400**; HTTP 200 on
all; 0 errors; finish "stop"; **tokens in 126,020 (310–319), out 5,357 (12–14)**; no
reasoning-token count, 0 reasoning characters; **wall 68.5 s** (median 0.84 s per request).
**Invalid replies 0 (400/400 valid at the first attempt); fallbacks 0.**

| situation | phase | day | band | action | mean A | SD A (pp) | mean A+B | SD A+B (pp) |
|---|---|---|---|---|---|---|---|---|
| early0 | early | 11 | 7 | normal | 0.049 | 4.02 | 0.198 | 13.90 |
| early1 | early | 4 | 7 | stay_home | 0.315 | 24.50 | 0.930 | 4.10 |
| early2 | early | 5 | 4 | normal | 0.034 | 2.83 | 0.170 | 8.49 |
| early3 | early | 2 | 4 | normal | 0.070 | 2.51 | 0.417 | 11.62 |
| rising0 | rising | 30 | 1 | precautions | 0.155 | 7.59 | 0.825 | 6.39 |
| rising1 | rising | 18 | 8 | precautions | 0.170 | 9.23 | 0.900 | 6.07 |
| rising2 | rising | 34 | 4 | precautions | 0.170 | 7.15 | 0.880 | 5.71 |
| rising3 | rising | 34 | 7 | stay_home | 0.762 | 8.09 | 0.956 | 1.47 |
| peak0 | peak | 36 | 6 | normal | 0.125 | 5.50 | 0.627 | 15.17 |
| peak1 | peak | 39 | 5 | stay_home | 0.545 | 6.86 | 0.942 | 1.83 |
| peak2 | peak | 41 | 4 | precautions | 0.125 | 5.26 | 0.942 | 2.45 |
| peak3 | peak | 38 | 6 | precautions | 0.120 | 4.97 | 0.907 | 5.91 |
| falling0 | falling | 80 | 3 | stay_home | 0.318 | 12.17 | 0.885 | 6.09 |
| falling1 | falling | 46 | 6 | precautions | 0.198 | 8.81 | 0.910 | 5.28 |
| falling2 | falling | 47 | 0 | precautions | 0.155 | 8.09 | 0.892 | 5.91 |
| falling3 | falling | 81 | 1 | precautions | 0.095 | 3.20 | 0.895 | 4.84 |
| late0 | late | 135 | 4 | precautions | 0.080 | 2.51 | 0.775 | 10.58 |
| late1 | late | 109 | 3 | precautions | 0.158 | 4.67 | 0.853 | 5.73 |
| late2 | late | 126 | 8 | stay_home | 0.562 | 26.50 | 0.938 | 2.75 |
| late3 | late | 94 | 3 | precautions | 0.143 | 5.45 | 0.868 | 5.20 |

Per-situation SD of A: **median 6.18 pp, max 26.50 pp** (20 situations × 20 repeats).

*A78 on A (the rule):*

| stub | phase | mean σ² | mean b | R(1) | R(3) | R(1) 95%, repeats only | R(1) 95%, two-level |
|---|---|---|---|---|---|---|---|
| 10/60/30 | early | 0.01577 | 0.0899 | **2.346** | 0.782 | [1.638, 2.843] | [0.162, 3.500] |
| 10/60/30 | rising | 0.00649 | 0.1486 | 0.492 | 0.164 | [0.342, 0.595] | [0.312, 0.636] |
| 10/60/30 | peak | 0.00324 | 0.1431 | 0.175 | 0.058 | [0.124, 0.211] | [0.119, 0.224] |
| 10/60/30 | falling | 0.00754 | 0.1480 | 0.255 | 0.085 | [0.174, 0.312] | [0.119, 0.343] |
| 10/60/30 | late | 0.01900 | 0.1436 | 0.489 | 0.163 | [0.236, 0.681] | [0.043, 0.939] |
| 40/50/10 | early | 0.01577 | 0.0899 | **2.252** | 0.751 | [1.572, 2.729] | [0.156, 3.359] |
| 40/50/10 | rising | 0.00649 | 0.1486 | 0.505 | 0.168 | [0.351, 0.611] | [0.321, 0.653] |
| 40/50/10 | peak | 0.00324 | 0.1431 | 0.260 | 0.087 | [0.185, 0.313] | [0.178, 0.333] |
| 40/50/10 | falling | 0.00754 | 0.1480 | 0.554 | 0.185 | [0.378, 0.675] | [0.258, 0.743] |
| 40/50/10 | late | 0.01900 | 0.1436 | **1.303** | 0.434 | [0.629, 1.816] | [0.113, 2.505] |

**A78/A81 decision: m = 1 FAILS** (R(1) ≥ 1 in early under both stubs and in late under 40/50/10);
**m = 3 PASSES** (largest R(3) 0.782) → **m = 3.** Σ min(3, k) over C61's runs: **2,845,510
(10/60/30) and 5,605,371 (40/50/10)**, ×1.879 and ×2.092 of C53 column (b) (C61).
*Same R for A + B (finding only):* every R(1) < 1 (largest 0.917, 10/60/30 early), so m = 1 would
pass for A + B. *ICC(1,1) (20 situations × 20 repeats):* **A 0.780 [95% CI 0.665, 0.885]; A + B
0.913 [0.855, 0.958].** The two largest SDs of A belong to the early and late draws set to
stay_home (early1 24.50 pp, late2 26.50 pp).
*Predictions vs outcome:* step 3c m = 1 passes (planning chat, low, close to even) — **wrong**
(m = 3). Console Credits for step 3: not available; requested from the key owner.


**C64 — Stay-home sensitivity of the reuse result. PRE-REGISTRATION, written 27 Nov 2026 before
computing. Information only: m = 3 stands (A78 was fixed in advance).** [Design: Max, 27 Nov 2026.]
Inputs: C62 step 3c's repeat-pilot answers (A, after A64 rescaling) and C61's group sizes (both
stubs, 10 runs each). R(1) per phase and stub, formula as A78, recomputed two ways:
- (a) the 5 situations switched to stay home (early1, rising3, peak1, falling0, late2) left out:
  mean σ² and mean b over each phase's other 3 situations.
- (b) those 5 situations weighted, within their phase, by the stub's actual stay-home share of
  deciders in that phase, w_f = Σk over (day, prompt) groups whose current action is stay_home /
  Σk over all groups of the phase (the 10 runs of the stub, C61's runs, re-run to read the action
  in each group key; group sizes are checked equal to C61's); the other 3 share 1 − w_f equally.
  So mean σ² = w_f σ²_home + (1 − w_f) × (mean of the other 3), and the same for mean b.
- Also reported: w_f per stub and phase, and R(3) for (a) and (b).
- *Predictions:* none. The repeat-pilot inputs (C62) were already seen, and this is deterministic
  arithmetic on them.

**C64 results. [Measured facts only; information only — m = 3 stands.]** Run 27 Nov 2026,
`py -3.14 experiments/step16_reuse_groups.py --sim` (re-run storing each group's action; `--score`
output byte-identical to C61's), then `py -3.14 experiments/step17_pilot3.py --c64`; log
`results/pilot/c64.log`, `results/pilot/step3c/c64.json`.

| stub | phase | w_f | R(1), all 4 equal (C62) | (a) R(1) without | (a) R(3) | (b) R(1) weighted | (b) R(3) |
|---|---|---|---|---|---|---|---|
| 10/60/30 | early | 0.0891 | 2.346 | 0.284 | 0.095 | **1.334** | 0.445 |
| 10/60/30 | rising | 0.1019 | 0.492 | 0.529 | 0.176 | 0.514 | 0.171 |
| 10/60/30 | peak | 0.1043 | 0.175 | 0.196 | 0.065 | 0.186 | 0.062 |
| 10/60/30 | falling | 0.1031 | 0.255 | 0.205 | 0.068 | 0.228 | 0.076 |
| 10/60/30 | late | 0.1003 | 0.489 | 0.065 | 0.022 | 0.263 | 0.088 |
| 40/50/10 | early | 0.3322 | 2.252 | 0.272 | 0.091 | **2.552** | 0.851 |
| 40/50/10 | rising | 0.3902 | 0.505 | 0.543 | 0.181 | 0.486 | 0.162 |
| 40/50/10 | peak | 0.3746 | 0.260 | 0.292 | 0.097 | 0.249 | 0.083 |
| 40/50/10 | falling | 0.4001 | 0.554 | 0.444 | 0.148 | 0.605 | 0.202 |
| 40/50/10 | late | 0.4000 | 1.303 | 0.173 | 0.058 | **1.755** | 0.585 |

- (a) Without the stay-home situations every R(1) < 1 (largest 0.543): m = 1 would pass.
- (b) Weighted by the actual stay-home share, R(1) ≥ 1 in early under both stubs and in late under
  40/50/10: m = 1 would fail; every R(3) < 1 (largest 0.851): m = 3 passes.
- The m = 1 failure in C62 comes from the stay-home situations: in early, the 10/60/30 stub's
  stay-home share is 0.089, yet weighting by it still gives R(1) = 1.334.


**C65 — Pilot step 4 built offline (C59 Step 4). [Measured facts only; no API call.]** 27 Nov 2026.
Script `experiments/step18_arm2_run.py` (`--offline`, `--plan`, `--run`, `--summary`,
`--check-ledger`); logs `results/pilot/step4_plan.log`, `step4_offline.log`. Client
`src/qwen_client.py` unchanged.
- *Run:* S1, N = 1,000 (`build_population(N=1000, seed=0)`), seed 0, 10 initial infected, 7-day
  window, p = 0.3, A55 stop, 600-day cap, frozen v2 template (hash checked and equal to the
  renderer's), A79 settings; days in order; the day's missing answers requested at concurrency 8.
- *Reuse m = 3 (A78/A81), keys per A80:* the asked agents are grouped by the SHA-256 of their exact
  v2 prompt; a group of k gets min(3, k) answers, key "S1|1000|0|<sha>|<answer index>". After all
  of the day's answers are stored, each asked agent (ascending agent index) draws its answer index
  and then one uniform for its action from the decision stream (A52/A56). An answer still invalid
  after A61's attempts is stored as a fallback; every agent assigned to it keeps its current action.
- *Store and ledger:* `results/pilot/step4/answers.jsonl` (one line per answer key, appended,
  flushed and fsynced as each reply arrives); ledger `results/pilot/step4/requests.jsonl`, cap
  50,000. *Pauses (resumable):* the cap; a transport error that survives the client's retries
  (`transport_error` checked by the runner; not an A61 fallback); Ctrl+C (in-flight requests are
  finished and stored first). *Resume:* the same command replays from day 0 with stored answers and
  sends only answers not yet stored. *Outputs:* `outputs.npz` (world series + per-day arm-2 counts,
  identical across restarts) and `summary.json` / `summary_paused.json` (session-dependent counts).
- *Offline test (fake client; reply a fixed function of the key; random delays 0–3 ms; N = 1,000):*
  (A) uninterrupted: 10,524 requests, 11,120 decisions, last asking day 91, every key requested
  once. (B) one key given 503 on all 3 attempts (1 + 2 client retries): paused; resumed and
  completed; outputs bit-identical to A; every key answered exactly once (the failing key sent 4
  times in all: 3 × 503, then once on resume). (C) cap 5,262: paused; a restart under the same cap
  sent 0 requests; a raised cap completed; bit-identical; every key requested exactly once. (D) stop
  flag set mid-run (the Ctrl+C path without the signal): paused, in-flight replies stored; resume
  completed; bit-identical; every key exactly once. `--check-ledger` found 0 keys re-sent after a
  valid answer in B, C and D. The Ctrl+C signal itself is not exercised offline (C59's live check).
  A first offline attempt failed the bit-identity check only because the per-day count of answers
  *sent* (which depends on what was already stored) was saved in `outputs.npz`; it now goes to the
  summary instead.
- *Note for the live check:* a key can legitimately appear more than once in the ledger (A61
  retries of an invalid reply, transport retries); `--check-ledger` separates these from keys
  re-sent after a valid answer, which is what "no repeated key" must mean.
- *Plan (`--plan`, stub dry runs, no API):* stub 10/60/30: 18,063 decisions, 110 asking days, 14,365
  distinct (day, prompt), calls at m = 3 **17,625**; stub 40/50/10: 23,692 decisions, 84 asking
  days, 17,945 distinct, calls at m = 3 **23,028**. At 7.44 requests/s (C60, measured):
  **39.5 and 51.6 min**. Pay-as-you-go equivalent (C57): **$0.93 and $1.22**. Assumed: Qwen's
  answers give a similar epidemic length to the stubs (they will not exactly; C59's prediction was
  17,000–48,000 requests); A61 retries add requests. Credits: not available.
- *Pause messages (added 1 Dec 2026):* on a transport-error pause the runner prints and stores
  (`pause_reason`, `pause_hint` in `summary_paused.json`) the HTTP status and Alibaba's error code
  and message — never the key — and one hint: code or message containing "insufficient_quota" (or
  "quota … exhausted") → "Credits exhausted: ask the key owner to top up, then run the same
  command to resume"; any other 429 → "Rate limited: wait a few minutes, then resume"; otherwise a
  generic transport hint. Offline fake-client tests: (E) 429 insufficient_quota → paused with the
  quota hint; resume completed, bit-identical to A; (F) 429 "Throttling.RateQuota" → paused with
  the rate-limit hint. Alibaba's exact error body for an exhausted Token Plan is known only from
  the docs' wording ("429 insufficient_quota: Your token-plan quota has been exhausted."), not
  from a live reply.
- *Credits (Max, 1 Dec 2026):* the live run goes ahead **without a before-run Credits reading**
  (the key owner is unavailable). Credits are to be matched later from the console's Usage
  Analysis using the ledger timestamps (`results/pilot/step4/requests.jsonl`, field `t`).
- *Graceful stop file (commit ab17409, 1 Dec 2026):* at the end of each simulated day on which
  agents were asked (after all of that day's replies are stored), the runner checks for
  `results/pilot/step4/STOP`; if present it deletes the file, prints "PAUSED: stop file", writes
  `summary_paused.json` and exits normally. Resume is the same command, exactly as after Ctrl+C.
  Offline fake-client test (G): STOP created at request 3,509 of the uninterrupted run's 10,524 →
  paused after asking day 13 with 3,735 requests, every one stored, STOP deleted; resume
  completed, outputs bit-identical to the uninterrupted run, every key requested exactly once,
  `--check-ledger` 0 keys re-sent after a valid answer. Tests A–F still pass (172 s in all).

**C65 results — step 4 live run. [Measured facts only.]** Run 1 Dec 2026 on Max's approval (up to
50,000 requests), lab Token Plan key, A79 settings, concurrency 8. `--plan` first (stub estimate
17,625–23,028 calls at m = 3, 39.5–51.6 min, $0.93–$1.22 pay-as-you-go). Launched in the background
(`py -3.14 -u experiments/step18_arm2_run.py --run`, all output to `results/pilot/step4/run.log`).
**Resume test (graceful stop file):** the STOP file was created about 10 minutes in (15:37:27 +08:00);
session 1 printed "PAUSED: stop file" after asking day 17 (5,041 requests, 5,040 answers stored,
wall 722 s) and deleted STOP; the same command was started again and replayed days 0–17 with 0
requests sent, sending new requests from day 18; session 2 printed "COMPLETE" (18,709 requests,
wall 2,294 s). Files: `answers.jsonl`, `requests.jsonl`, `requests.responses.jsonl`, `run.log`,
`outputs.npz`, `summary.json`, `summary_paused.json`. Console Credits: **not available** (no
before- or after-run reading; to be matched from Usage Analysis with the ledger timestamps).
- **Requests 23,750** (ledger; cap 50,000); answers stored 23,749 (0 duplicates in the store).
  HTTP 200 on 23,749; **1 transport error: an APITimeoutError (no HTTP status, the client's 120 s
  timeout) in session 1, recovered by the client's retry** (no pause). Invalid replies 0
  (23,749/23,749 valid at the first attempt); A61 retries 0; **fallbacks 0**.
- **`--check-ledger`:** 23,750 lines, 23,749 distinct keys; 1 key with two lines (the timeout
  retry); **0 keys re-sent after a valid answer**; 0 lines without a recorded response.
- **Tokens: in 7,449,666 (309–323 per request, mean 313.7), out 317,802 (12–14, mean 13.4)**;
  `completion_tokens_details` null and reasoning text 0 characters on every reply; finish "stop".
  Pay-as-you-go equivalent (C57 prices): $1.27.
- **Seconds per request: median 0.83, 95th percentile 1.09, max 120.06 (the timeout).**
  **Sustained requests per second (requests / time spent fetching): session 1 6.98 (includes the
  timeout and the client's 60 s wait), session 2 8.16, whole run 7.88.** Wall time 3,016 s in all
  (50.3 min: 722 + 2,294).
- **Epidemic (S1, N = 1,000, seed 0, arm 2 with Qwen, m = 3):** 143 asking days (0–142), 24,237
  decisions, 23,749 answers needed (reuse saved 488 calls); last day with E + I > 0: 141; **peak
  prevalence 67 on day 45; final S 0.351; total infected 649.**
- *C59 predictions vs outcome:* step 4 17,000–48,000 requests (low) — as predicted (23,750);
  epidemic over before day 600 (medium-low) — as predicted (last E + I on day 141). The stub
  estimate (17,625–23,028) was exceeded by 722 requests (+3.1%); the Qwen run asked on 143 days vs
  the stubs' 84–110.

*Full-scenario estimate for the owner (S1, N = 15,000, 10 runs; C59's formula):*

| input | value | status |
|---|---|---|
| calls, one answer per prompt (C53 column (b)) | 1,514,381 (10/60/30 stub) – 2,679,531 (40/50/10 stub) | measured on stub dry runs; the stubs stand in for Qwen's behaviour (assumed) |
| m = 3 factor Σmin(3,k) / Σmin(1,k) (C61) | ×1.879 – ×2.092 → **2,845,510 – 5,605,371 calls** | measured on the same stub runs |
| sustained requests per second | 7.88 (step 4, concurrency 8) | measured at N = 1,000; assumed to hold at N = 15,000 |
| tokens per call | 313.7 in, 13.4 out | measured (step 4) |

- **Time: 100.3 – 197.6 h (4.2 – 8.2 days) for the 10 runs, i.e. 10.0 – 19.8 h per run**, at
  concurrency 8 run continuously. **If arm 2 keeps the epidemic going to day 600, calls can be about
  3× higher (C52): up to 301 – 593 h (12.5 – 24.7 days).**
- Pay-as-you-go equivalent at C57 prices ($0.0000533 per call measured): $151.8 – $299.0 for the 10
  runs ($455 – $897 at 3×). **Token Plan Credits: not available** (no Credit rate is published for
  qwen3.8-flash and no console reading was taken).
- Step 4's own call count is not used in this estimate (C59 clarification 3); only its speed and
  tokens per call are.


**C66 — Step 15: arm 3 with the Qwen rules at N = 15,000, the run-count check, the mixed-reuse
count. PRE-REGISTRATION, written 1 Dec 2026 before any step-15 run. No API calls.** [Design: Max,
1 Dec 2026.] Script `experiments/step19_arm3_qwen.py`.

*Part A — arm 3, real runs.* Rules: the 5 frozen Qwen v2 rules (`src/arm3_rules/qwen_v2/`, each
code hash checked against the manifest before use; the Haiku rules untouched), run through an
arm-3 decision function that builds the PerceptionV2 vector (7-day fields, as the v2 prompt and
the step-4 runner) and draws actions from the decision stream exactly as `Arm3Rule` (A52).
Setup identical to what arm 2 will use: shared world, S1/S2/S3, N = 15,000 frozen quota
population, seeds 0–9 (as C55), 7-day signal of 70%-reported deaths, per-agent f_D, p = 0.3, A55
stop, 600 days. Arm 1 and the no-behaviour controls: C55's cached runs (`step12_runs.npz`) are
reused only if every setting matches exactly; checked by comparing settings and by re-running
seed 0 of arm 1 and of the control in each scenario and requiring bit-identical outputs;
otherwise they are re-run. Scoring as C55/C39 (`step12_n15k_checks.summ`): stretch (mean ratio
of T10–90 with bootstrap CI, median, runs > ×1.5), peak reduction, final S, attack size, death
responsiveness (E24, lag-0, vs the 28-day signal as in C55; also vs the world's 7-day signal,
information), runs active at day 600, EpidemicKabu waves, the E26 check (information only);
denominators printed. Caution for arm 3 = (precautions + stay home) / deciders (C39); arm 1's =
precautions / deciders (C55). Arm-3 mean and spread (SD, min–max) over the 5 rules (A51).
*Timing:* seed 0 of every kind first; projected total printed; stop and report if over 60 min.

*Part B — how many runs does arm 2 need? (information for Max's decision.)* For S1, S2, S3 and
each of peak reduction (per run, 1 − peak I / same-seed control peak I), final S and stretch (per
run, T10–90 / same-seed control T10–90): between-run SD for arm 1 and each Qwen rule; for every
pair of the 6 arms (arm 1 + 5 rules, 15 pairs) the paired difference over the same seeds, its SE
(SD of the paired differences / √n) and whether it is separated (|mean difference| > 2 SE), with
all 10 seeds and with seeds 0–4 only. **Max's rule, fixed now: arm 2 uses 5 runs per scenario if
every pair separated with 10 seeds is also separated with seeds 0–4, on all three metrics in S1;
otherwise 10.** The same check is reported for S2 and S3 (information only). Caveat: arm 2's own
gaps are unknown, so arm 1 and arm 3 stand in for them.

*Part C — mixed reuse count (information only, no rule change).* From C61's group data (both
stubs, 10 runs each, groups with their current action): total calls for m = 1 everywhere; m = 3
everywhere; m = 3 only for groups whose current action is stay_home and m = 1 for all others.
Beside them, C64(a)'s R(1) values for the non-stay-home situations.

*Predictions (Claude Code) [Speculation]:* (1) Part A seed-0 timing projects under 60 min
(medium). (2) C55's cache passes the bit-identity check (high; `src/shared_world.py`,
`population.py` and `model.py` are unchanged since before step 12). (3) In S1 at least 3 of the 5
Qwen rules give a larger peak reduction than arm 1's 41.2% (low). (4) The 5 rules spread widely:
S1 peak-reduction range across rules > 20 percentage points (medium). (5) No rule meets the C42
pass mark in any scenario (medium-high). (6) Death responsiveness (E24) ≥ 0.3 for at least 4 of
the 5 rules in S1 (medium). (7) Part B verdict: 10 runs (medium-low; some pairs will be close).
(8) Part C: the mixed count lies between the m = 1 and m = 3 counts and is nearer m = 1 under the
10/60/30 stub than under 40/50/10 (high).

**C66 results. [Measured facts only.]** Run 1 Dec 2026, `py -3.14 experiments/step19_arm3_qwen.py
--timing`, `--sim`, `--score`; logs `results/step19/timing.log`, `sim.log`, `score.log`; runs
`results/step19/arm3_qwen_runs.npz`, scores `scores.json`. New: `Arm3RuleV2` in `src/arm3.py`
(v2 Perception; `load_rule` takes the rule folder; `tests/test_arm3.py` 11 passed). No API calls.
- *Checks:* the 5 Qwen rules' code hashes match the manifest. C55's cache was reused: arm 1 and the
  controls use the same calls as `step12.run_arm1` (N = 15,000, seeds 0–9, window 7, detection
  0.7, per-agent f_D, 600 days; `src/shared_world.py`, `population.py`, `model.py` unchanged since
  before step 12), and the seed-0 re-runs of arm 1 and the control in S1, S2 and S3 are
  bit-identical to the cache (every stored series).
- *Timing:* seed 0 of every kind 28 s wall for 21 runs; projection 2.3 min; actual 150 arm-3 runs
  3.2 min (3–59 s each) + wave counts 1.6 min.

*Part A (n = 10 runs per row; stretch = ratio of mean T10–90 with 95% bootstrap CI; E24 DR =
lag-0 Spearman vs the 28-day signal as C55, with the number of runs on which it is defined):*

| scen | arm | stretch [CI] | median | runs > ×1.5 | peak red % | final S (SD) | attack | active d600 | waves | E24 DR (n) | E26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | arm 1 | ×1.51 [1.36, 1.67] | ×1.53 | 5/10 | 41.2 | 0.2803 (0.0370) | 0.720 | 0/10 | 1.10 | +0.919 (10) | PASS |
| S1 | rule 1 | ×3.86 [3.62, 4.09] | ×3.87 | 10/10 | 83.1 | 0.4979 (0.0248) | 0.502 | 0/10 | 1.10 | +0.009 (10) | FAIL |
| S1 | rule 2 | ×5.77 [3.86, 8.01] | ×4.56 | 10/10 | 98.7 | 0.9445 (0.0606) | 0.056 | 0/10 | 2.20 | +0.174 (10) | FAIL |
| S1 | rule 3 | ×1.03 [1.02, 1.04] | ×1.04 | 0/10 | 2.4 | 0.0658 (0.0039) | 0.934 | 0/10 | 1.00 | +0.370 (10) | FAIL |
| S1 | rule 4 | ×2.00 [1.93, 2.08] | ×1.98 | 10/10 | 52.4 | 0.2178 (0.0082) | 0.782 | 0/10 | 1.00 | +0.193 (10) | FAIL |
| S1 | rule 5 | ×1.18 [1.13, 1.23] | ×1.19 | 0/10 | 14.1 | 0.0895 (0.0114) | 0.911 | 0/10 | 1.00 | +0.086 (10) | PASS |
| S2 | arm 1 | ×2.26 [1.52, 3.65] | ×1.64 | 6/10 | 69.6 | 0.6646 (0.0412) | 0.335 | 0/10 | 1.40 | +0.833 (10) | PASS |
| S2 | rule 1 | ×2.21 [1.54, 3.04] | ×1.76 | 6/10 | 98.5 | 0.9776 (0.0220) | 0.022 | 0/10 | 1.80 | +0.060 (7) | FAIL |
| S2 | rule 2 | ×0.78 [0.48, 1.14] | ×0.58 | 1/10 | 99.2 | 0.9964 (0.0014) | 0.004 | 0/10 | 1.10 | +0.457 (5) | FAIL |
| S2 | rule 3 | ×1.03 [1.03, 1.04] | ×1.02 | 0/10 | 3.6 | 0.2161 (0.0084) | 0.784 | 0/10 | 1.10 | +0.551 (10) | FAIL |
| S2 | rule 4 | ×2.87 [2.73, 3.03] | ×2.83 | 10/10 | 77.9 | 0.5409 (0.0163) | 0.459 | 0/10 | 1.20 | +0.104 (10) | FAIL |
| S2 | rule 5 | ×1.10 [1.06, 1.14] | ×1.09 | 0/10 | 11.4 | 0.2250 (0.0129) | 0.775 | 0/10 | 1.10 | +0.220 (10) | FAIL |
| S3 | arm 1 | ×1.31 [1.15, 1.45] | ×1.29 | 4/10 | 30.7 | 0.2434 (0.0460) | 0.757 | 0/10 | 1.00 | +0.907 (10) | PASS |
| S3 | rule 1 | ×3.62 [3.46, 3.77] | ×3.62 | 10/10 | 81.5 | 0.4725 (0.0258) | 0.528 | 0/10 | 1.00 | +0.222 (10) | PASS |
| S3 | rule 2 | ×6.18 [4.05, 8.75] | ×4.56 | 10/10 | 98.6 | 0.9369 (0.0726) | 0.063 | 0/10 | 2.10 | +0.160 (9) | FAIL |
| S3 | rule 3 | ×1.03 [1.02, 1.04] | ×1.04 | 0/10 | 2.3 | 0.0655 (0.0039) | 0.934 | 0/10 | 1.00 | +0.205 (10) | FAIL |
| S3 | rule 4 | ×2.01 [1.94, 2.09] | ×1.98 | 10/10 | 53.1 | 0.2178 (0.0077) | 0.782 | 0/10 | 1.00 | −0.005 (10) | FAIL |
| S3 | rule 5 | ×1.12 [1.10, 1.15] | ×1.13 | 0/10 | 7.9 | 0.0878 (0.0055) | 0.912 | 0/10 | 1.00 | +0.030 (10) | PASS |

- Controls: final S 0.0597 / 0.2059 / 0.0597 and T10–90 23.5 / 43.2 / 23.5 d (S1 / S2 / S3). Arm 1
  reproduces C55. No run of any arm is active at day 600; no rule meets the C42 pass mark.
- *Arm 3 over the 5 rules (A51), mean (SD; range):* S1 stretch 2.77 (2.02; 1.03–5.77), peak
  reduction 50.1% (41.9; 2.4–98.7), final S 0.363 (0.368; 0.066–0.944), E24 DR +0.166 (0.136;
  0.009–0.370). S2 stretch 1.60 (0.90; 0.78–2.87), peak reduction 58.1% (47.1; 3.6–99.2), final S
  0.591 (0.384; 0.216–0.996), E24 DR +0.278 (0.217). S3 stretch 2.79 (2.16; 1.03–6.18), peak
  reduction 48.7% (43.0; 2.3–98.6), final S 0.356 (0.363; 0.066–0.937), E24 DR +0.123 (0.104).
- Mean caution among deciders on active days (C39 definition), S1: arm 1 0.728; rules 1–5 0.790,
  0.857, 0.024, 0.417, 0.032. Largest daily stay-home share among deciders, S1: rules 1–5 0.348,
  0.468, 0.024, 0.255, 0.426. E24 DR vs the world's 7-day signal (information), S1: arm 1 +0.713;
  rules 1–5 −0.019, +0.070, +0.637, +0.458, +0.427.

*Part B (per run vs the same-seed control; between-run SD over 10 seeds):*
- S1: peak reduction — arm 1 0.1178; rules 1–5 0.0169, 0.0064, 0.0073, 0.0225, 0.0559. final S —
  0.0370; 0.0248, 0.0606, 0.0039, 0.0082, 0.0114. stretch — 0.260; 0.396, 3.543, 0.021, 0.122,
  0.094. (S2 and S3 SDs in `score.log`.)
- **Separated pairs (|mean paired difference| > 2 SE), of 45 (15 pairs × 3 metrics):** S1: 44 with
  10 seeds; **all 44 also separated with seeds 0–4** (the one pair not separated with 10 seeds is
  stretch, rule 1 vs rule 2: −1.896, SE 1.142). S2: 38 with 10 seeds; 4 of them not separated with
  seeds 0–4 (peak reduction, final S and stretch for rule 3 vs rule 5; stretch for arm 1 vs rule
  2). S3: 43 with 10 seeds; 2 not separated with seeds 0–4 (stretch, arm 1 vs rule 3 and vs rule 5).
- **Max's rule (C66, S1, all three metrics): met → arm 2 uses 5 runs per scenario.** The same
  check, information only: S2 → 10, S3 → 10. Caveat: arm 2's own gaps are unknown; arm 1 and arm 3
  stand in for them.

*Part C (C61's groups, 10 runs per stub; information only):*

| stub | m = 1 | m = 3 | m = 3 for stay-home groups only, m = 1 otherwise | stay-home groups |
|---|---|---|---|---|
| 10/60/30 | 1,514,381 | 2,845,510 (×1.879) | 1,647,941 (×1.088) | 277,623 of 1,514,381 |
| 40/50/10 | 2,679,531 | 5,605,371 (×2.092) | 3,864,460 (×1.442) | 1,024,285 of 2,679,531 |

C64(a) R(1) without the stay-home situations: 10/60/30 early 0.284, rising 0.529, peak 0.196,
falling 0.205, late 0.065; 40/50/10 early 0.272, rising 0.543, peak 0.292, falling 0.444, late
0.173.

*Predictions vs outcome (Claude Code):* (1) timing under 60 min — as predicted (2.3 min projected);
(2) cache bit-identical — as predicted; (3) at least 3 of 5 rules beat arm 1's 41.2% peak
reduction in S1 — as predicted (rules 1, 2, 4: 83.1, 98.7, 52.4%); (4) S1 peak-reduction range
> 20 pp — as predicted (2.4–98.7); (5) no rule meets C42 — as predicted; (6) E24 DR ≥ 0.3 for at
least 4 rules in S1 — **wrong** (1 of 5: rule 3, +0.370); (7) Part B verdict 10 runs — **wrong**
(5 runs); (8) mixed count between m = 1 and m = 3, nearer m = 1 under 10/60/30 — as predicted
(×1.088 vs ×1.442).

*C66 addendum — why rule 5 passes E26 while barely acting (information only; `py -3.14
experiments/step19_rule5_e26.py`, log `results/step19/rule5_e26.log`). [Measured facts.]* Rule 5,
S1, per run (seeds 0–9): best lag −31, −23, −24, −30, −31, −23, −33, −15, −24, −36 d (negative = the
caution series leads the 28-day death signal); max-lag death responsiveness +0.849, +0.780, +0.822,
+0.905, +0.824, +0.510, +0.875, +0.502, +0.869, +0.909 (all ≥ 0.3; lag-0 values −0.227 to +0.391);
caution SD 0.064, 0.098, 0.060, 0.092, 0.062, 0.055, 0.074, 0.060, 0.053, 0.074 (all ≥ 0.05; mean
caution 0.024–0.047, daily maximum 0.210–0.427); attack 0.916, 0.896, 0.910, 0.886, 0.918, 0.915,
0.913, 0.922, 0.923, 0.907 (all ≥ 0.10); 10/10 runs meet (i)–(iii) → PASS. **One line:** E26 takes
the best correlation over lags ±42 d, and rule 5's caution (which uses the ratio of this week's
to last week's deaths, `rule_5.py`) is near zero except for one short spike that comes 15–36 days
before the 28-day death signal peaks, so a negative lag correlates well and the spike alone lifts
the caution SD over 0.05, while 91% of people are still infected — E26 is a necessary check only
(C50) and cannot tell a brief anticipatory spike from sustained flattening. [The mechanism of the
spike — rising-trend sensitivity — is Speculation, medium confidence; the numbers are facts.]


**C67 — Arm 2, S1: PRE-REGISTRATION of the run count and the top-up check (Max, 1 Dec 2026).
Written before any arm-2 S1 run. Full S1 runs need the key owner's OK (A76), not yet given.**
- *Runs:* **5 runs, seeds 0–4**, per C66's rule (Part B verdict for S1). Setup as everywhere at
  N = 15,000: shared world, S1, frozen quota population, 7-day signal, per-agent f_D, p = 0.3, A55
  stop, 600 days; arm 2 = the step-4 runner's method (`experiments/step18_arm2_run.py`): frozen
  v2 prompt, A79 settings, reuse m = 3 (A78/A81/A82), answers keyed per A80, ledger with cap.
- *Top-up check, fixed now:* after the 5 runs, **add runs 6–10 (seeds 5–9)** if, for any of peak
  reduction, final S or stretch (per run vs the same-seed control, as C66 Part B), either
  **(a)** arm 2's between-run SD over seeds 0–4 is more than 1.5× the largest SD among arm 1 and
  the five Qwen rules over seeds 0–4, or **(b)** any pair involving arm 2 (arm 2 vs arm 1 and vs
  each rule) is a near miss: |mean paired difference| between 1.41 and 2 SE with 5 seeds.
- *Reference SDs over seeds 0–4, S1 (computed 1 Dec 2026 from C55's cache and C66's runs, ddof 1;
  [Measured]):* peak reduction — arm 1 0.0929, rules 1–5 0.0170, 0.0032, 0.0051, 0.0271, 0.0381;
  largest 0.0929 (arm 1) → threshold 0.1394. Final S — 0.0368; 0.0213, 0.0149, 0.0054, 0.0100,
  0.0134; largest 0.0368 (arm 1) → threshold 0.0552. Stretch — 0.2256; 0.5673, 1.2940, 0.0191,
  0.1603, 0.0841; largest 1.2940 (rule 2) → threshold 1.9409.
- S2/S3 run counts are decided after S1.


**C68 — Arm 2, S1: PRE-REGISTRATION of the model-check go/no-go and the seed-0 request cap (Max,
2 Dec 2026). Written before any live call of the C67 runs.**
- *20-call model check* (`experiments/step20_model_check.py`, cap 25 requests): the 20 repeat-pilot
  prompts (C59) sent once each with A79 settings and compared with the pilot's 20 repeats of the same
  prompts (C62 step 3c, `results/pilot/step3c/run.json`). **Go only if all of these hold:**
  1. 20/20 replies valid first time (A64), with no reasoning text on any reply. [Basis, Measured:
     step 4's first-time-valid rate was 100%, 23,749/23,749 replies, 0 reasoning characters on all;
     as there, a request that timed out and was re-sent by the client is not an invalid reply.]
  2. Prompt token counts equal the pilot's for the same prompt, 20/20.
  3. The shift in mean A (stay-home share) and the shift in mean A + B (cautious share), each the mean
     over the 20 prompts of (new answer − the pilot's mean for that prompt), are each within 2 SE of
     0, where SE = √(Σ sd_i² (1 + 1/n_i)) / 20 from the pilot's per-prompt SDs (ddof 1, n_i = 20).
  Otherwise no-go: report and stop.
- *Request cap, S1:* **seed 0 = 300,000** HTTP requests (retries included, counted in the run's
  ledger). Reaching it pauses the run, resumable (C65). **The caps for seeds 1–4 are decided after
  looking at seed 0.**

**C68 result — 20-call model check: GO. [Measured facts only.]** Sent 3 Dec 2026, 12:51:02–12:51:04
(+08:00), 8 minutes before seed 0's first request (12:59:33); scored again offline and recorded here
on 4 Dec 2026, after seed 0 had finished (`py -3.14 experiments/step20_model_check.py --score`;
`results/arm2/model_check/`, `run.json` SHA-256
`a5bbcee2df94ad6b40803207ff484ae206c1491a571830b5098298cd7a714ecb`). 20 requests (cap 25), 0 retries,
0 errors, 0 fallbacks; 6,301 input and 272 output tokens ($0.0011 pay-as-you-go equivalent).
1. Valid first time 20/20; reasoning text 0 characters on all 20 → **holds**.
2. Prompt token counts equal the pilot's for the same prompt 20/20 → **holds** (request settings also
   equal to the pilot's; model served "qwen3.8-flash"; finish "stop" on all).
3. Shift in mean A −0.0168 (SE 0.0234, **−0.72 SE**); shift in mean A + B +0.0189 (SE 0.0170,
   **+1.11 SE**); both within 2 SE → **holds**.
- *Information, not a criterion:* new answers inside the pilot's range for their prompt: A 20/20, A + B
  19/20 (the exception is early2: A + B 0.50 against a pilot range of 0.05–0.30).


**C69 — Arm 2, S1, seed 0: COMPLETE. [Measured facts only; no outcome measure.]** Run 3–4 Dec 2026
on Max's PC, `experiments/step18_arm2_run.py --run --n 15000 --seed 0 --cap …` (C67 setup, commit
89845c3); folder `results/arm2/S1_N15000_seed0/`.
- *Completion:* all 600 days saved (every daily series has 600 finite values). Agents were asked on
  467 consecutive days, 0–466; **the A55 stop applied from day 467** (the first day starting with
  E + I = 0). 1,358,427 decisions.
- *Requests:* **768,295 in the ledger, 768,282 answers stored.** The 13 extra are requests that
  failed in transport and were re-sent successfully by the client: 7 connection errors (no HTTP
  status), 4 × HTTP 429 (Throttling.ResourceExhausted), 1 timeout, 1 × HTTP 503. 13 keys have two
  ledger lines; 0 keys re-sent after a valid answer; every request has a recorded response.
- *Replies:* 768,282/768,282 valid at the first attempt; A61 retries 0; **fallbacks 0**; reasoning
  text 0 characters and finish "stop" on all; model served "qwen3.8-flash".
- *Replay:* the run replayed from `answers.jsonl` alone (0 requests) is bit-identical to
  `outputs.npz` (14 arrays).
- *SHA-256:* `answers.jsonl` `9b21965f1ad3e03646a21896de13e25c07b1a22f7028493b208ad75de33ea85f`;
  `outputs.npz` `d3081a09f2e75dc9622cd8ab1305abfb2c695fa10c1cd6cffd07480583dc66e4`.
- *Cap history:* 300,000 (C68) → 700,000 → 980,000, each raised by Max after the run paused at the
  previous cap; the run **ended under the cap, at 768,295, by the A55 stop**.
- *Cost (pay-as-you-go equivalent at $0.15 / $0.47 per M):* 242,452,067 input and 10,301,913 output
  tokens (315.58 and 13.41 per reply) = **$41.21**. Failed requests returned no token counts and are
  not included. Token Plan Credits: not available.
- *Time:* three sessions of 32,154 + 44,653 + 7,295 s = **84,102 s (23.36 h)**, **9.14 requests per
  second**; 23.97 h from the first request to the last reply, pauses included.
- *Requests sent before day d (days 0 to d − 1):* 150: 316,142; 200: 396,557; 250: 469,002;
  300: 539,259; 350: 608,585; 400: 677,226; 467 (A55 stop): 768,295.
- **Note on what was seen before the run-count decision:** the run log (daily asked counts) was
  seen before the run-count decision, but no measure or arm comparison had been computed. For
  completeness: the runner itself writes final S, peak prevalence and total infected to
  `summary.json` at the end of every run; Claude Code did not print them. On 4 Dec 2026 an
  extrapolation test (stop days 250, 300, 350) read seed 0's incidence and S and printed prediction
  errors only, at Max's request, also before the run-count decision.


**C70 — Arm 2, S1: 3 runs (amends C67). [Decision, Max, 4 Dec 2026.]** Decided after seeing seed 0's
run log and request counts (C69), before any arm-2 measure was computed.
- *Runs:* arm-2 S1 uses **3 runs, seeds 0–2**, instead of C67's 5, **because of cost** (seed 0's
  measured 768,295 requests). Everything else in C67's setup is unchanged.
- *No conditional top-up:* C67's top-up check is dropped. The 3-run check showed that top-up rules are
  unreliable at 3 runs. [Measured, 4 Dec 2026, on C55's and C66's cached S1 runs, each of the six arms
  in turn standing in for arm 2, all 120 three-seed subsets, 720 cases: a 2-SE version triggered in
  293 of the 429 cases (68%) in which a difference clear with 10 seeds was lost; a 4.30-SE version
  triggered in 607 of 720 cases (84%).] **If budget later allows, seeds 3–4 are added
  unconditionally, not depending on results.**
- *Reporting at 3 runs:* each difference is reported against both **2 SE and t(0.975, df = 2) =
  4.30 SE**; all pre-registered measures are kept. [Measured on the same cached runs: of the 44 S1
  differences clear with 10 seeds, seeds 0–2 keep 43 at 2 SE and 38 at 4.30 SE; the average over all
  120 three-seed subsets is 40.9 and 34.1.] C66's rule (every difference clear with 10 seeds stays
  clear) is therefore not met at 3 runs; cost is the reason for the change.
- *Cap:* **900,000 requests per run** (seeds 1 and 2), so that the S1 total stays within the US$141
  approved: seed 0 $41.21 + 2 × 900,000 requests at seed 0's cost per request = $137.76 at most
  ($0.15 / $0.47 per M, C69).
- *Draw-the-line* (stop asking Qwen at a fixed day and extrapolate) **is not adopted.** C69 notes that
  the test was run; its results, on seed 0 only, are: prediction minus actual (log-linear trend of the
  50 days before the stop) for stop days 250 / 300 / 350 — infections after the stop −316 / −200 / +8;
  final S +0.0211 / +0.0133 / −0.0005; end of infection 44 days too early / still running at day 600 /
  still running at day 600. All pre-registered measures read data after day 250, and death
  responsiveness and E26 also need the daily behaviour after the stop, which the extrapolation does
  not give. From seed 0 on, 2 more full runs cost less than 4 more runs stopped at day 250 ($82.42
  against $100.63, seed 0's counts).


**C71 — Arm 2, S1, seed 1: COMPLETE. [Measured facts only; no outcome measure.]** Run 4–5 Dec 2026
on Max's PC, `experiments/step18_arm2_run.py`, N = 15,000, seed 1, cap 900,000 (C67 setup, C70 run
count and cap; runner unchanged since commit 89845c3); folder `results/arm2/S1_N15000_seed1/`.
- *Completion:* all 600 days saved (every daily series has 600 finite values). Agents were asked on
  361 consecutive days, 0–360; **the A55 stop applied from day 361** (the first day starting with
  E + I = 0). 1,010,729 decisions.
- *Requests:* **584,389 in the ledger, 584,387 answers stored.** The 2 extra are requests that timed
  out (APITimeoutError, no HTTP status; ledger ids 105,951 and 466,432) and were re-sent successfully
  by the client. 2 keys have two ledger lines; 0 keys re-sent after a valid answer; every request has
  a recorded response or error.
- *Replies:* 584,387/584,387 valid at the first attempt; A61 retries 0; **fallbacks 0**; reasoning
  text 0 characters and finish "stop" on all; model served "qwen3.8-flash".
- *Replay:* the run replayed from `answers.jsonl` alone (0 requests) is bit-identical to
  `outputs.npz` (14 arrays).
- *SHA-256:* `answers.jsonl` `db4e8dcde937d982fc12d55cc01e068056d387f23bed1ce74f7be5b4e97724cf`;
  `outputs.npz` `2c72f32ad2c8a017ae8b3bb0e649d1c5f5f973a3ed9a77eee5940ede8d189c4d`.
- *Cost (pay-as-you-go equivalent):* 184,445,101 input and 7,836,620 output tokens (315.62 and 13.41
  per reply) = **$31.35** at $0.15 / $0.47 per M (C57) and **$23.84** at $0.113 / $0.382 per M (prices
  given by Max on 4 Dec 2026, not checked against the price page here). Cached input tokens: 0 on all
  584,387 replies. The 2 timed-out requests returned no token counts and are not included. Token Plan
  Credits: not available.
- *Time:* one session, no pause, **59,923 s (16.65 h)**, **9.75 requests per second**.
- *Blinding:* no outcome measure was computed or printed and no arm was compared. As for seed 0, the
  runner itself writes final S, peak prevalence and total infected to `summary.json`; Claude Code did
  not print them.

*Note 12 Dec 2026:* $0.113/$0.382 is qwen3.8-flash's Global-scope price; our endpoint (token-plan.ap-southeast-1) is the International scope, so $0.15/$0.47 is the applicable list price. Arm 2's pay-as-you-go equivalent is $210.34. (Prices read on the Model Studio pricing page, 12 Dec 2026; C84.)


**C72 — Arm 2, S1, seed 2: COMPLETE; S1 totals for seeds 0–2. [Measured facts only.]** Run 5–6 Dec
2026 on Max's PC, `experiments/step18_arm2_run.py`, N = 15,000, seed 2, cap 900,000 (C67 setup, C70 run
count and cap; runner unchanged since commit 89845c3); folder `results/arm2/S1_N15000_seed2/`.
- *Completion:* all 600 days saved (every daily series has 600 finite values). Agents were asked on
  489 consecutive days, 0–488; **the A55 stop applied from day 489** (the first day starting with
  E + I = 0). 1,374,320 decisions.
- *Requests:* **795,116 in the ledger = 795,116 answers stored.** No request failed: 0 transport
  errors, no key has two ledger lines, every request has a recorded response.
- *Replies:* 795,116/795,116 valid at the first attempt; A61 retries 0; **fallbacks 0**; reasoning
  text 0 characters and finish "stop" on all; model served "qwen3.8-flash".
- *Replay:* the run replayed from `answers.jsonl` alone (0 requests) is bit-identical to
  `outputs.npz` (14 arrays).
- *SHA-256:* `answers.jsonl` `e3185d318ca944ecd8349fc25617044cd3f7cac4a8a8249b14ec022fda95251f`;
  `outputs.npz` `15458229c77c1661e03ad0cc99b1bca026588a40374c9f1e70e22636beec4269`.
- *Cost (pay-as-you-go equivalent):* 251,049,700 input and 10,660,192 output tokens (315.74 and 13.41
  per reply) = **$42.67** at $0.15 / $0.47 per M (C57) and **$32.44** at $0.113 / $0.382 per M (prices
  given by Max on 4 Dec 2026, not checked against the price page here). Cached input tokens: 0 on all
  795,116 replies. Token Plan Credits: not available.
- *Time:* one session, no pause, **83,446 s (23.18 h)**, **9.53 requests per second**.
- *S1 totals, seeds 0–2 (C69, C71, this entry):*

| seed | requests | answers | decisions | asked days (A55 stop) | input / output tokens | $0.15 / $0.47 | $0.113 / $0.382 | wall |
|---|---|---|---|---|---|---|---|---|
| 0 | 768,295 | 768,282 | 1,358,427 | 0–466 (467) | 242,452,067 / 10,301,913 | $41.21 | $31.33 | 84,102 s, 3 sessions |
| 1 | 584,389 | 584,387 | 1,010,729 | 0–360 (361) | 184,445,101 / 7,836,620 | $31.35 | $23.84 | 59,923 s |
| 2 | 795,116 | 795,116 | 1,374,320 | 0–488 (489) | 251,049,700 / 10,660,192 | $42.67 | $32.44 | 83,446 s |
| **S1** | **2,147,800** | **2,147,785** | **3,743,476** | | 677,946,868 / 28,798,725 | **$115.23** | **$87.61** | 227,471 s (63.19 h), 9.44 req/s |

  Within the US$141 approved for S1 (C70): $115.23 at C57's prices, $25.77 under. All 2,147,785
  replies valid at the first attempt; fallbacks 0 in all three runs; 15 requests re-sent by the client
  after transport errors (13 in seed 0, 2 in seed 1).


**C73 — First arm-2 results, S1, seeds 0–2 (C70). [Measured facts; Part E is EXPLORATORY and NOT
pre-registered.]** Computed 7 Dec 2026, after all three runs were complete; the run count was fixed by
C70 before any arm-2 measure was computed. `py -3.14 experiments/step21_arm2_s1.py` (and `--figures`);
log `results/arm2/step21.log`, scores `results/arm2/step21_scores.json`, figures
`results/arm2/figures/`. No API calls.
- *Same code as C66, no separate path for arm 2.* To make this literal, `experiments/step19_arm3_qwen.py`
  was refactored with no change in behaviour: the stored-series step moved into `make_record(o, kind)`
  and the Part-A row into `score_row(g, gc, kind)`. Arm 2's saved outputs go through both (caution =
  C39's branch, precautions + stay home among S + E deciders, the same as arm 3), then
  `step5_arm3_runs.waves`, `step19.per_run`, `step5_arm3_runs.death_resp` and `step2_common.pass_a`.
  [Measured] Checks: the seed-0 re-runs of arm 1, the control and all five rules in S1, S2 and S3 are
  bit-identical to the caches, and `step19 --score` reproduces C66's `score.log` and `scores.json`
  byte for byte. Arm 1 and the rules on seeds 0–9 below reproduce C66's table.
- *Settings:* arm 2's runs use the same `run_shared_world` call as arm 3 (N = 15,000 frozen quota
  population, 7-day signal, detection 0.7, per-agent f_D, p = 0.3, A55 stop, 600 days, R0 3, T_H 14).
  Controls: C55's same-seed AlwaysNormal runs (seeds 0–2: final S 0.0592 / 0.0543 / 0.0623, peak I
  3,211 / 3,389 / 3,227, T10–90 24 d each).
- *Caveat:* at n = 3 the bootstrap CI of stretch has only 10 distinct resamples and is crude. E26's
  verdict ("more than half the runs") is fragile at n = 3: rule 1 passes on seeds 0–2 (2/3) but fails
  on seeds 0–9 (3/10).

*Part B — every C66 measure, S1 (stretch = ratio of mean T10–90 [95% bootstrap CI]; peak reduction from
mean peaks; E24 DR = lag-0 Spearman vs the 28-day signal, with the number of runs on which it is
defined; E26 = runs meeting all three criteria → verdict; caution = C39 / C55 as in C66):*

| arm (seeds, n) | stretch [CI] | runs > ×1.5 | peak red % | final S (SD) | attack | active d600 | waves | E24 DR (n) | E26 | mean caution | max stay-home share | C42 mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **arm 2 (0–2, 3)** | **×5.18 [4.88, 5.75]** | 3/3 | **84.9** | **0.4926 (0.0172)** | 0.507 | 0/3 | 3.00 | **+0.838 (3)** | **3/3 PASS** | 0.761 | 0.325 | not met |
| arm 1 (0–2, 3) | ×1.50 [1.42, 1.67] | 1/3 | 42.1 | 0.2887 (0.0228) | 0.711 | 0/3 | 1.33 | +0.903 (3) | 3/3 PASS | 0.737 | — | not met |
| arm 1 (0–9, 10) | ×1.51 [1.36, 1.67] | 5/10 | 41.2 | 0.2803 (0.0370) | 0.720 | 0/10 | 1.10 | +0.919 (10) | 10/10 PASS | 0.728 | — | not met |
| rule 1 (0–2, 3) | ×3.57 [3.21, 4.17] | 3/3 | 83.0 | 0.5161 (0.0298) | 0.484 | 0/3 | 1.00 | +0.200 (3) | 2/3 PASS | 0.796 | 0.348 | not met |
| rule 1 (0–9, 10) | ×3.86 [3.62, 4.09] | 10/10 | 83.1 | 0.4979 (0.0248) | 0.502 | 0/10 | 1.10 | +0.009 (10) | 3/10 FAIL | 0.790 | 0.348 | not met |
| rule 2 (0–2, 3) | ×4.82 [4.04, 5.33] | 3/3 | 98.9 | 0.9708 (0.0168) | 0.029 | 0/3 | 2.00 | +0.123 (3) | 0/3 FAIL | 0.863 | 0.468 | not met |
| rule 2 (0–9, 10) | ×5.77 [3.86, 8.01] | 10/10 | 98.7 | 0.9445 (0.0606) | 0.056 | 0/10 | 2.20 | +0.174 (10) | 1/10 FAIL | 0.857 | 0.468 | not met |
| rule 3 (0–2, 3) | ×1.03 [1.00, 1.04] | 0/3 | 1.8 | 0.0643 (0.0045) | 0.936 | 0/3 | 1.00 | +0.407 (3) | 0/3 FAIL | 0.023 | 0.021 | not met |
| rule 3 (0–9, 10) | ×1.03 [1.02, 1.04] | 0/10 | 2.4 | 0.0658 (0.0039) | 0.934 | 0/10 | 1.00 | +0.370 (10) | 0/10 FAIL | 0.024 | 0.024 | not met |
| rule 4 (0–2, 3) | ×1.92 [1.83, 2.00] | 3/3 | 51.2 | 0.2212 (0.0129) | 0.779 | 0/3 | 1.00 | +0.143 (3) | 0/3 FAIL | 0.418 | 0.253 | not met |
| rule 4 (0–9, 10) | ×2.00 [1.93, 2.08] | 10/10 | 52.4 | 0.2178 (0.0082) | 0.782 | 0/10 | 1.00 | +0.193 (10) | 0/10 FAIL | 0.417 | 0.255 | not met |
| rule 5 (0–2, 3) | ×1.17 [1.08, 1.25] | 0/3 | 11.3 | 0.0928 (0.0099) | 0.907 | 0/3 | 1.00 | +0.260 (3) | 3/3 PASS | 0.033 | 0.426 | not met |
| rule 5 (0–9, 10) | ×1.18 [1.13, 1.23] | 0/10 | 14.1 | 0.0895 (0.0114) | 0.911 | 0/10 | 1.00 | +0.086 (10) | 10/10 PASS | 0.032 | 0.426 | not met |

- *Arm 2 per seed (0 / 1 / 2; mean ± SE, n = 3):* stretch ×4.88 / ×4.92 / ×5.75 (5.18 ± 0.29; T10–90
  117 / 118 / 138 d); peak reduction 80.6 / 85.2 / 88.8% (84.9 ± 2.4); peak I 622 / 501 / 362 on day
  137 / 66 / 94; final S 0.4735 / 0.4971 / 0.5070 (0.4926 ± 0.0099); E + I > 0 until day 465 / 359 /
  487, none active at day 600; waves 4 / 2 / 3 (information; D9: the wave count is unsourced and
  threshold-fragile); E24 DR +0.741 / +0.885 / +0.887 (+0.838 ± 0.048, defined 3/3).
- *Information-only measures, arm 2:* DR vs the world's 7-day signal +0.590 / +0.846 / +0.747
  (+0.728 ± 0.075, 3/3); E26 max-lag DR +0.741 / +0.907 / +0.893, best lag 0 / −8 / −7 d (caution
  leads); caution SD over active days 0.070 / 0.077 / 0.072 (all ≥ 0.05); attack ≥ 0.10 in 3/3; mean
  caution 0.759 / 0.767 / 0.756; largest stay-home share 0.302 / 0.325 / 0.325; mean people in H in the
  main phase 1.80 (arm 1 8.89, seeds 0–2).
- **Pass mark (a), arm 2 vs the same-seed controls: PASS.** Peak I −2,780.7 ± 96.1 (−28.95 SEM, n = 3);
  final S +0.4340 ± 0.0098 (+44.17 SEM, n = 3); both also beyond t(0.975, 2) = 4.30. Every other arm
  also passes (a) on seeds 0–2 and on seeds 0–9 (smallest: rule 5 on seeds 0–2, peak I −4.20 SEM,
  final S +4.45 SEM).

*Part C — paired on seeds 0–2, arm 2 minus X (mean, SE = SD/√3, |mean|/SE; n = 3 runs on which both are
defined in every row; C70: reported against 2 SE and 4.30 SE):*

| measure | − arm 1 | − rule 1 | − rule 2 | − rule 3 | − rule 4 | − rule 5 |
|---|---|---|---|---|---|---|
| peak reduction | +0.427 (0.058) 7.37 | +0.018 (0.035) **0.51** | −0.140 (0.022) 6.34 | +0.831 (0.023) 36.7 | +0.337 (0.008) 45.0 | +0.737 (0.028) 26.6 |
| final S | +0.204 (0.022) 9.15 | −0.024 (0.022) **1.09** | −0.478 (0.015) 31.2 | +0.428 (0.010) 44.4 | +0.271 (0.009) 31.4 | +0.400 (0.009) 46.7 |
| stretch | +3.68 (0.34) 10.9 | +1.61 (0.50) *3.25* | +0.36 (0.29) **1.25** | +4.15 (0.30) 13.9 | +3.26 (0.24) 13.4 | +4.01 (0.29) 14.0 |
| E24 DR | −0.065 (0.043) **1.52** | +0.638 (0.100) 6.36 | +0.715 (0.089) 7.99 | +0.430 (0.154) *2.80* | +0.695 (0.118) 5.88 | +0.578 (0.125) 4.61 |

  Bold: within 2 SE (not separated). Italic: beyond 2 SE but not beyond 4.30 SE. All others are beyond
  both. Not separated at all: arm 2 vs rule 1 on peak reduction and final S; arm 2 vs rule 2 on
  stretch; arm 2 vs arm 1 on E24 DR. *Reference (arms 1 and 3, seeds 0–9, arm 1 minus each rule, 20
  differences):* all 20 are beyond 2 SE and beyond t(0.975, 9) = 2.26 SE (smallest: peak reduction vs
  rule 4, 2.83 SE). On seeds 0–2, 19 of the 20 are beyond 2 SE (not: peak reduction vs rule 4, 1.79 SE)
  and 16 beyond 4.30 SE.

*Part D — ranks of the seven, seeds 0–2 for all (1 = largest):*
- Curve measures. Stretch: arm 2 ×5.18 > rule 2 ×4.82 > rule 1 ×3.57 > rule 4 ×1.92 > arm 1 ×1.50 >
  rule 5 ×1.17 > rule 3 ×1.03 (**arm 2 1st**; 2nd behind rule 2's ×5.77 when the others use seeds 0–9;
  the arm 2 − rule 2 difference is 1.25 SE). Peak reduction: rule 2 98.9% > arm 2 84.9% > rule 1 83.0%
  > rule 4 51.2% > arm 1 42.1% > rule 5 11.3% > rule 3 1.8% (**arm 2 2nd**; also with the others on
  seeds 0–9).
- Mechanism measures. E24 DR: arm 1 +0.903 > arm 2 +0.838 > rule 3 +0.407 > rule 5 +0.260 > rule 1
  +0.200 > rule 4 +0.143 > rule 2 +0.123 (**arm 2 2nd**, 1.52 SE behind arm 1; also 2nd with the others
  on seeds 0–9). E26: PASS for arm 2 (3/3), arm 1 (3/3), rule 5 (3/3) and rule 1 (2/3); FAIL for rules
  2, 3, 4. On seeds 0–9 rule 1 fails (3/10). Information: E26's max-lag DR puts arm 2 4th (+0.847,
  behind arm 1, rule 4, rule 3).
- **Plainly: for arm 2 the two kinds of measure agree.** Arm 2 is in the top two on both curve
  measures and on E24 DR, and it passes E26. It is the only one of the seven in the top two on both
  kinds. The two kinds disagree for the others, as in C66: rules 1 and 2 have large curve effects but
  low E24 DR (rule 2 fails E26; rule 1 fails on 10 seeds); arm 1 leads on E24 DR but is 5th on both
  curve measures; rule 5 passes E26 with almost no curve effect (C66 addendum).

*Part E — EXPLORATORY, NOT PRE-REGISTERED. Definitions chosen by Claude Code on 7 Dec 2026, after the
runs (not before).* Caution = the metric code's own (`make_record`, C39). Days = E24's day set
(end-of-day E + I > 0, caution defined); day t pairs the 7-day signal at the start of day t (the world's
awareness signal, the prompt's field) with caution at the end of day t. Every agent starts at "normal"
(`DecisionFunction.initial_actions`), so caution starts near 0 and ramps up over the first days.
1. *Caution on zero-signal days vs top-quarter days (signal ≥ its 75th percentile over these days and
   > 0), seeds 0 / 1 / 2:* signal zero 0.733 / 0.722 / 0.721 (257 / 170 / 285 days; before the first
   reported death 0.448 / 0.680 / 0.584 over 10 / 38 / 19 days, later 0.745 / 0.734 / 0.731 over 247 /
   132 / 266 days); top quarter (≥ 0.100 / 0.200 / 0.125 reported deaths per day) 0.791 / 0.821 / 0.817
   (209 / 119 / 122 days). Top minus zero +0.058 / +0.099 / +0.096 (+0.084 ± 0.013, n = 3).
2. *C42's plateau mark:* **not met** by arm 2 (config: stretch ×5.18 < ×10, 0/3 runs active at day
   600; per run: ×4.88 / ×4.92 / ×5.75, none active at day 600, though peak reduction ≥ 80% in all 3).
   *Late low-level phase* (from the first day after the I peak on which I ≤ 10% of the run's own peak
   I, to the last day with E + I > 0): seed 0 days 233–465 (**233 d**, mean I 16.5, max 63, 7.0% of the
   run's infections); seed 1 days 178–359 (**182 d**, mean I 18.4, 6.2%); seed 2 days 219–487 (**269
   d**, mean I 9.8, 5.2%). Sensitivity: with 5% of the peak 216 / 153 / 229 d; with 20% 255 / 203 /
   284 d. Same definition (10%), same seeds, for context: arm 1 55 / 133 / 103 d; control 62 / 46 /
   46 d.
- [Speculation, medium-low confidence] Arm 2's caution is high within the first two to three weeks whatever
  the signal (0.73–0.75 on zero-signal days after the first death), and death raises it by only
  about 0.06–0.10. Most of arm 2's curve effect may therefore come from a high baseline of caution, with
  E24 DR high because the smaller day-to-day changes track deaths. The long low-level tail fits a
  baseline that holds effective R near 1 for months, but no run tested that.

*Part F — figures* (`results/arm2/figures/`, seeds 0, 1, 2): `S1_seed{s}_infectious.png` (daily I for
arm 2, arm 1 and the control) and `S1_seed{s}_caution_signal.png` (arm 2's caution, with the 7-day
death signal in a panel below on the same days axis rather than a second y-axis on the same plot; the
A55 stop day marked).

*Note 7 Dec 2026:* C74 shows that a high E24 and an E26 pass do not establish that arm 2's caution is driven by
deaths. Read C73's statement that curve and mechanism measures 'agree' about arm 2 together with C74.


**C74 — Arm 2, S1: no-reaction test. EXPLORATORY, NOT PRE-REGISTERED** (asked by Max on 7 Dec 2026
after seeing C73's results). The definitions below were written into this register on 7 Dec 2026 at
01:37 (+08:00), before any stand-in was built or run. Script `experiments/step22_noreaction.py`.
No API calls.

*Question:* how much of arm 2's S1 effect on the epidemic comes from its always-on caution rather than
from reacting to deaths?

*Definitions (fixed before running):*
- *Answer pool:* arm 2's stored S1 answers, seeds 0–2. An answer (one key in `answers.jsonl`: one stay
  home / precautions / normal split) is in the pool if its question was asked on a day when the 7-day
  death signal was 0 (the world's awareness signal at the start of the day = the prompt's "deaths in
  the past week" figure). Each key's day, current action and age band are recovered by replaying the
  run from its stored answers (0 requests; the replay must reproduce `outputs.npz` bit for bit). Days
  before the first reported death and later zero-signal days are both included; every stored answer
  counts once. Limitation: those questions still showed cumulative deaths and the previous week's
  figure, which may be > 0. The stand-ins ignore every death figure, but the pool's answers were given
  with those figures on screen. The pool's make-up is reported (counts per cell; share before the first
  reported death; share with cumulative deaths > 0).
- *(a) Constant mix:* (A, B, C) = the mean over the pool of the stored stay-home, precautions and
  normal shares. Every asked agent draws its action as arm 3 does (A52): one uniform u from the decision
  stream; stay home if u < A, precautions if u < A + B, otherwise normal.
- *(b) Matched resampling:* arm 2's own decision code (`step18_arm2_run.Arm2LLM.decide`, frozen v2
  prompt, m = 3: each distinct prompt of the day gets min(3, k) answers; each asked agent picks an
  answer index and draws its action exactly as arm 2). Each answer is drawn uniformly at random from the
  pool's answers with the same current action and age band as the prompt (30 cells, pooled over seeds
  0–2). If a cell is empty, the same current action over all age bands is used (count reported). These
  draws use their own random stream, seeded by (run seed, 74), separate from the world's decision
  stream. Unlike the S2/S3 call-estimate stand-in, there is no nearest-neighbour matching on the other
  inputs. Neither stand-in can respond to deaths.
- *Runs:* S1, N = 15,000, seeds 0–9; `run_shared_world` exactly as for arm 2 and arm 3 (frozen quota
  population, 7-day signal of 70%-reported deaths, per-agent f_D, p = 0.3, A55 stop, 600 days, everyone
  starts normal). Controls: C55's same-seed AlwaysNormal runs (bit-identical to re-runs, C66).
- *Measures:* C66/C73's code (`step19.make_record` with C39's caution, `step5_arm3_runs.waves`,
  `step19.score_row`, `step19.per_run`, `step5_arm3_runs.death_resp`): stretch, peak reduction, final S,
  E24 DR, E26 and mean caution (the rest of the C66 row in the log), for each stand-in on seeds 0–2 and
  0–9, beside arm 2 (seeds 0–2) and arm 1 (seeds 0–2 and 0–9).
- *Paired comparisons with arm 2, seeds 0–2:* stand-in minus arm 2 for peak reduction, final S, stretch
  (per run, against the same-seed control) and E24 DR; mean, SE = SD of the paired differences / √3,
  |mean| / SE against 2 SE and t(0.975, 2) = 4.30 SE (C70).
- *Share of arm 2's effect reproduced, seeds 0–2 for both:* peak reduction = the stand-in's mean
  per-run peak reduction / arm 2's; stretch = (the stand-in's mean per-run stretch − 1) / (arm 2's − 1),
  since ×1 means no effect. The same with the stand-in on seeds 0–9 is reported for information. "High on
  E24" means a mean E24 DR ≥ 0.3 (the threshold of E26's criterion (i)), reported beside arm 2's +0.838.
- *Start-up check (exploratory):* E24 recomputed with days 0–13 left out (caution treated as undefined
  on those days; otherwise the same function and day set), for arm 2 (seeds 0–2), arm 1 (0–2 and 0–9)
  and both stand-ins (0–2 and 0–9). Basis: every never-ill agent is asked with p = 0.3 a day from day 0,
  so by the start of day 14 the chance of never having been asked is 0.7^14 = 0.68% (< 1%).
- *Predictions (Claude Code), [Speculation]:* (1) both stand-ins reproduce at least 70% of arm 2's peak
  reduction (medium); (2) (b) comes closer to arm 2 than (a), because (b) keeps how answers depend on
  current action and age (medium-low); (3) at least one stand-in has a mean E24 DR ≥ 0.3 on all 600
  days, because caution climbs from 0 while the signal is still 0 and stays high once deaths begin
  (medium-low); (4) leaving out days 0–13 lowers every stand-in's E24 DR by more than it lowers arm 2's
  (medium-low).

**C74 results. EXPLORATORY, NOT PRE-REGISTERED. [Measured facts, except where labelled.]** Run 7 Dec 2026
after the definitions above: `py -3.14 experiments/step22_noreaction.py --pool`, `--sim`, `--score`; logs
and data in `results/arm2/noreaction/` (`pool.log`, `sim.log`, `score.log`, `pool.npz`, `runs.npz`,
`scores.json`). No API calls.
- *Pool:* the replays of seeds 0–2 from their stored answers are bit-identical to `outputs.npz`, and each
  of the 2,147,785 stored answers was used exactly once. **1,118,834 answers were asked on zero-signal
  days** (seeds 0 / 1 / 2: 412,081 / 269,964 / 436,789); 140,734 (12.6%) before the first reported death
  and 978,100 (87.4%) with cumulative deaths > 0. Fallback answers 0. **(a)'s mix: stay home 0.1465,
  precautions 0.5630, normal 0.2905** (caution 0.7095). By current action: normal 353,176 answers (mean
  stay home 0.068 / precautions 0.280 / normal 0.652), precautions 559,268 (0.121 / 0.753 / 0.126), stay
  home 206,390 (0.349 / 0.533 / 0.118); smallest of the 30 cells 11,934 answers; (b) used no empty cell
  and drew 286,632–360,420 answers per run. 20 runs, 1.1 min.

*Measures (C66/C73 code; n = runs; E24 DR defined on every run):*

| arm (seeds) | stretch [CI] | peak red % | final S (SD) | E24 DR (n) | E26 | mean caution |
|---|---|---|---|---|---|---|
| arm 2 (0–2) | ×5.18 [4.88, 5.75] | 84.9 | 0.4926 (0.0172) | +0.838 (3) | 3/3 PASS | 0.761 |
| arm 1 (0–2) | ×1.50 [1.42, 1.67] | 42.1 | 0.2887 (0.0228) | +0.903 (3) | 3/3 PASS | 0.737 |
| arm 1 (0–9) | ×1.51 [1.36, 1.67] | 41.2 | 0.2803 (0.0370) | +0.919 (10) | 10/10 PASS | 0.728 |
| (a) constant mix (0–2) | ×2.42 [2.38, 2.46] | 64.5 | 0.3158 (0.0053) | +0.452 (3) | 0/3 FAIL | 0.705 |
| (a) constant mix (0–9) | ×2.54 [2.47, 2.64] | 66.4 | 0.3134 (0.0129) | +0.408 (10) | 2/10 FAIL | 0.704 |
| (b) matched (0–2) | ×2.56 [2.50, 2.62] | 68.6 | 0.3465 (0.0029) | +0.794 (3) | 3/3 PASS | 0.725 |
| (b) matched (0–9) | ×2.72 [2.62, 2.83] | 70.3 | 0.3443 (0.0091) | +0.754 (10) | 10/10 PASS | 0.726 |

  (a) fails E26 on criterion (ii) (caution SD ≥ 0.05: 0/3 and 2/10 runs). Neither stand-in is active at
  day 600; neither meets C42's mark.
- *Paired with arm 2, seeds 0–2 (stand-in minus arm 2; mean, SE, |mean|/SE; n = 3):* (a) peak reduction
  −0.204 (0.024) 8.39; final S −0.177 (0.011) 16.2; stretch −2.76 (0.31) 9.02; E24 DR −0.386 (0.145)
  2.66 (beyond 2 SE, not beyond 4.30). (b) peak reduction −0.163 (0.022) 7.31; final S −0.146 (0.012)
  12.6; stretch −2.63 (0.31) 8.39; **E24 DR −0.043 (0.102) 0.42 (not separated)**. All curve differences
  are beyond 4.30 SE: arm 2 does more than either stand-in.
- *Share of arm 2's effect reproduced (seeds 0–2):* **peak reduction (a) 76.0%, (b) 80.8%; stretch
  (above ×1) (a) 33.9%, (b) 37.2%.** With the stand-ins on seeds 0–9 (information): 78.2% / 82.8% and
  37.0% / 41.3%.
- **One line: the no-reaction stand-ins reproduce about 76–81% of arm 2's peak reduction but only about
  34–37% of its stretch, and both score high on E24 (≥ 0.3) although neither can react to deaths. (b)
  scores +0.794, not separable from arm 2's +0.838, and passes E26 in 10/10 runs.**
- *Start-up check (days 0–13 left out; mean, change; n as above):* arm 2 +0.838 → +0.833 (−0.005); arm 1
  (0–9) +0.919 → +0.900 (−0.019); (a) (0–9) +0.408 → +0.294 (−0.114); (b) (0–9) +0.754 → +0.708
  (−0.046). Seeds 0–2: arm 1 +0.903 → +0.886; (a) +0.452 → +0.334; (b) +0.794 → +0.745. The start-up
  ramp explains part of (a)'s score and little of (b)'s. Even without days 0–13, (b) stays at about
  +0.71–0.75.
- *Predictions vs outcome:* (1) both reproduce ≥ 70% of the peak reduction: as predicted (76.0, 80.8%);
  (2) (b) closer to arm 2 than (a): as predicted, on all four measures; (3) at least one stand-in has
  E24 ≥ 0.3: as predicted (both), but the stated reason (the start-up ramp) explains only part of it;
  (4) leaving out days 0–13 lowers the stand-ins' E24 more than arm 2's: as predicted.
- **Consequence for E24 [Fact, from these runs]:** a high E24 does not show that agents react to deaths
  in this world. A stand-in that cannot see deaths scores within 0.05 of arm 2 and passes E26 10/10. C73
  Part D's conclusion that the curve and mechanism measures "agree" about arm 2 rests on E24 and E26, so
  it does not show that arm 2's caution is driven by deaths.
- [Speculation, medium] Why a no-reaction rule correlates with deaths: E24's caution is a share of the
  S + E deciders. Normal-acting agents are infected more often and leave that pool when they become
  infectious, so caution among those left rises while the epidemic, and so deaths, is large. (b) keeps
  each agent's action sticky (an agent at home answers stay home 35% of the time, an agent taking
  precautions 75% precautions), so this selection lasts longer than under (a), which re-draws from one
  mix. Not tested.
- [Speculation, medium-low] The rest of arm 2's effect (about 20% of the peak reduction, about 60–65%
  of the stretch above ×1) is not purely reaction to deaths. The stand-ins also drop the prompt's day,
  social norm, occupation flexibility and response efficacy, and the pool holds zero-signal answers
  only, which are somewhat less cautious (mean caution 0.705–0.725 against arm 2's 0.761).


*Caveat, 18 Dec 2026 (Max; the text above is unchanged): comparing arm 2's outcomes with these stand-ins mixes two things.*
- **[Measured] The zero-death pool is mostly late answers.** 978,100 of its 1,118,834 answers (87%) were given after the
  run's first death. Half of the whole pool was given on day 288 or later (median day of the after-first-death answers:
  305).
- **[Measured] Those answers are less cautious than the ones given before any death:**

| Answers | Asked normal person turns careful | Asked careful person returns to normal |
|---|---|---|
| before any death (C97) | 0.406 | 0.098 |
| whole pool (C97) | 0.348 | 0.124 |
| pool, after the first death | 0.337 | 0.127 |

- **[Measured] Arm 2 is ahead before any death.** On day 7 in S1 (seeds 0–2), before the first death in all three of its
  runs, its caution is 0.617, against 0.539 for stand-in (c) and 0.523 for stand-in (b) (C111).
- **[Decision (Max)]** So outcome comparisons between arm 2 and stand-ins (b) and (c) mix any reaction to deaths with this
  timing mismatch: peak reduction, final S, protection, and the last step of C92's 3b. They are **not read as evidence of a
  reaction to deaths.**
- **The E24 and E26 placebo results are unaffected:** the stand-ins are still rules with no reaction to deaths.
- [Note, Claude Code] Stand-in (a)'s mix is the mean of the same pool, so the same caveat applies to its outcome
  comparisons with arm 2.

**C75 — Arm 2 runs in S1 and S2 only, 3 runs each; S3 is not run for arm 2. [Decision, Max, 7 Dec
2026.]**
*Note 16 Dec 2026 (the text below is unchanged):* the S3 drop is **reversed by A85** (supervisor, 14 Dec 2026):
arm 2 now also runs in S3, seeds 0–2 (C88).
- *Runs:* arm 2 runs in **S1 and S2 only, 3 runs each (seeds 0–2)**. S1 is complete (C69, C71, C72).
- *S3:* **not run for arm 2, because of cost**, following Scenario_Spec §3's pre-stated choice ("S3 is
  the weaker scenario and is the one to drop if budget forces a cut to two", written before any arm-2
  run). **Arms 1 and 3 keep all three scenarios** (C55, C66).
- *S2 runs need the key owner's OK (A76); not yet given.* **Per-run cap 600,000 requests.**
- *S2 setup:* as S1 (C67, C70), with R0 = 2 and T_H = 14 (Scenario_Spec §3):
  `py -3.14 experiments/step18_arm2_run.py --run --scenario S2 --n 15000 --seed <k> --cap 600000`,
  folder `results/arm2/S2_N15000_seed<k>`, answer keys `S2|15000|<k>|…` (A80).
- *Runner change, plumbing only (7 Dec 2026, no API calls):* `--scenario` (S1 or S2; default S1; S3 is
  refused, as is any scenario other than S1 for the step-4 pilot). The scenario sets R0 and T_H, the
  folder, the answer keys and `summary.json`'s scenario. With no `--scenario`, every call is the same as
  before. The decision logic, prompt and sampling are unchanged. [Measured] Tests
  (`tests/test_arm2_runner.py`, 22 passed): S1 seed 0 replayed from its stored answers is bit-identical
  to `outputs.npz` (14 arrays, values, dtypes and shapes), both with no scenario and with `--scenario
  S1`; S2 reaches the world and the keys; a folder holding another scenario's answers is refused before
  any request.
- *The S2 world is the one arms 1 and 3 used in C66 [Measured, same tests]:* the runner's
  `run_shared_world` arguments for S2 (and S1) are identical to `step19.run_one`'s for arm 3: N =
  15,000, the same frozen quota population (the same per-agent f_D array), seeds, 600 days, 7-day
  window, detection 0.7, p = 0.3, A55 stop, R0 2, T_H 14, equal to `step12.SCEN`. With every answer
  "normal", the runner's S2 world reproduces C55's S2 no-behaviour controls for seeds 0–2 bit for bit
  (incidence, prevalence, exposed, S, awareness signal, recovered, deaths). The disease and decision
  random streams are separate, so the same seeds give the same controls.
- *Full suite* (`py -3.14 -m pytest`, 36 min): 146 passed, 1 failed: `test_meanfield_recovery`, the
  known Test-2 gap (C11, E16); `src/model.py` is not changed here.
- *Plan, S2 seeds 0–2, cap 600,000 (information; no API calls):* the runner's `--plan` stub dry runs
  give m = 3 counts of 922,554 / 174,893 / 651,526 (stub 10/60/30) and 237,403 / 54,011 / 87,674 (stub
  40/50/10) for seeds 0 / 1 / 2. The S2/S3 cost-check stand-in (resamples seed 0's real S1 Qwen answers;
  equal weights, k = 20, the variant chosen then by its fixed rule; 10 repeats per seed, no network),
  now also run for seeds 1–2: S2 means 328,130 / 200,018 / 404,371 (ranges 160,119–498,288 /
  102,226–288,588 / 238,629–491,681). Its S1 counts against the three real S1 runs: real / stand-in
  1.397 / 0.933 / 1.299, pooled 1.201. Scaled by the pooled 1.201, S2 is 394,038 / 240,194 / 485,593
  requests, total 1,119,825 ≈ $60.08 at C57's prices ($45.68 at $0.113 / $0.382; S1's measured cost per
  request), about 33 h at S1's 9.44 requests per second; no repeat exceeds 600,000. Scaled by the
  largest seed ratio, 1.397, 9 of the 30 repeats exceed 600,000 (seed 0 3/10, seed 2 6/10). S2 at
  most, every run at the cap: 1,800,000 requests = $96.57 ($73.42), 53 h.


**C76 — Arm 2, S2: PRE-REGISTERED analysis (Max, 7 Dec 2026). Written before any arm-2 S2 run exists**
(no `results/arm2/S2_*` folder; no S2 request sent). No API calls. *Already seen, for transparency:* arm
2's S1 answers and runs exist, and some S1 figures related to point 3 have been seen: C73 Part E
(realised caution by the 7-day signal) and C74's pool (mean stated caution 0.7095 over S1 answers given
at a zero signal). The answer-level slope of point 3 has not been computed for any data.

1. **C70's reporting rule applies to S2:** 3 runs (seeds 0–2, C75), every pre-registered measure
   reported (the C66/C73 set, same code), and each difference judged against both 2 SE and t(0.975,
   df = 2) = 4.30 SE.

2. **Main S2 question: does arm 2's caution respond to the level of deaths, beyond the "who is left"
   (selection) effect?** (C74.)
   - *Measure:* each run's mean caution, exactly as C66's "mean caution": the C39 caution (precautions
     + stay home among S + E deciders; `step19.make_record`), averaged over the run's days with
     end-of-day E + I > 0.
   - *Change per seed:* Δ(s) = mean caution in S2 − mean caution in S1, same seed s, for s = 0, 1, 2.
   - *Arms compared:* arm 2 (its real S1 and S2 runs) against C74's no-reaction stand-in (b), run in
     S1 (C74's runs) and in S2 with the same code, the same answer pool (arm 2's stored S1 answers given
     at a zero 7-day signal, seeds 0–2) and the same own random stream ([seed, 74]). The only change is
     R0 = 2, T_H = 14 (`experiments/step22_noreaction.py` gains a scenario option, plumbing only).
   - *Test:* D(s) = Δ_arm2(s) − Δ_(b)(s); report mean D, SE = SD(D) / √3 and |mean D| / SE against
     2 SE and 4.30 SE, plus each arm's mean Δ ± SE. S2 is milder, so if arm 2 reacts to the death
     level its fall should be larger than the stand-in's (D < 0). If it is simply always cautious, the
     two falls should be about the same.
   - *Reading, fixed now:* D < 0 beyond 2 SE means arm 2's caution falls more than the stand-in's
     selection alone gives. D within 2 SE gives no evidence either way at n = 3; it does not show
     equality. D > 0 beyond 2 SE means arm 2 falls less than the stand-in.
   - *Limitation:* the stand-in also ignores the prompt's day, social norm and personal traits.
     Social norm and the timing of the epidemic differ between S1 and S2, so D measures reaction to
     everything the stand-in ignores, of which the death level is one part.
   - *Reference:* arm 1's Δ(s) (C55's caution, S^B share of S + E deciders; C55 cache, seeds 0–2),
     mean ± SE.
   - *Information:* the same with days 0–13 left out (C74's start-up check), and stand-in (b)'s Δ on
     seeds 0–9.

3. **Selection-free answer-level check.**
   - *Data:* every stored arm-2 answer in S1 and S2 (seeds 0–2; each stored answer counted once, as in
     C74's pool). Each answer's prompt fields are recovered by replaying the run from its stored answers
     (0 requests; the replay must reproduce `outputs.npz` bit for bit).
   - *Outcome:* the stated caution, stay home share + precautions share (0–1) of the stored answer.
   - *Predictor:* x = the 7-day death figure as shown in the prompt (reported deaths in the past week,
     the rendered whole number).
   - *Model:* OLS of caution on x with a fixed effect for each (current action × age band) cell (30
     cells), S1 and S2 pooled. Report the slope (change in caution per additional death in the past
     week) with a cluster-robust (CR1) SE, clustered by seed (3 clusters: seed s's S1 and S2 answers
     together), against 2 SE and t(df = 3 − 1 = 2) = 4.30 SE.
   - *Levels:* the mean caution of answers with x = 0 against the answers in the highest-death tenth
     (x ≥ the 90th percentile of x over all answers; count reported, since ties can make it more than
     10%). Report raw means with counts, and the difference adjusted for cell (the same regression on
     an indicator, restricted to those two groups) with its seed-clustered SE.
   - *Information:* the slope per scenario; clusters by run (6); and the slope with the prompt's other
     numbers added (the previous week's figure, cumulative deaths, social norm, day, occupation
     flexibility, response efficacy), because the death figure moves together with them.

4. **Expected results (Claude Code), [Speculation]:**
   - (2) Arm 2's mean caution falls from S1 to S2 by about 0.01–0.05, and stand-in (b)'s by about
     0–0.02. D < 0 beyond 2 SE (medium-low); beyond 4.30 SE (low). Arm 1's caution falls clearly, by
     more than arm 2's (medium).
   - (3) The slope is positive and beyond 2 SE (medium); beyond 4.30 SE (low-medium, only 3 clusters).
     Caution at x = 0 is about 0.70–0.72, and the highest-death tenth is higher by about 0.05–0.10
     (medium-low). Adding the prompt's other numbers shrinks the slope but keeps it positive
     (low-medium).

*Note 7 Dec 2026 (added after C76 was committed, still before any arm-2 S2 run; the text above is
unchanged):* the reading of point 2's main test follows C70's two thresholds. A fall of arm 2's caution
larger than the stand-in's (D < 0) beyond 2 SE but not beyond 4.30 SE is **weak evidence**; beyond
4.30 SE it is **clear evidence**; within 2 SE it gives **no evidence either way**.

*Note 7 Dec 2026, 18:04 (+08:00), second (the text above, including the first note, is unchanged).
Written when `results/arm2/S2_N15000_seed0/` had been created (18:04:21) but was still empty (no
ledger, no answers, no outputs): no S2 request had been sent and no S2 output existed. The second model
check (`results/arm2/model_check_S2/`, sent 18:03) holds no S2 run data and was not scored here.*
**One grading for every threshold in C76, in both directions.** A quantity beyond 2 SE but not beyond
4.30 SE is **weak evidence**; beyond 4.30 SE it is **clear evidence**; within 2 SE it gives **no
evidence either way** (it does not show equality). This applies to:
- point 1: every difference judged against 2 SE and 4.30 SE, as evidence of a difference in the
  direction of its sign;
- point 2's D: D < 0 as evidence that arm 2's caution falls more than the stand-in's, D > 0 as evidence
  that it falls less (this extends the first note to D > 0);
- point 3's slope: a positive slope as evidence that stated caution rises with the 7-day death figure
  among questions with the same current action and age band, a negative slope as evidence that it falls.

The grading describes the strength of evidence only; pass marks keep their own definitions (A28/A31
pass mark (a), E26, C42). Point 3's cell-adjusted level difference and C76's information items have no
threshold in C76, and this note adds none.

*Note 18 Dec 2026 (Max; the text above is unchanged):* point 2's main test compares arm 2 with stand-in (b), which draws from
C74's zero-death pool, so the timing caveat at the end of C74 may apply. The test compares the change from S1 to S2, and both
scenarios use the same pool, so the mismatch may partly cancel. This has not been checked. Point 3 does not use the stand-in.


**C77 — Arm 2, S2, seed 0: COMPLETE; S2 model check: GO. [Measured facts only; no outcome measure.]**
Run 7–8 Dec 2026 on Max's PC, `experiments/step18_arm2_run.py --run --scenario S2 --n 15000 --seed 0
--cap 600000` (C75 setup and cap; runner unchanged since commit fa785fc); folder
`results/arm2/S2_N15000_seed0/`. First request 7 Dec 18:05:18, after C76 and both its notes (the second
written at 18:04 with the folder still empty).

*Part A — seed 0.*
- *Completion:* all 600 days saved (every daily series has 600 finite values). Agents were asked on
  131 consecutive days, 0–130; **the A55 stop applied from day 131** (the first day starting with
  E + I = 0). 583,967 decisions.
- *Requests:* **285,018 in the ledger, 285,017 answers stored.** The 1 extra is a request that timed
  out (APITimeoutError, no HTTP status; ledger id 213,368, 7 Dec 23:55:21) and was re-sent successfully
  by the client. 1 key has two ledger lines; 0 keys re-sent after a valid answer; every request has a
  recorded response or error.
- *Replies:* 285,017/285,017 valid at the first attempt; A61 retries 0; **fallbacks 0**; reasoning
  text 0 characters and finish "stop" on all; model served "qwen3.8-flash"; every answer key starts
  `S2|15000|0|` (A80).
- *Replay:* the run replayed from `answers.jsonl` alone (0 requests) is bit-identical to
  `outputs.npz` (14 arrays).
- *SHA-256:* `answers.jsonl` `0442576c275ca5909aeb3dc705167724ba0ae9432222c3e62782d38d4dd38cd2`;
  `outputs.npz` `3fe8e7c8171045a185667984218ea79c78ad7201b29b311a860921485091baf9`.
- *Cost (pay-as-you-go equivalent):* 89,701,760 input and 3,811,785 output tokens (314.72 and 13.37
  per reply) = **$15.25** at $0.15 / $0.47 per M (C57) and **$11.59** at $0.113 / $0.382 per M (prices
  given by Max on 4 Dec 2026, not checked against the price page here). Cached input tokens: 0 on all
  285,017 replies. The timed-out request returned no token counts and is not included. Token Plan
  Credits: not available.
- *Time:* one session, no pause, **27,539 s (7.65 h)**, **10.35 requests per second**.
- *Information:* 285,018 requests is 0.72 of C75's scaled estimate for seed 0 (394,038) and 0.87 of
  the unscaled stand-in mean (328,130), inside the stand-in's range (160,119–498,288).
- *Blinding:* no outcome measure was computed or printed and no arm was compared; C76's analysis waits
  for all three S2 seeds. The runner itself writes final S, peak prevalence and total infected to
  `summary.json`; Claude Code did not print them.

*Part B — arm-2 running total (S1 + S2):*

| | requests | input / output tokens | $0.15 / $0.47 | $0.113 / $0.382 |
|---|---|---|---|---|
| S1, seeds 0–2 (C72) | 2,147,800 | 677,946,868 / 28,798,725 | $115.23 | $87.61 |
| S2, seed 0 | 285,018 | 89,701,760 / 3,811,785 | $15.25 | $11.59 |
| **arm 2 so far** | **2,432,818** | 767,648,628 / 32,610,510 | **$130.47** | **$99.20** |

  Against the **US$141 approved** (C70, where it is stated for S1): **$10.53 under** at C57's prices
  ($41.80 at $0.113 / $0.382). The two 20-call model checks add $0.0021. [Estimate, not a measurement]
  C75's scaled estimates for S2 seeds 1 and 2 (240,194 and 485,593 requests) at seed 0's cost per
  request ($0.00005349) are $12.85 and $25.98, together $38.83, which would bring arm 2 to about
  $169.30, $28.30 over $141; with both runs at the 600,000 cap, $194.67. Seed 0 used 0.72 of its
  scaled estimate.

*Part C — S2 model check, C68's criteria: GO.* Sent 7 Dec 2026, 18:03:51–18:03:54 (+08:00), 84 s
before seed 0's first request (`py -3.14 experiments/step20_model_check.py --check S2 --run`, commit
b37db44; `results/arm2/model_check_S2/`, `run.json` SHA-256
`cee3798b70c1c4cb1902e5b8237685bbc6dc2b455d0e8d705071977823da3dea`); scored again offline by Claude
Code on 8 Dec 2026 (`--check S2 --score`), with the same numbers as Max reported. 20 requests (cap 25),
0 retries, 0 errors, 0 fallbacks; 6,301 input and 268 output tokens ($0.0011 pay-as-you-go
equivalent).
1. Valid first time 20/20; reasoning text 0 characters on all 20 → **holds**.
2. Prompt token counts equal the pilot's for the same prompt 20/20 → **holds** (request settings also
   equal to the pilot's; model served "qwen3.8-flash"; finish "stop" on all).
3. Shift in mean A −0.0023 (SE 0.0234, **−0.10 SE**); shift in mean A + B +0.0119 (SE 0.0170,
   **+0.70 SE**); both within 2 SE → **holds**.
- *Information, not a criterion:* new answers inside the pilot's range for their prompt: A 19/20
  (falling3: 0.20 against 0.05–0.15), A + B 18/20 (early2: 0.35 against 0.05–0.30; falling1: 0.75
  against 0.80–0.95).
- *Format change in the reply's usage record:* `completion_tokens_details` now returns a token
  breakdown (`reasoning_tokens` None; `text_tokens` equal to the completion tokens; the other fields
  None) where the pilot and C68's check (3 Dec) returned None. Reasoning characters are still 0 on every
  reply. The same breakdown is on all 285,017 replies of S2 seed 0; S1 seed 2's last reply (6 Dec 13:38)
  still returned None, so the change came between then and 7 Dec 18:03. Prompt tokens and request
  settings are unchanged. [Speculation, medium] a change in how the service reports usage, not in
  the model's replies; not checked further.


**C78 — Arm 2, S2, seed 1: COMPLETE. [Measured facts only; no outcome measure.]** Run 8–9 Dec 2026 on
Max's PC, `experiments/step18_arm2_run.py --run --scenario S2 --n 15000 --seed 1 --cap …` (C75 setup;
runner unchanged since commit fa785fc); folder `results/arm2/S2_N15000_seed1/`.
- *Completion:* all 600 days saved (every daily series has 600 finite values). **The A55 stop did not
  apply: agents were asked on all 600 days, 0–599**, because every day started with E + I > 0; the run
  ended at the 600-day limit. 2,445,245 decisions.
- *Requests:* **1,246,135 in the ledger, 1,246,124 answers stored.** The 11 extra are:
  - 10 requests that failed in transport and were re-sent successfully by the client: 4 timeouts
    (APITimeoutError, no HTTP status) and 6 × HTTP 429 (Throttling.ResourceExhausted; 1 on 8 Dec 08:03,
    5 on 9 Dec 09:04:53–09:05:29);
  - 1 A61 retry: the reply at ledger id 192,442 (8 Dec 07:12) was "A=1, B=88, C=1", which sums to 90,
    outside A64's 98–102, so it was invalid; the retry (ledger id 192,447) was valid.

  11 keys have two ledger lines; 0 keys re-sent after a valid answer; every request has a recorded
  response or error.
- *Replies:* 1,246,123/1,246,124 answers valid at the first attempt (**the first invalid reply in the
  full arm-2 runs**; S1 and S2 seed 0 had none); A61 retries 1; **fallbacks 0**; reasoning text 0
  characters and finish "stop" on all 1,246,125 replies, the invalid one included; model served
  "qwen3.8-flash"; every answer key starts `S2|15000|1|` (A80).
- *Replay:* the run replayed from `answers.jsonl` alone (0 requests) is bit-identical to
  `outputs.npz` (14 arrays).
- *SHA-256:* `answers.jsonl` `a67a80c614e775990096eb020d26ed8c6ede5f00125d9fb24ec3ade47aa28c6b`;
  `outputs.npz` `a3e2f6cc988a061009f67f2381b9122d97dfda36b66d9b94b6604802966656f2`.
- *Cost (pay-as-you-go equivalent):* 393,191,211 input and 16,671,297 output tokens (315.53 and 13.38
  per reply, 1,246,125 replies including the invalid one) = **$66.81** at $0.15 / $0.47 per M (C57) and
  **$50.80** at $0.113 / $0.382 per M (prices given by Max on 4 Dec 2026, not checked against the price
  page here). Cached input tokens: 0 on all replies. The 10 failed requests returned no token counts and
  are not included. Token Plan Credits: not available.
- *Cap history:* **600,000** (C75) → **1,300,000**, raised by Max after the run paused at the first cap
  (8 Dec 19:23:43, while asking on day 281; 599,995 answers stored). The run **ended under the second
  cap, at 1,246,135, at the 600-day limit.**
- *Time:*
  - session 1, cap 600,000: 600,000 requests, **62,203 s (17.28 h), 9.65 requests per second**;
  - session 2, cap 1,300,000: 646,135 requests, **65,725 s (18.26 h), 9.83 requests per second**,
    started 20 min after the pause.

  In all **127,928 s (35.54 h), 9.74 requests per second**; 35.87 h from the first request (8 Dec
  02:07:00) to the last reply (9 Dec 13:59:06), the pause included.
- *Information:* 1,246,135 requests is **5.19× C75's scaled estimate for seed 1** (240,194) and 4.32×
  the highest of the stand-in's 10 repeats (288,588). C75's estimates did not bound this run.
- *Blinding:* no outcome measure was computed or printed and no arm was compared; C76's analysis waits
  for all three S2 seeds. The only epidemic fact stated here is the one asked for, that asking ran to
  day 599. The runner writes final S, peak prevalence and total infected to `summary.json`; Claude
  Code did not print them.
- *Running totals:*

| | requests | answers | input / output tokens | $0.15 / $0.47 | $0.113 / $0.382 |
|---|---|---|---|---|---|
| S1, seeds 0–2 (C72) | 2,147,800 | 2,147,785 | 677,946,868 / 28,798,725 | $115.23 | $87.61 |
| S2, seed 0 (C77) | 285,018 | 285,017 | 89,701,760 / 3,811,785 | $15.25 | $11.59 |
| S2, seed 1 | 1,246,135 | 1,246,124 | 393,191,211 / 16,671,297 | $66.81 | $50.80 |
| **S2 so far** | **1,531,153** | **1,531,141** | 482,892,971 / 20,483,082 | **$82.06** | **$62.39** |
| **arm 2 so far** | **3,678,953** | **3,678,926** | 1,160,839,839 / 49,281,807 | **$197.29** | **$150.00** |

  Against the **US$141 approved** (C70, where it is stated for S1): **$56.29 over** at C57's prices
  ($9.00 over at $0.113 / $0.382). The two 20-call model checks add $0.0021. [Estimate, not a
  measurement] S2 seed 2 at seed 1's cost per request ($0.00005362): $26.04 at C75's scaled estimate
  (485,593 requests; C75's estimate for seed 1 was 5.19× too low), $32.17 at 600,000 requests,
  $69.70 at 1,300,000.

*Note 9 Dec 2026:* the budget comparison against US$141 is replaced by C79, which compares each scenario
with its own approval.


**C79 — Key owner's budget approval for arm 2 beyond S1: "finish S2 (all 3 seeds)". [Key owner's
approval, as reported by Max; recorded 9 Dec 2026.]** No API calls.
- *Approval:* beyond S1 (the US$141 of C70), the key owner approved **"finish S2 (all 3 seeds)"**:
  arm-2 S2 seeds 0, 1 and 2 (C75). No dollar figure for S2 was reported to Claude Code. This is the
  key owner's OK for the S2 runs that C75 recorded as "not yet given" (A76).
- *Caps above C75's per-run cap of 600,000:*
  - **S2 seed 1** was resumed above its 600,000 cap on 8 Dec 2026. It paused at the cap at 19:23:43
    and was resumed at 19:43:56 with cap 1,300,000; it ended at 1,246,135 requests (C78).
  - **S2 seed 2** was started on 9 Dec 2026 with **cap 1,215,000** requests (0.975 × seed 1's
    1,246,135). Its folder was not opened for this entry.
- *Budget against the approved totals (replaces C78's comparison of S1 + S2 spending with S1's US$141):*

| | approved | spent ($0.15 / $0.47; $0.113 / $0.382) | at most |
|---|---|---|---|
| S1, seeds 0–2 | US$141 (C70) | $115.23; $87.61 (C72) | complete: **$25.77 under** |
| S2, seeds 0–2 | "finish S2 (all 3 seeds)"; no dollar figure | seeds 0–1: $82.06; $62.39 (C77, C78); seed 2 running | seed 2 at its cap: $65.14; $49.53. **S2: $147.21; $111.92** |
| arm 2 | | $197.29; $150.00 | **$262.43; $199.53** |

  [Estimate, not a measurement] "At most" puts seed 2 at its 1,215,000-request cap at seed 1's cost per
  request ($0.00005362; $0.00004077). Reaching the cap pauses the run (C65), so the cap bounds the cost
  unless it is raised. Pay-as-you-go equivalents; Token Plan Credits: not available.


**C80 — Arm 2, S2, seed 2: COMPLETE; final arm-2 totals (all paid runs finished). [Measured facts.]**
Run 9–10 Dec 2026 on Max's PC, `experiments/step18_arm2_run.py --run --scenario S2 --n 15000 --seed 2
--cap 1215000` (C75 setup, C79 cap; runner unchanged since commit fa785fc); folder
`results/arm2/S2_N15000_seed2/`. Checked on 10 Dec 2026, before any S2 measure was computed. No API
calls.
- *Completion:* all 600 days saved (every daily series has 600 finite values). Agents were asked on
  112 consecutive days, 0–111; **the A55 stop applied from day 112** (the first day starting with
  E + I = 0). 500,898 decisions.
- *Requests:* **244,016 in the ledger = 244,016 answers stored.** No request failed: 0 transport
  errors, no key has two ledger lines, every request has a recorded response.
- *Replies:* 244,016/244,016 valid at the first attempt; A61 retries 0; **fallbacks 0**; reasoning text
  0 characters and finish "stop" on all; model served "qwen3.8-flash"; every answer key starts
  `S2|15000|2|` (A80).
- *Replay:* the run replayed from `answers.jsonl` alone (0 requests) is bit-identical to
  `outputs.npz` (14 arrays).
- *SHA-256:* `answers.jsonl` `20389112f8721e3a963208c1209629d95b143ddb2686295d1bb0ed67f8f07fc7`;
  `outputs.npz` `1d98099f26e7335e56f004a33fd96a34b295ad6ed4ccd573224ecef14f4bf2df`.
- *Cost (pay-as-you-go equivalent):* 76,781,039 input and 3,262,574 output tokens (314.66 and 13.37
  per reply) = **$13.05** at $0.15 / $0.47 per M (C57) and **$9.92** at $0.113 / $0.382 per M (prices
  given by Max on 4 Dec 2026, not checked against the price page here). Cached input tokens: 0 on all
  replies. Token Plan Credits: not available.
- *Time:* one session, no pause, **22,962 s (6.38 h)**, **10.63 requests per second**; first request
  9 Dec 23:18:56, last reply 10 Dec 05:41:38.
- *Information:* 244,016 requests is 0.20 of the cap and 0.50 of C75's scaled estimate for seed 2
  (485,593).
- *Final totals:*

| | requests | answers | decisions | input / output tokens | $0.15 / $0.47 | $0.113 / $0.382 | wall |
|---|---|---|---|---|---|---|---|
| S2, seed 0 (C77) | 285,018 | 285,017 | 583,967 | 89,701,760 / 3,811,785 | $15.25 | $11.59 | 27,539 s |
| S2, seed 1 (C78) | 1,246,135 | 1,246,124 | 2,445,245 | 393,191,211 / 16,671,297 | $66.81 | $50.80 | 127,928 s, 2 sessions |
| S2, seed 2 | 244,016 | 244,016 | 500,898 | 76,781,039 / 3,262,574 | $13.05 | $9.92 | 22,962 s |
| **S2** | **1,775,169** | **1,775,157** | **3,530,110** | 559,674,010 / 23,745,656 | **$95.11** | **$72.31** | 178,429 s (49.56 h), 9.95 req/s |
| S1 (C72) | 2,147,800 | 2,147,785 | 3,743,476 | 677,946,868 / 28,798,725 | $115.23 | $87.61 | 227,471 s (63.19 h) |
| **arm 2** | **3,922,969** | **3,922,942** | **7,273,586** | 1,237,620,878 / 52,544,381 | **$210.34** | **$159.92** | 405,900 s (112.75 h) |

  Against the approvals (C79): S1 $115.23 of US$141; S2 complete, all 3 seeds as approved, $95.11
  ($52.10 below C79's "at most" of $147.21, because seed 2 stopped at 244,016 requests). The two 20-call
  model checks add $0.0021. In all six arm-2 runs: 3,922,942 answers; 1 invalid first reply (S2 seed
  1, valid on its A61 retry); 0 fallbacks; the 27 requests beyond the answer count are 26 re-sent by
  the client after transport errors (S1 15, S2 11) and the 1 A61 retry.

*Note 12 Dec 2026:* $0.113/$0.382 is qwen3.8-flash's Global-scope price; our endpoint (token-plan.ap-southeast-1) is the International scope, so $0.15/$0.47 is the applicable list price. Arm 2's pay-as-you-go equivalent is $210.34. (Prices read on the Model Studio pricing page, 12 Dec 2026; C84.)


**C81 — Arm-2 S2 results, seeds 0–2 (C75), and C76's pre-registered analysis. [Measured facts; Part
E's information items and anything outside C76 are labelled.]** Computed 10 Dec 2026, after all three S2
runs were complete and checked (C80). `py -3.14 experiments/step22_noreaction.py --sim --scenario S2`,
then `py -3.14 experiments/step23_arm2_s2.py --answers`, `--score`, `--figures`; logs
`results/arm2/step23.log`, `results/arm2/answers_table.log`, `results/arm2/noreaction/sim_S2.log`;
scores `results/arm2/step23_scores.json`; figures `results/arm2/figures/S2_*`. No API calls.
- *Same code as C73.* `step23_arm2_s2.py` calls step21's `part_b`, `part_c`, `part_d` and `figures`
  with the scenario set to S2. Changes to `step21_arm2_s1.py`: the scenario can be passed to `run_dir`,
  `load_arm2` and `make_get` (default S1); "S1" in printed text, figure titles and file names becomes the
  scenario; the caution figure handles a run with no A55 stop. [Measured] With no scenario, step21
  reproduces C73's `step21.log` and `step21_scores.json` byte for byte. `step22_noreaction.py` gains
  `--sim --scenario S2` (stand-in (b) only, the one C76 names; seeds 0–9; `runs_S2.npz`); its 20 S1 runs
  re-made with the edited code are bit-identical to C74's `runs.npz` (220 arrays).
- *Settings:* as S1 with R0 2, T_H 14 (C75). Controls: C55's same-seed AlwaysNormal runs (seeds 0–2:
  final S 0.2009 / 0.2115 / 0.2073, peak I 1,821 / 1,717 / 1,668, T10–90 42 / 42 / 43 d).

*Part B — every C73 measure, S2 (columns as C73 Part B; E26 = runs meeting (i) / (ii) / (iii) / all;
n in brackets):*

| arm (seeds, n) | stretch [CI] | runs > ×1.5 | peak red % | final S (SD) | attack | active d600 | waves | E24 DR (n) | E26 (i)/(ii)/(iii)/all | mean caution | max stay-home share | C42 mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **arm 2 (0–2, 3)** | **×4.60 [1.83, 10.17]** | 3/3 | **97.9** | **0.9411 (0.0812)** | 0.059 | 1/3 | 2.33 | **+0.799 (3)** | 3/3/1/1 → **FAIL** | 0.760 | 0.281 | not met |
| arm 1 (0–2, 3) | ×1.76 [1.47, 1.98] | 2/3 | 70.6 | 0.6772 (0.0095) | 0.323 | 0/3 | 1.00 | +0.823 (3) | 3/3/3/3 → PASS | 0.753 | — | not met |
| arm 1 (0–9, 10) | ×2.26 [1.52, 3.65] | 6/10 | 69.6 | 0.6646 (0.0412) | 0.335 | 0/10 | 1.40 | +0.833 (10) | 10/10/10/10 → PASS | 0.719 | — | not met |
| rule 1 (0–2, 3) | ×2.72 [1.88, 3.71] | 3/3 | 98.2 | 0.9726 (0.0115) | 0.027 | 0/3 | 2.33 | +0.039 (3) | 3/3/0/0 → FAIL | 0.765 | 0.273 | not met |
| rule 1 (0–9, 10) | ×2.21 [1.54, 3.04] | 6/10 | 98.5 | 0.9776 (0.0220) | 0.022 | 0/10 | 1.80 | +0.060 (7) | 7/10/0/0 → FAIL | 0.743 | 0.273 | not met |
| rule 2 (0–2, 3) | ×0.83 [0.48, 1.40] | 0/3 | 99.0 | 0.9954 (0.0013) | 0.005 | 0/3 | 1.00 | +0.619 (2) | 2/3/0/0 → FAIL | 0.815 | 0.468 | not met |
| rule 2 (0–9, 10) | ×0.78 [0.48, 1.14] | 1/10 | 99.2 | 0.9964 (0.0014) | 0.004 | 0/10 | 1.10 | +0.457 (5) | 4/10/0/0 → FAIL | 0.792 | 0.468 | not met |
| rule 3 (0–2, 3) | ×1.02 [1.02, 1.02] | 0/3 | 3.7 | 0.2177 (0.0073) | 0.782 | 0/3 | 1.00 | +0.528 (3) | 3/0/3/0 → FAIL | 0.020 | 0.011 | not met |
| rule 3 (0–9, 10) | ×1.03 [1.03, 1.04] | 0/10 | 3.6 | 0.2161 (0.0084) | 0.784 | 0/10 | 1.10 | +0.551 (10) | 10/0/10/0 → FAIL | 0.020 | 0.011 | not met |
| rule 4 (0–2, 3) | ×3.14 [2.83, 3.40] | 3/3 | 78.5 | 0.5484 (0.0042) | 0.452 | 0/3 | 1.33 | +0.105 (3) | 3/0/3/0 → FAIL | 0.426 | 0.234 | not met |
| rule 4 (0–9, 10) | ×2.87 [2.73, 3.03] | 10/10 | 77.9 | 0.5409 (0.0163) | 0.459 | 0/10 | 1.20 | +0.104 (10) | 10/0/10/0 → FAIL | 0.426 | 0.235 | not met |
| rule 5 (0–2, 3) | ×1.07 [1.00, 1.19] | 0/3 | 8.0 | 0.2222 (0.0188) | 0.778 | 0/3 | 1.00 | +0.122 (3) | 3/0/3/0 → FAIL | 0.010 | 0.245 | not met |
| rule 5 (0–9, 10) | ×1.10 [1.06, 1.14] | 0/10 | 11.4 | 0.2250 (0.0129) | 0.775 | 0/10 | 1.10 | +0.220 (10) | 10/0/10/0 → FAIL | 0.011 | 0.263 | not met |

- *Arm 2 per seed (0 / 1 / 2; mean ± SE, n = 3):* stretch ×1.83 / ×10.17 / ×1.86 (4.62 ± 2.77; T10–90
  77 / 427 / 80 d); peak reduction 98.9 / 96.0 / 98.9% (97.9 ± 1.0); peak I 21 / 68 / 18 on day 9 / 60 /
  5; final S 0.9867 / 0.8473 / 0.9893 (0.9411 ± 0.0469); attack 0.013 / 0.153 / 0.011; E + I > 0 until day
  129 / 599 / 110, **seed 1 still active at day 600**; waves 1 / 4 / 2 (information; D9); E24 DR
  +0.869 / +0.719 / +0.809 (+0.799 ± 0.044, defined 3/3).
- *Information-only measures, arm 2:* DR vs the 7-day signal +0.552 / +0.421 / +0.453 (+0.475 ± 0.039,
  3/3); E26 max-lag DR +0.869 / +0.727 / +0.809, best lag 0 / +1 / 0 d; caution SD 0.109 / 0.051 / 0.119
  (all ≥ 0.05); **attack ≥ 0.10 in 1/3 (seed 1)**; mean caution 0.763 / 0.758 / 0.759; largest stay-home
  share 0.281 / 0.244 / 0.269; mean people in H in the main phase 0.32 (arm 1 2.65, seeds 0–2).
- **Pass mark (a), arm 2 vs the same-seed controls: PASS.** Peak I −1,699.7 ± 50.2 (−33.88 SEM, n = 3);
  final S +0.7345 ± 0.0494 (+14.88 SEM, n = 3); both also beyond 4.30. Every other arm passes on seeds
  0–2 and 0–9, **except rule 5 on seeds 0–2: FAIL** (peak I −1.95 SEM, final S +1.56 SEM; it passes on
  seeds 0–9, −5.00 / +5.18 SEM).
- *Caveats:* arm 2's stretch rests on seed 1 (×10.17, the run still active at day 600); at n = 3 the
  bootstrap CI [1.83, 10.17] is the range of the three per-run values and every stretch difference in
  Part C is within 2 SE. E26 FAILS for arm 2 on criterion (iii) alone (attack ≥ 0.10, met by seed 1
  only): (i) and (ii) hold in 3/3.

*Part C — paired on seeds 0–2, arm 2 minus X (mean, SE = SD/√3, |mean|/SE; n = 3 runs, except n = 2 for
E24 DR against rule 2, whose E24 DR is undefined in 1 run). Graded by C76's rule (second note): **C**
clear evidence (> 4.30 SE), **W** weak (> 2 SE), **N** no evidence either way (≤ 2 SE):*

| measure | − arm 1 | − rule 1 | − rule 2 | − rule 3 | − rule 4 | − rule 5 |
|---|---|---|---|---|---|---|
| peak reduction | +0.274 (0.018) 15.1 C | −0.003 (0.009) 0.30 N | −0.011 (0.010) 1.10 N | +0.942 (0.020) 47.5 C | +0.193 (0.024) 8.15 C | +0.898 (0.041) 21.8 C |
| final S | +0.264 (0.051) 5.16 C | −0.032 (0.041) 0.77 N | −0.054 (0.047) 1.15 N | +0.723 (0.051) 14.3 C | +0.393 (0.045) 8.83 C | +0.719 (0.046) 15.8 C |
| stretch | +2.86 (2.74) 1.04 N | +1.89 (2.29) 0.82 N | +3.80 (2.90) 1.31 N | +3.60 (2.77) 1.30 N | +1.48 (2.64) 0.56 N | +3.55 (2.80) 1.27 N |
| E24 DR | −0.024 (0.040) 0.60 N | +0.760 (0.100) 7.58 C | +0.220 (0.010) 22.4 C (n 2) | +0.271 (0.003) 79.3 C | +0.694 (0.034) 20.5 C | +0.677 (0.145) 4.68 C |

  No difference falls in the weak band. Clear evidence that arm 2's peak reduction and final S are higher
  than arm 1's and rules 3, 4 and 5's, and its E24 DR higher than every rule's. No evidence either way:
  arm 2 vs rules 1 and 2 on peak reduction and final S (the two rules that almost stop the epidemic);
  arm 2 vs every arm on stretch; arm 2 vs arm 1 on E24 DR. *Reference (arms 1 and 3, arm 1 minus each
  rule, 20 differences):* on seeds 0–9, 16 beyond 2 SE and 15 beyond t(0.975, 9) = 2.26 SE (the 4 not
  beyond 2 SE and the 1 between are all stretch); on seeds 0–2, 20 beyond 2 SE and 16 beyond 4.30 SE.

*Part D — ranks of the seven, seeds 0–2 for all (1 = largest):*
- Curve measures. Stretch: arm 2 ×4.60 > rule 4 ×3.14 > rule 1 ×2.72 > arm 1 ×1.76 > rule 5 ×1.07 > rule
  3 ×1.02 > rule 2 ×0.83 (**arm 2 1st**, also with the others on seeds 0–9; no stretch difference
  involving arm 2 is beyond 2 SE). Peak reduction: rule 2 99.0% > rule 1 98.2% > arm 2 97.9% > rule 4
  78.5% > arm 1 70.6% > rule 5 8.0% > rule 3 3.7% (**arm 2 3rd**, also with the others on seeds 0–9;
  within 2 SE of rules 1 and 2).
- Mechanism measures. E24 DR: arm 1 +0.823 > arm 2 +0.799 > rule 2 +0.619 (n 2) > rule 3 +0.528 > rule 5
  +0.122 > rule 4 +0.105 > rule 1 +0.039 (**arm 2 2nd**, 0.60 SE behind arm 1; also 2nd with the others on
  seeds 0–9). E26: **PASS for arm 1 only** (3/3; 10/10 on seeds 0–9); FAIL for arm 2 (1/3) and all five
  rules (0/3; 0/10). Rules 1 and 2 fail on (iii) (attack < 0.10), rules 3–5 on (ii) (caution SD < 0.05).
  Information: E26's max-lag DR puts arm 2 3rd (+0.802, behind arm 1 +0.894 and rule 3 +0.848).
- **Plainly: in S2 the two kinds of measure do not agree about arm 2 as they did in S1.** On the curve
  measures arm 2 is 1st (stretch) and 3rd (peak reduction); on the mechanism measures it is 2nd on E24 DR
  but **fails E26**. The E26 failure comes from criterion (iii) alone: arm 2 kept the attack below 0.10
  in two of its three runs (0.013 and 0.011), and E26 counts such runs as failing; criteria (i) and (ii)
  hold in 3/3. Read with C74, the remaining agreement (high curve effect, high E24 DR) does not show that
  arm 2's caution is driven by deaths.

*Part E — C76, PRE-REGISTERED, exactly as written there and in its two notes.*

(2) *Main test.* Per-run mean caution as C66 (`step21.per_seed`; C39 caution for arm 2 and stand-in (b),
C55's S^B share for arm 1), averaged over days with end-of-day E + I > 0. Stand-in (b) in S2: seeds 0–9,
no empty cell used, 107,161–1,255,841 answers drawn per run.

| | S1, seeds 0 / 1 / 2 | S2, seeds 0 / 1 / 2 | Δ = S2 − S1 | mean Δ ± SE (n = 3) |
|---|---|---|---|---|
| arm 2 | 0.7592 / 0.7666 / 0.7560 | 0.7625 / 0.7581 / 0.7588 | +0.0032 / −0.0085 / +0.0029 | −0.0008 ± 0.0039 |
| stand-in (b) | 0.7256 / 0.7241 / 0.7257 | 0.7287 / 0.6777 / 0.7189 | +0.0031 / −0.0465 / −0.0068 | −0.0167 ± 0.0152 |
| arm 1 (reference) | 0.7660 / 0.7303 / 0.7153 | 0.7725 / 0.7576 / 0.7303 | +0.0065 / +0.0273 / +0.0150 | +0.0163 ± 0.0060 |

- **D(s) = Δ_arm2 − Δ_(b) = +0.0001 / +0.0380 / +0.0096; mean D +0.0159, SE 0.0114, 1.40 SE → no
  evidence either way** (C76: this does not show that the two falls are equal). The sign is the opposite
  of the predicted one: arm 2's caution did not fall from S1 to S2, while the stand-in's fell slightly.
- *Information (C76 sets no threshold; not graded):* with days 0–13 left out, Δ arm 2 +0.0249 / −0.0128 /
  +0.0304 (+0.0142 ± 0.0136), (b) −0.0084 / −0.0188 / −0.0102 (−0.0125 ± 0.0032), arm 1 −0.0298 / +0.0211 /
  +0.0011 (−0.0025 ± 0.0148); D +0.0333 / +0.0059 / +0.0407, mean +0.0266 ± 0.0106 (2.52 SE, same sign as
  the main test). Stand-in (b)'s Δ on seeds 0–9: −0.0173 ± 0.0106 (n = 10; per seed in the log).

(3) *Answer-level check.*
- *Data:* 3,922,942 stored answers (S1 2,147,785; S2 1,775,157; seeds 0–2), each counted once; all six
  replays from stored answers are bit-identical to `outputs.npz`; fallback answers 0. Each answer's
  prompt numbers are read from the prompt text, and for every prompt the death figure read equals the
  renderer's (asserted). S1's zero-figure counts equal C74's zero-signal pool (412,081 / 269,964 /
  436,789). x (deaths in the past week, as shown): mean 0.527, median 0, max 8; **x = 0 on 2,442,510
  answers (62.3%)**; 79,573 answers on days 0–6, where the figure is deaths since the outbreak began.
- **Slope: +0.0147 per death in the past week (CR1 SE 0.0015, 3 seed clusters, n = 3,922,942), 9.77 SE →
  clear evidence that the stated caution rises with the death figure, among questions with the same
  current action and age band (30 cells).** [Measured] On a 300,000-answer subsample, `fe_ols` gives the
  same slope and SE as an explicit regression with 30 dummies (to 8 decimals).
- *Levels:* the 90th percentile of x is 1, so "the highest-death tenth" is every answer with x ≥ 1:
  **1,480,432 answers (37.7%), not a tenth** (the ties C76 anticipated). Mean stated caution 0.7196 at
  x = 0 (2,442,510 answers) and 0.7735 at x ≥ 1; raw difference +0.0539. Cell-adjusted difference
  +0.0280 (CR1 SE 0.0027, 10.3 SE; C76 sets no threshold for this, not graded).
- *Information (not graded):* slope in S1 only +0.0157 (SE 0.0026), in S2 only +0.0200 (SE 0.0003); with
  6 run clusters SE 0.0019 (7.70 SE); with the prompt's other numbers, x +0.0120 (SE 0.0005), the
  previous week's figure +0.0034, cumulative deaths −0.0005 per death, social norm −0.0003 per point,
  day −0.00006, occupation flexibility +0.0005 per point, response efficacy +0.0278 per point (0–10).
  With 3 clusters the SE is fragile, as C76 notes; S2's SE of 0.0003 and efficacy's of 0.00002 show how
  small it can come out.

*Predictions (C76 point 4) against the outcome:*

| C76 prediction [confidence] | outcome |
|---|---|
| (2) arm 2's mean caution falls from S1 to S2 by about 0.01–0.05 | **not as predicted**: −0.0008 ± 0.0039 (no fall) |
| (2) stand-in (b)'s falls by about 0–0.02 | as predicted: −0.0167 ± 0.0152 |
| (2) D < 0 beyond 2 SE [medium-low] | **not as predicted**: D = +0.0159, 1.40 SE, no evidence either way, opposite sign |
| (2) D < 0 beyond 4.30 SE [low] | not as predicted |
| (2) arm 1's caution falls clearly, by more than arm 2's [medium] | **not as predicted**: arm 1's rose, +0.0163 ± 0.0060 |
| (3) slope positive, beyond 2 SE [medium] | as predicted: +0.0147, 9.77 SE |
| (3) beyond 4.30 SE [low-medium] | as predicted |
| (3) caution at x = 0 about 0.70–0.72 | as predicted: 0.7196 |
| (3) highest-death tenth higher by about 0.05–0.10 [medium-low] | raw +0.054, within the range at its low end; cell-adjusted +0.028, below it; the group is 37.7% of answers (x ≥ 1), not a tenth |
| (3) other prompt numbers shrink the slope but keep it positive [low-medium] | as predicted: +0.0147 → +0.0120 |

- [Speculation, medium] The two results fit together if Qwen's stated caution does respond to the death
  figure, but only weakly at the figures this world produces: 0–8 deaths in a week, zero in 62% of
  answers. The response, about +0.015 per weekly death or +0.03 between zero and any deaths, is small
  next to a zero-death baseline of about 0.72 (0.7196 here; C74: 0.71 in S1). A difference that small
  would not show in a run-level test at n = 3, so the run-level caution barely moved between S1 and S2.
  Not tested.

*Part F — figures* (`results/arm2/figures/`, seeds 0, 1, 2): `S2_seed{s}_infectious.png` (daily I for
arm 2, arm 1 and the control) and `S2_seed{s}_caution_signal.png` (arm 2's caution, with the 7-day death
signal in a panel below on the same days axis; the A55 stop day marked for seeds 0 and 2; seed 1 is
labelled "no A55 stop: agents asked on every day to day 599").

*Note 10 Dec:* C82 shows that the C66 averaging window used in C76's main test is confounded by epidemic
length (S2 epidemics last far longer and include many zero-death days). Arm 1, which reacts to deaths by
design, falls clearly from S1 to S2 only in a fixed window. C81's pre-registered result ('no evidence
either way') stands as the pre-registered result; see C82–C83 for the exploratory fixed-window reading.
C81's arm-1 reference change (+0.0163 ± 0.0060) came from seeds 0–2 and does not hold on 10 seeds: on
seeds 0–9 it is −0.0090 ± 0.0155 (C82).

*Note 18 Dec 2026 (Max; the text above is unchanged):* Part E's main test (D = +0.0159, 1.40 SE, no evidence either way)
compares arm 2 with stand-in (b), which draws from C74's zero-death pool, so the timing caveat at the end of C74 may apply.
D compares the change from S1 to S2, and both scenarios use the same pool, so the mismatch may partly cancel. This has not
been checked.

*Note 19 Dec 2026 (Max; the text above is unchanged): arm 2's S2 stretch is TRUNCATED under A35.*
- **Rule (A35):** stretch (T10–90) is valid for a config only if every run has E + I = 0 by day 600. Otherwise the config is
  flagged TRUNCATED and its stretch is not reported as a duration.
- **Arm 2, S2, seeds 0–2:** seed 1 still has 1 infectious person at the end of day 599, the last day of the run. So:
  - arm 2's S2 stretch (×4.60) is **TRUNCATED**;
  - seed 1's ×10.17 is a lower bound. [Measured] This holds unless more than 7,000 further people were infected after day
    600, about three times the 2,280 infected in the whole run; the early end of the T10–90 window would then move later too;
  - arm 2's 1st place in Part D's S2 stretch ranking, and Part C's stretch row, must be read with that flag.
- **Other configs whose stretch is reported in C66–C111 (Claude Code, checked from the stored E and I of every run):** 98
  distinct configs, 959 runs, arm 2's S2 included. Besides arm 2's S2, **five more are TRUNCATED:**

| Config | Where its stretch is reported | Stretch (mean per-run, seeds 0–9) | Runs with E + I > 0 at the end of day 599 |
|---|---|---|---|
| stand-in (a), S2 | C92 3b table | ×3.93 | seed 2 (4 people) |
| stand-in (b), S2 | C92 3b table | ×4.06 | seed 7 (5 people) |
| W2, S2 | C92 3b table | ×3.37 | seed 2 (1 person) |
| rule 2, S3, p = 0.2 | C93, log table and the rules' order | ×10.55 | seeds 5 and 7 (3 and 7 people) |
| rule 2, S3, p = 0.5 | C93, log table and the rules' order | ×8.51 | seed 6 (10 people) |

  - Arm 2's S2 runs appear again in C92's table (×4.62, the mean of per-run ratios), so the flag applies there too.
  - Every other config has E + I = 0 at the end of day 599 in every run: arm 1 and the controls (S1–S3), rules 1–5 at p = 0.3
    (S1–S3), the other p values of C93, arm 2 in S1 and S3, W1, W2 in S1 and S3, stand-ins (a) and (b) in S1 and S3, and
    stand-in (c) in S1 and S3.
- Peak reduction, final S, E24 and E26 do not use T10–90, so this flag does not apply to them.

**C82 — Why did arm 1's mean caution rise from S1 to S2, and does the same explain arm 2's? EXPLORATORY,
NOT PRE-REGISTERED.** Asked by Max on 10 Dec 2026, after C81's results were seen. The hypotheses and
definitions below were written into this entry before anything in it was computed (written 10 Dec 2026, 21:54 (+08:00); the
script did not exist yet and no run had been made); the results were added under them afterwards, in the
same commit. No API calls.

*Question.* C81: arm 1's mean caution (C66 measure, C55 caution) rose from S1 to S2 by +0.0163 ± 0.0060
(seeds 0–2), although arm 1 reacts to deaths by design and S2 has fewer deaths. Why? Does the same explain
why arm 2's caution did not fall (−0.0008 ± 0.0039)?

*Hypotheses (Max's wording):*
- **H1 — Averaging window:** the C66 measure averages over days with infection present; S2's longer, flatter
  epidemics change which days are averaged.
- **H2 — Social-norm term:** in CBF, the return from cautious (S^B) to normal (S) depends on (S_normal + R)/N.
  In S2 fewer people recover, so this term stays lower, people return to normal more slowly, and caution
  stays higher despite fewer deaths.
- **H3 — Selection ("who is left"):** differences between S1 and S2 in which agents remain in the deciding
  pool.

*Where (S_normal + R)/N enters CBF, checked before any test of H2. [Fact]*
- Code: `CBFArm1.transitions` (`src/shared_world.py`, line 132) sets the precautions → normal (S^B → S) rate
  to μ_B·(n_S_normal + n_R)/N, recomputed at the start of every sub-step. The normal → precautions rate
  β_B·(1 − exp(−γ_beh·D(t))) does not contain the term. `run_cbf_behaviour` (`src/model.py`, line 274) is
  the same.
- Gozzi's source as recorded in C18 and D12 (`models/compartment_model_age_deaths.py`, lines 120–126): from
  S^B, one joint leave draw is split between relaxation `prob_SB_to_S = μ_B·(S+R)/N` and infection at r·foi.
  Adoption `prob_S_to_SB = β_B·(1−exp(−γ_beh·D(t)))` does not contain the term.
- So the term enters the S^B → S rate only, as H2 says. **H2 is kept as written.**
- [Fact, from the definitions] Every agent is in exactly one of S_normal, S^B, E, I, H, R, D, so the term
  equals (1 − c_S)·S/N + R/N, where S counts all susceptibles and c_S is the S^B share among them. Recovered
  agents always count as normal; susceptibles count only when not cautious. At the same c_S, a smaller
  epidemic (more S, fewer R) therefore gives a lower term, as H2 says. The term and caution also feed back on
  each other: a lower term slows relaxation, which raises c_S, which lowers the term.

*Runs (no API).*
- Arm 1 = `CBFArm1` unchanged (β_B 0.5, μ_B 0.01, γ_beh 1, r 0.5) with C55's settings: N 15,000 frozen quota
  population, per-agent f_D, 7-day signal, detection 0.7, 48 sub-steps, 600 days; S1 (R0 3) and S2 (R0 2),
  T_H 14; seeds 0–9.
- Re-run with an instrumented copy of `run_shared_world`'s hazard path in `experiments/step24_c82_caution.py`.
  Per day it records adoption (normal → precautions), relaxation (precautions → normal), infection of normal
  and of cautious susceptibles, and E → I; per sub-step, the count n_S_normal + n_R behind the term.
- *Checks:* all 20 runs reproduce C55's cached series bit for bit (every stored field, caution included);
  seed 0 in S1 and in S2 reproduces every output of `run_shared_world` bit for bit.
- Caution c(t) = C55's: S^B ÷ (S + E) at the end of day t (`step19.make_record`, kind "arm1").
- Differences: Δ(s) = S2 − S1, same seed; mean ± SE (SD/√n), with n and |mean|/SE. Exploratory, so no
  threshold is set: "beyond 2 SE" is used as a description only.

*1. Arm 1's mean caution three ways, seeds 0–9.*
- (a) C66: mean of c(t) over the days with end-of-day E + I > 0 (`step21.per_seed`). Seeds 0–2 must equal
  C81's values.
- (b) Fixed window: mean of c(t) over days 0–120 (121 days) in every run, whatever E + I is. After a run's
  epidemic ends, c(t) keeps its last value, as `run_shared_world` records it.
- (c) Matched death level: (a)'s days, split by the world's 7-day signal D(t) on that day (the input to
  adoption) into bins: 0 before the run's first non-zero signal; 0 after it; (0, 0.25]; (0.25, 0.5]; (0.5, 1];
  (1, 2]; > 2 reported deaths per day. Per seed and bin, mean c(t); per bin, Δ(s) over the seeds where both
  scenarios have days in the bin (n reported). Summary per seed: S2's bin means weighted by S1's share of
  days in each bin (bins present in both, weights renormalised), minus S1's mean over the same bins.
- *Reading:* H1 is supported if the rise seen under (a) is not there under (b) and (c) (Δ within 2 SE, or
  negative). If S2 stays above S1 under (c), caution is higher in S2 at the same death level, which points
  to H2 or H3.

*2. CBF decomposition, S1 vs S2.*
- Daily, per seed: adoption and relaxation (counts, and per agent: adoption ÷ normal susceptibles at the
  start of the day, relaxation ÷ S^B at the start of the day), the death signal D(t), and the term (the
  world's start-of-day `social_norm`). Seed means by day in a figure; means over (a)'s and (b)'s days in a
  table.
- *Exact accounting.* With B = S^B and M = S + E (all actions), each day B changes by adoption − relaxation −
  infection of S^B, and M by −(E → I). So c(t) − c(t−1) = [adoption − relaxation − infection of S^B +
  c(t−1)·(E → I)] / M(t), with c = 0 before day 0. Summing over days splits c(t), and so each mean in 1(a)
  and 1(b), exactly into four parts: adoption (+), relaxation (−), infection of cautious susceptibles (−),
  and E → I exits from the denominator (+). The split is asserted to reproduce c(t).
- Report each part's Δ (S2 − S1), mean ± SE, n = 10, under (a) and (b). The flow "that drives the S2
  difference" is the part with the largest Δ of the same sign as the total. Relaxation is H2's flow; the two
  infection parts together are H3's (for arm 1, selection acts only through infection); adoption is the
  death-driven flow.

*3. Diagnostic re-run (exploratory only).*
- S2, seeds 0–9, arm 1's rule unchanged except the relaxation rate. At day t, sub-step k it is
  μ_B·n_S1(t, k)/N, where n_S1(t, k) is n_S_normal + n_R in the same-seed S1 run at that sub-step. After the
  S1 run's epidemic ends, its last value is used (the value its `social_norm` series is filled with).
- Disease stream and draw order unchanged. Plumbing check: S1 run with its own recorded term must reproduce
  S1 bit for bit.
- Report mean caution (a) and (b) per seed for S1, S2 and S2-diagnostic; Δ_diag = S2-diagnostic − S1 beside
  Δ = S2 − S1; the paired difference S2-diagnostic − S2; and the diagnostic's attack (caution changes the
  epidemic).
- *Reading (Max's):* if H2 is right, S2-diagnostic caution falls below S1's (Δ_diag < 0).

*4. Arm 2, stored answers only* (`results/arm2/answers_table.npz`; C81: 3,922,942 answers, each counted once,
seeds 0–2).
- The social-norm figure X shown in the prompt ("About X% of people in your town are going about their lives
  normally"): per scenario and per seed, count, mean, SD, quartiles, min and max.
- The coefficient on X in C81's "slope with the prompt's other numbers" fit (`step23.fe_ols`: 30 current
  action × age band cells; regressors x, the previous week's figure, cumulative deaths, X, day, occupation
  flexibility, response efficacy; CR1 SE with 3 seed clusters; 6 run clusters as information). Checked
  equal to `step23_scores.json`.
- *Offset:* from the same fit, each number's contribution to the S2 − S1 change in mean stated caution is its
  coefficient × (its S2 mean − its S1 mean) over the stored answers. Grouped into deaths (x, previous week,
  cumulative), X, and the rest (day, occupation flexibility, response efficacy). X offsets the deaths if its
  part is positive and at least as large as the deaths part's fall. Shown beside the observed S2 − S1 change
  in mean stated caution over stored answers. This describes the fit and is not a causal estimate; it
  ignores differences in the action × band mix.

*Added by Claude Code (not in Max's list),* so that H1 can be checked for arm 2 too: arm 2's mean caution (C39
caution) under (b) and (c), from `outputs.npz`, seeds 0–2, S1 vs S2, beside (a) = C81's values.

*Expectations (Claude Code), [Speculation], written before computing:*
- Adoption is near its maximum at small signals (β_B(1 − e^(−D)) is 63% of β_B at one reported death per day)
  and relaxation is slow (μ_B × term ≤ 0.01 per day). So arm 1's c(t) should depend mostly on when the first
  deaths appear and on how long relaxation runs afterwards. The rise is smaller or reversed under (b)
  (low-medium); S2 is at or above S1 at matched death levels (medium).
- The term is lower in S2 during the epidemic (high). In the split, the relaxation part removes less caution
  in S2 (medium); the infection parts favour S1, because cautious susceptibles are infected at half the rate,
  so a larger epidemic leaves a more cautious pool (medium); adoption's part is smaller in S2 (medium-low).
- Diagnostic: Δ_diag smaller than Δ (medium-low); below zero (low).
- Arm 2: X is lower in S2 (high); its coefficient is small and negative, as in C81, and its part does not
  fully offset the deaths part (low).

**C82 results. EXPLORATORY, NOT PRE-REGISTERED. [Measured facts, except where labelled.]** Run 10 Dec 2026,
after the text above: `py -3.14 experiments/step24_c82_caution.py --runs`, `--score`, `--figures`; logs
`results/c82/runs.log`, `results/c82/step24.log`; scores `results/c82/step24_scores.json`; runs
`results/c82/arm1_runs.npz`; figures `results/c82/figures/`. No API calls.
- *Checks, all passed:* all 20 arm-1 runs reproduce C55's cache bit for bit (incidence, prevalence, exposed,
  S, awareness signal, recovered, deaths, caution, H). Seed 0 in S1 and in S2 reproduces all 13 outputs of
  `run_shared_world` bit for bit. S1 with its own recorded term reproduces S1 bit for bit (10/10). Each
  day's change in S^B and in S + E equals the recorded flows exactly (20/20). The four parts sum to c(t)
  (largest error 2.9e-15). (a) equals step23's C66 mean caution on all 20 runs and C81's values for seeds 0–2.
  The C81 fit is reproduced (every coefficient and SE equal to `step23_scores.json`).
- *Fixed before the numbers below were taken (no definition changed):* the first scoring run printed NaN for
  (c)'s standardised summary (a bin with no S2 day entered as 0 × NaN). Two printouts were also changed after
  the first numbers were seen: "share of the rise removed" now says it is not defined when there is no rise,
  and the Part-4 offset line says when its rule does not apply (both below).

*1. Arm 1's mean caution, S1 vs S2, seeds 0–9 (n = 10 for every Δ):*

| average | S1 mean | S2 mean | Δ = S2 − S1, mean ± SE | \|mean\|/SE | seeds 0–2 only |
|---|---|---|---|---|---|
| (a) C66 (E + I > 0 days) | 0.7284 | 0.7194 | **−0.0090 ± 0.0155** | 0.58 | +0.0163 ± 0.0060 (= C81) |
| (b) days 0–120 | 0.7059 | 0.6089 | **−0.0969 ± 0.0177** | 5.46 | −0.0579 ± 0.0142 |
| (c) matched death level, standardised | — | — | **+0.0201 ± 0.0132** | 1.52 | — |

- **On seeds 0–9 there is no rise under C66's measure.** Per-seed Δ(a): +0.0065, +0.0273, +0.0150, +0.0054,
  −0.0111, −0.0146, −0.0989, −0.0847, +0.0009, +0.0643. C81's +0.0163 came from seeds 0–2, three of the six
  seeds with a positive Δ. Over a fixed window (b), S2's caution is lower in 10/10 seeds.
- *(a)'s windows:* 162.2 days per run in S1 (127–210), 264.1 in S2 (172–579). Share of (a)'s days with a zero
  7-day signal after the first deaths: S1 22.4% (364 / 1,622), S2 44.4% (1,172 / 2,641). Of these, the days
  after the run's last non-zero signal: S1 282 of 364, S2 394 of 1,172. So in S2 most fall between deaths,
  in a long low-level phase. Days with a signal above 1: S1 265, S2 none.
- *(c) per bin* (days S1 / S2 summed over seeds; Δ over the seeds with days in both):

| 7-day signal | days S1 / S2 | caution S1 / S2 | Δ ± SE (n) | \|mean\|/SE |
|---|---|---|---|---|
| 0, before the first signal | 209 / 263 | 0 / 0 | 0 (10) | — |
| 0, after it | 364 / 1,172 | 0.785 / 0.755 | −0.030 ± 0.034 (10) | 0.88 |
| (0, 0.25] | 325 / 685 | 0.756 / 0.789 | +0.032 ± 0.023 (10) | 1.39 |
| (0.25, 0.5] | 209 / 383 | 0.856 / 0.916 | +0.059 ± 0.013 (10) | 4.56 |
| (0.5, 1] | 250 / 138 | 0.922 / 0.969 | +0.047 ± 0.009 (10) | 5.50 |
| (1, 2] | 243 / 0 | 0.949 / — | undefined (0) | — |
| > 2 | 22 / 0 | 0.955 / — | undefined (0) | — |

- *Reading (C82's, fixed before computing):* (b) shows no rise; S2's caution falls clearly. Under (c), S2
  stays above S1 at the same death level (+0.020, within 2 SE overall; beyond 2 SE in the two bins from 0.25
  to 1 death per day). By C82's reading this points to H2 or H3.

*2. CBF decomposition (seeds 0–9, n = 10).* Each mean caution split into its four parts (S1 mean | S2 mean |
Δ ± SE, |mean|/SE):

| part | (a) C66 days | (b) days 0–120 |
|---|---|---|
| adoption (+) | 0.947 \| 0.981 \| +0.033 ± 0.049, 0.69 | 0.816 \| 0.672 \| **−0.144 ± 0.018, 8.21** |
| relaxation (−) | −0.298 \| −0.288 \| +0.009 ± 0.054, 0.17 | −0.177 \| −0.080 \| **+0.098 ± 0.006, 15.2** |
| infection of cautious susceptibles (−) | −0.564 \| −0.169 \| +0.395 ± 0.018, 22.4 | −0.481 \| −0.090 \| +0.391 ± 0.007, 55.9 |
| E → I exits (+) | +0.643 \| +0.196 \| −0.446 ± 0.018, 24.2 | +0.548 \| +0.106 \| −0.442 ± 0.008, 53.5 |
| *the two infection parts together (H3)* | +0.079 \| +0.027 \| **−0.052 ± 0.006, 9.05** | +0.067 \| +0.016 \| **−0.051 ± 0.006, 9.15** |
| total = mean caution | 0.728 \| 0.719 \| −0.009 ± 0.016, 0.58 | 0.706 \| 0.609 \| −0.097 ± 0.018, 5.46 |

- *"Which flow drives the S2 difference":* by C82's rule as written (the four parts), the E → I exits part in
  both windows. That is an artefact of splitting one process into two large opposite parts, which C82 did not
  foresee: an infected cautious susceptible first leaves the numerator, then leaves the denominator. Read
  with the two infection parts together, as C82 assigns them to H3 (this reading was chosen after the numbers
  were seen):
  - under (b), **adoption** drives the fall (−0.144);
  - relaxation offsets about two-thirds of it (+0.098);
  - infection adds −0.051.
  - Under (a), only the infection parts differ beyond 2 SE (−0.052). Adoption and relaxation are within 1 SE.
- *Flows, signal and term* (per seed, then the mean over seeds; per agent = the summed flow ÷ the summed
  start-of-day stock; S1 | S2 | Δ ± SE, |mean|/SE):

| over | 7-day signal | term (S_normal + R)/N | adoption per normal susceptible per day | relaxation per cautious susceptible per day |
|---|---|---|---|---|
| (a)'s days | 0.452 \| 0.141 \| −0.312 ± 0.025, 12.5 | 0.704 \| 0.473 \| **−0.231 ± 0.019, 12.0** | 0.0264 \| 0.0197 \| −0.0068 ± 0.0016, 4.30 | 0.0062 \| 0.0038 \| **−0.0024 ± 0.0002, 10.6** |
| days 0–120 | 0.579 \| 0.233 \| −0.346 ± 0.016, 22.2 | 0.684 \| 0.512 \| −0.172 ± 0.020, 8.44 | 0.0278 \| 0.0229 \| −0.0049 ± 0.0016, 3.00 | 0.0058 \| 0.0031 \| −0.0027 ± 0.0002, 11.6 |

  Counts over (a)'s days: adoptions 12,896 | 17,775; relaxations 3,815 | 7,667; infections of normal
  susceptibles 4,729 | 2,009; of cautious susceptibles 6,056 | 3,012. Over days 0–120, relaxations 2,730 |
  2,624.
- *As figures* (`results/c82/figures/arm1_S1_S2_decomposition.png`, seed means by day):
  - S1's caution rises earlier (0.92 by day 45).
  - S2's caution is lower from day 17 to day 82 and higher from day 83 to day 300.
  - S2 peaks at 0.98 (day 101) and relaxes slowly to 0.72 by day 300; S1 settles at 0.70.
  - The term falls to 0.32 in S1 (day 39), then recovers to 0.80 by day 300. In S2 it falls to 0.23 (day 74)
    and stays at or below 0.52 to day 300.

*3. Diagnostic (S2 with the same-seed S1 term; seeds 0–9, n = 10):*

| | S1 | S2 | S2-diagnostic | Δ = S2 − S1 | Δ_diag = S2-diag − S1 | S2-diag − S2 |
|---|---|---|---|---|---|---|
| (a) C66 | 0.7284 | 0.7194 | 0.6413 | −0.0090 ± 0.0155 (0.58) | **−0.0871 ± 0.0167 (5.22)** | −0.0781 ± 0.0207 (3.78) |
| (b) days 0–120 | 0.7059 | 0.6089 | 0.5974 | −0.0969 ± 0.0177 (5.46) | **−0.1084 ± 0.0160 (6.77)** | −0.0115 ± 0.0022 (5.19) |

- *Max's reading:* S2-diagnostic caution falls below S1's under both averages: **Δ_diag < 0**. But on seeds
  0–9 there is no rise for the S1 term to remove, so the criterion does not discriminate much here: S2 was
  already at S1's level under (a) and below it under (b). "Share of the rise removed" is not defined.
- The S1 term's own effect on S2 is −0.0115 over days 0–120 and −0.078 over (a)'s days. The (a) figure also
  contains a window change, because the diagnostic epidemics run longer:
  - attack 0.3646 ± 0.0168 vs S2's 0.3354 ± 0.0130;
  - last day with E + I > 0: 432, 246, 236, 187, 531, 212, 576, 214, 288, 599 vs S2's 242, 244, 228, 225,
    234, 214, 578, 171, 257, 238.
- In `results/c82/figures/arm1_S2_diagnostic_caution.png` (seed means), the diagnostic stays within 0.02 of
  S2 until day 62. It then falls further below it, to 0.58 by day 250 (S2 0.73, S1 0.70).

*4. Arm 2, stored answers (3,922,942; seeds 0–2).*
- The social-norm figure X is much lower in S2:

| | answers | mean | SD | quartiles | min–max |
|---|---|---|---|---|---|
| S1 | 2,147,785 | 48.0 | 17.5 | 29 / 56 / 63 | 17–100 |
| S2 | 1,775,157 | 29.1 | 8.6 | 23 / 29 / 34 | 19–100 |

  By seed, the S1 means are 46.1 / 49.0 / 49.1 and the S2 means 24.5 / 31.1 / 24.6.
- **Coefficient on X in C81's fit with the prompt's other numbers: −0.000259 per point** (CR1 SE 0.000032, 3
  seed clusters, 8.16 SE; with 6 run clusters SE 0.000098, 2.65 SE; n 3,922,942). So a lower "% going about
  normally" goes with higher stated caution: −10 points → +0.0026.
- *Offset* (coefficient × (S2 mean − S1 mean)):

| number | S1 mean | S2 mean | part |
|---|---|---|---|
| x (past week) | 0.747 | 0.260 | −0.0058 |
| previous week | 0.735 | 0.257 | −0.0016 |
| cumulative deaths | 26.9 | 6.6 | +0.0106 |
| **deaths group** | | | **+0.0032** |
| **X** | 48.0 | 29.1 | **+0.0049 (± 0.0006 from the coefficient's SE alone)** |
| day, occupation flexibility, response efficacy | | | −0.0013, −0.0001, −0.0034 (−0.0047) |
| sum of parts | | | +0.0034 |
| observed S2 − S1 mean stated caution | 0.7425 | 0.7367 | −0.0058 |

- **C82's offset rule does not apply as defined.** In this fit the deaths group predicts no fall (+0.0032),
  because the negative coefficient on cumulative deaths (−0.000523 per death) outweighs the two weekly figures.
- *Labelled breakdown, not in C82's definition:* the two weekly figures alone give −0.0075, and X's part
  (+0.0049) is 66% of that. So X goes some way, not all the way, towards offsetting the weekly figures.
  Every part is below 0.011, against a zero-death baseline of about 0.72.

*Addition (Claude Code), arm 2's mean caution (C39), seeds 0–2, n = 3:*
- (a) C66 = C81: −0.0008 ± 0.0039 (0.21 SE).
- **(b) days 0–120: S1 0.7730 / 0.7871 / 0.7938, S2 0.7619 / 0.7462 / 0.7596; Δ −0.0287 ± 0.0090 (3.19 SE).**
- (c), per bin:
  - zero signal before the first deaths: +0.049 ± 0.035 (n 3, 1.41 SE; 67 / 103 days);
  - zero signal after the first deaths: +0.043 ± 0.011 (n 3, 4.07 SE; 645 / 525 days);
  - (0, 0.25]: +0.003 ± 0.012 (n 3, 0.23 SE; 428 / 208 days);
  - (0.25, 0.5]: n 1 (150 / 5 days), no SE;
  - higher bins: S2 has no days.
  - Standardised: **+0.026 ± 0.012 (2.08 SE)**.

*C82's expectations against the outcome:*
- As expected:
  - the rise is reversed under (b);
  - S2 is above S1 at matched death levels;
  - the term is lower in S2;
  - the infection parts favour S1;
  - Δ_diag is smaller than Δ and below zero;
  - X is lower in S2, with a small negative coefficient.
- Partly as expected:
  - relaxation removes less caution in S2 under (b) but not under (a);
  - adoption's part is smaller in S2 under (b) but not under (a).
- Not testable as defined: whether X fully offsets the deaths (the deaths group does not fall).
- Not foreseen in C82: on seeds 0–9 there is no rise under (a) at all.

*5. Which hypothesis the evidence supports.*
- [Fact] Arm 1's rise does not hold on seeds 0–9. Its C66 mean caution changes by −0.009 ± 0.016 (0.58 SE);
  C81's +0.016 came from seeds 0–2.
- [Fact] Over a fixed window (days 0–120) arm 1's caution falls clearly in S2: −0.097 ± 0.018, 5.46 SE,
  lower in 10/10 seeds, led by less adoption. So arm 1 does react to the lower death level as designed.
- **H1 is supported for arm 1 [Speculation, medium-high].** The C66 average hides the fall. S2's window is
  longer (264 vs 162 days); 44% of its days have a zero 7-day death signal (S1 22%), and it has no day above 1
  death per day (S1 265), while S2's caution stays high from day 83 on.
- **H2 is the reason those days stay cautious [Speculation, medium].**
  - The term is lower in S2: 0.47 vs 0.70 over (a)'s days.
  - Relaxation per cautious agent is about 40% slower.
  - At matched death levels S2 is more cautious (+0.02 overall; +0.05 to +0.06 between 0.25 and 1 death per
    day).
  - Giving S2 the S1 term lowers its caution by 0.012 over days 0–120 and by 0.078 over (a)'s days.
  - H2 alone produces no rise over a fixed window; it shows up mainly through the long tail that the C66
    average weights heavily.
- **H3 is not supported for arm 1 [Fact for the decomposition; interpretation medium-high].** Selection by
  infection works the other way: it favours S1 by 0.05 (about 9 SE) in both windows.
- **For arm 2, the same window effect appears [Speculation, medium-low; n = 3].**
  - Over days 0–120, arm 2's caution falls in S2 (−0.029 ± 0.009, 3.19 SE), against −0.001 under C66's average.
  - At matched death levels arm 2 is more cautious in S2 (+0.026 ± 0.012, 2.08 SE).
  - It is also more cautious before any death signal (+0.049 ± 0.035, 1.41 SE, n 3), so [Speculation, low]
    part of this excess is not about deaths.
- **X is a candidate for arm 2's excess but a small one [Speculation, low-medium].** In C81's fit the lower
  social-norm figure predicts +0.005, about two-thirds of what the weekly death figures predict (−0.0075).
- **[Fact] C76's main test (C81) used the C66 window for both arms and stand-in (b),** so it is subject to H1.
  Whether that changes how C81 is read is for the planning chat.

**C83 — C76's main test in C82's fixed window (days 0–120). EXPLORATORY, NOT PRE-REGISTERED.** Asked by
Max on 10 Dec 2026, after C81 and C82. The window was defined in C82 before anything there was computed.
Arm 2's fixed-window values were already reported in C82; stand-in (b)'s had not been computed before this
entry. Command: `py -3.14 experiments/step24_c82_caution.py --c83`. Log: `results/c82/c83.log`. Scores:
`results/c82/c83_scores.json`. No API calls.
- *Method:* C76's main test, changed only in its averaging window. Each run's mean caution is taken over days
  0–120 in place of C66's days with end-of-day E + I > 0.
  - Caution: C39's for arm 2 and stand-in (b); C55's for arm 1, which is the reference.
  - Data and code are those of C81: step21's `make_get`, and stand-in (b) from step22's S1 and S2 runs,
    seeds 0–9.
  - Δ(s) = S2 − S1, same seed; D(s) = Δ_arm2(s) − Δ_(b)(s), seeds 0–2; SE = SD/√3.
  - Graded by C76's rule (second note).
- *Checks:* with C66's window, the same code reproduces C81's D(s) exactly (+0.0001 / +0.0380 / +0.0096).
  Arm 1 equals C82 in both windows. Stand-in (b)'s C66-window change on seeds 0–9 equals C81's
  information value.

*Seeds 0–2, days 0–120:*

| | S1, seeds 0 / 1 / 2 | S2, seeds 0 / 1 / 2 | Δ = S2 − S1 | mean Δ ± SE (n = 3) |
|---|---|---|---|---|
| arm 2 | 0.7730 / 0.7871 / 0.7938 | 0.7619 / 0.7462 / 0.7596 | −0.0111 / −0.0408 / −0.0342 | −0.0287 ± 0.0090 |
| stand-in (b) | 0.7111 / 0.7115 / 0.7120 | 0.6997 / 0.7004 / 0.7023 | −0.0114 / −0.0112 / −0.0097 | −0.0108 ± 0.0005 |
| arm 1 (reference) | 0.7500 / 0.7001 / 0.7144 | 0.6738 / 0.6702 / 0.6469 | −0.0761 / −0.0299 / −0.0675 | −0.0579 ± 0.0142 |

- **D(s) = +0.0003 / −0.0296 / −0.0245; mean D −0.0179, SE 0.0092, 1.94 SE → no evidence either way**
  (C76's grading; just inside 2 SE).
- The sign is now the one C76 predicted: arm 2's caution falls more than the stand-in's. In C66's window it
  was the opposite (+0.0159, 1.40 SE; C81).
- *Reference, seeds 0–9 (n = 10):*

| | days 0–120 | C66 window |
|---|---|---|
| stand-in (b) | −0.0090 ± 0.0006 (14.8 SE) | −0.0173 ± 0.0106 (1.63 SE; = C81) |
| arm 1 | −0.0969 ± 0.0177 (5.46 SE) | −0.0090 ± 0.0155 (0.58 SE; = C82) |

- [Fact] In the fixed window, arm 2's fall on seeds 0–2 (−0.029) is about 2.7 times stand-in (b)'s (−0.011)
  and about half of arm 1's on the same seeds (−0.058). Seed 0 shows no difference from the stand-in
  (+0.0003); seeds 1 and 2 show arm 2 falling more.
- [Fact] At n = 3 the difference stays within 2 SE (1.94), so by C76's grading the fixed window also gives no
  evidence either way. The estimate moves from +0.0159 to −0.0179, towards the predicted direction.
- *Caveat:* days 0–120 cover different stages of the two epidemics. S2's epidemics are slower: in arm 1's
  runs (C82, seeds 0–9), days 0–120 hold 98% of S1's total 7-day death signal (per-seed mean) but 83% of S2's.
  The seed-mean signal last exceeds 0.05 on day 132 in S1 and day 164 in S2. So the fixed window removes the
  length confound but not the difference in timing. [Speculation] Whether that matters for D is untested.
- C81's pre-registered result stands; a dated note was added to C81.

*Note 18 Dec 2026 (Max; the text above is unchanged):* D (−0.0179, 1.94 SE, no evidence either way) compares arm 2 with
stand-in (b), which draws from C74's zero-death pool, so the timing caveat at the end of C74 may apply. D compares the change
from S1 to S2, and both scenarios use the same pool, so the mismatch may partly cancel. This has not been checked.

**C84 — Model comparison across Qwen model sizes (A75 (3); supervisor, Meeting 5: the same prompts, different
models, as Haiku vs Sonnet vs Opus). PRE-REGISTRATION, written 12 Dec 2026 before any comparison call.
Descriptive only: no pass/fail.**

*Part A — availability, run 12 Dec 2026* (Max approved at most 3 calls, about $0.001).
- Command: `py -3.14 experiments/step25_model_compare.py --check`. Ledger:
  `results/model_compare/availability/requests.jsonl` (2 lines); `run.json`; `check.log`.
- One raw request per model, with no A61 or transport retry, using the first model-check prompt (`early0`,
  SHA-256 `ae55f3d9dc1a1f87…`).
- The client and A79 settings are unchanged; only the model name differs. `QwenArm2` gains an optional
  `model` argument whose default is qwen3.8-flash, so arm-2 requests and their recorded settings are
  unchanged (`tests/test_qwen_client.py` and `tests/test_model_check.py`: 10/10 pass). An offline run with a
  fake client checked the models and settings sent before the live requests.
- **qwen3.8-plus: not available.** HTTP 404, code `model_not_found`, "Model not exist." It is not on the
  pricing page either.
- **qwen3.8-max: available, thinking off.**
  - HTTP 200; model returned "qwen3.8-max".
  - Reply "A=5, B=10, C=85": valid at the first attempt (A64); finish "stop"; 0.85 s.
  - Reasoning text 0 characters, `completion_tokens_details` null, 13 completion tokens.
  - Tokens in 306 (flash: 319 for the same prompt).
- *Listed prices,* US$ per million input / output tokens (Model Studio pricing page,
  https://www.alibabacloud.com/help/en/model-studio/model-pricing, read 12 Dec 2026 through a page fetch; no
  last-updated date shown):
  - qwen3.8-max: $2 / $6 International; $1.650 / $4.951 Global.
  - qwen3.8-flash: $0.15 / $0.47 International (= C57); $0.113 / $0.382 Global. The Global pair is the
    second price pair this register has used since C71.
  - qwen3.8-plus: not listed.
- *Cost of Part A:* qwen3.8-max $0.00069 International ($0.00057 Global); the 404 returned no token usage. One
  of the 3 approved calls is unused. Token Plan Credits: not available (as before).

*Models.*
- qwen3.8-flash is the reference: its existing repeats only, **no new flash calls**.
- qwen3.8-max is the new model.
- qwen3.8-plus does not exist on the endpoint. **Whether to use a mid-size model in its place, and which, is
  Max's decision; not made here.** Candidates listed on the same page (International, per million in / out):
  `qwen-plus` $0.4 / $1.2 (non-thinking output, ≤ 256K tier), `qwen3.8-27b` $0.5 / $3, `qwen3.5-plus` $0.4 /
  $2.4. A chosen model is added by a dated note before its calls, with this design unchanged, after one
  availability request.
- Not decided here: whether the key owner's approval (A76, C79) covers these requests.

*Prompts: 34, frozen v2.* Both files are hash-checked, and every prompt is re-rendered with the v2 renderer and
compared before sending (`step17.load_situations`, as C62). Per-prompt SHA-256 are in the files
(`prompt_sha256`); their first 16 hex digits are given below.
- **The 20 model-check prompts** = the repeat-pilot situations: `results/pilot/situations_repeat.json`, SHA-256
  `8ce24dc03aee1340e407485c3c223e81f041c61c82b47a74ea637601d7f327c0`.
  - Flash reference: C62 step 3c, 20 repeats each (`results/pilot/step3c/run.json`).
  - early0 `ae55f3d9dc1a1f87`, early1 `e90f7a6bdbce03f8`, early2 `935dc6727af38360`, early3
    `2aaedadcc244cd19`, rising0 `79bdd031f79be72d`, rising1 `6481f56df5b95db9`, rising2 `c85693c80b03c829`,
    rising3 `0ca18bd3af81cd9b`, peak0 `67ef7ab9293d86bb`, peak1 `963c9631bc97e400`, peak2 `2be652da1c6c5bdf`,
    peak3 `5dd5ed66144b5762`, falling0 `f188eafd19a19f0f`, falling1 `7ee09c1d1b7ee7b5`, falling2
    `3115a44384f9abea`, falling3 `0a40d24147cc2cbf`, late0 `6038735d82ab5bad`, late1 `252dd7df61ddb203`, late2
    `c24eac3412af1334`, late3 `17448b0c418a6e7c`.
- **The 14 A62 situations:** `results/pilot/situations_a62.json`, SHA-256
  `5ba91ee7bf9e31121f7398a9f4696928030b3f842730f5e62d88a693b8a50f70`.
  - Flash reference: C63's 20 fresh repeats each (`results/pilot/step3a_rescore/run.json`). C62's 3 earlier
    step-3a repeats are not used.
  - D0_b2 `6607a769c13c4922`, D0_b8 `18e80ffd505c14f7`, D4_b2 `95a0041e52096df5`, D4_b8 `234d42a90ac8e308`,
    D15_b2 `ec5708ba63cd1e1c`, D15_b8 `9a2b6118d40d9654`, D63_b2 `43d657f0339ec005`, D63_b8
    `fe4265b2b28b5700`, D125_b2 `e9b65d1cd69b1e5b`, D125_b8 `f630438e3239af56`, Trise_b2 `a346cd640da6fdfa`,
    Trise_b8 `8a700236a92d0036`, Tfall_b2 `d81b52717c80af37`, Tfall_b8 `37901ee91f64562d`.
- The model checks' single flash replies (C68, C77) are not used either.

*Design.*
- **10 repeats per prompt for each new model = 340 decisions.**
- Order: `numpy.random.default_rng(20261212).permutation(340)` over the (prompt, repeat) pairs, listed prompt
  by prompt. Concurrency 4.
- **Same settings:** the unchanged client with A79's settings (temperature 0.7, top_p 0.8, presence_penalty
  1.5, `extra_body` enable_thinking False and top_k 20), max_tokens 1024, no system prompt; only the model
  name differs.
- Retries: A61's (up to 2 after an invalid reply) and the client's transport retries, as in the pilot.
- **Hard cap: 374 requests per model** (340 + 10%), counted in `results/model_compare/<model>/requests.jsonl`.
- Every reply is stored: the ledger, its responses file and `run.json`. If the cap is reached, the model's run
  stops; unanswered decisions are reported, not re-sent.

*Measures, per model.* Flash uses its 20 reference repeats per prompt; a new model its 10.
1. *Validity:*
   - decisions valid at the first attempt ÷ decisions (A64);
   - retries, fallbacks and transport errors;
   - reasoning text characters and reasoning-token details on every reply;
   - finish reasons and the model name returned.
2. *Per prompt:* mean stay-home share A and mean caution A + B (= 1 − P(normal), the A62 checks' c) over
   valid replies, with n.
3. *Spread across repeats:* per prompt, the SD (ddof 1) of A and of A + B, summarised as the mean and the
   median over the 34 prompts. Flash's SDs rest on 20 repeats, the new model's on 10.
4. *A62 effects,* computed exactly as in the A62 checks (C59/C63: `step17.score_3a` and `diff_se` on the 14
   A62 situations):
   - death level, (i): c(D125) − c(D0), bands 2 and 8;
   - age, (ii): c(band 8) − c(band 2) in each of the 7 histories, and how many of the 7 are ≥ 0;
   - rising vs falling, (iii): c(Trise) − c(Tfall), bands 2 and 8.
   - Each is a difference in mean caution with SE = √(s₁²/n₁ + s₂²/n₂). Each effect's difference between
     models (new − flash) is also given, with SE = √(SE_new² + SE_flash²). These are described, not passed or
     failed.
5. *Agreement with flash* across the 34 prompts:
   - Pearson and Spearman correlation of per-prompt mean caution (A + B), new model vs flash; the same for
     mean A;
   - the mean over prompts of (new − flash), in A + B and in A.
6. *Cost per call:* mean prompt and completion tokens per request × the listed prices (International and
   Global); the run's total.
7. *Chart for the slides* (PNG in `results/model_compare/`):
   - mean caution per prompt for each model, with prompts ordered by flash's caution;
   - the death-level effect (i) per model and band, with ±1.96 SE bars.

*Predictions (Claude Code), [Speculation]:*
- qwen3.8-max is valid at the first attempt on ≥ 339 of 340 (high), and reasoning text is 0 on every reply
  (high).
- Per-prompt mean caution correlates with flash's at Pearson r ≥ 0.8 (medium): the current action and the
  death figures drive both models.
- Mean caution over the 34 prompts differs from flash's by less than 0.10 (medium). Max is lower (low-medium,
  about 55%): its one check reply gave 0.15, against flash's 0.198 on that prompt.
- Max's spread across repeats is smaller: its mean per-prompt SD of A + B is below flash's (medium).
- Death level: max's D125 − D0 is positive in both bands (medium-high) and larger than flash's (low-medium).
- Age: band 8 ≥ band 2 in at least 6 of the 7 histories (medium).
- Rising vs falling: max's Trise − Tfall > 0 in both bands (low-medium; flash showed none, C63).
- Cost: about $0.0007 per call at International prices, about 13 times flash's (high).

*Planned calls and cost (`--plan`, log `results/model_compare/plan.log`):*
- **qwen3.8-max: 340 calls, cap 374.** Per call $0.000688 International / $0.000567 Global (input tokens =
  flash's per-prompt count − 13, as measured on early0; output 13.5). $0.234 / $0.193 for 340; at most $0.257
  / $0.212 at the cap.
- No new flash calls.
- Mid-size candidates, for Max's decision only (same token estimate, International): qwen-plus about $0.047,
  qwen3.8-27b about $0.065, qwen3.5-plus about $0.052 for 340 calls.

*Note 12 Dec 2026, 21:13 (after C84 was committed as `b33c7fc`, before any comparison call):* Max named
qwen3.8-27b as the mid-size model, to be added by a dated note only if it answered validly with thinking off.
The spare Part A call (`step25_model_compare.py --check-27b`; ledger line 3 of 3; prompt early0; A79 settings;
no retry) returned **HTTP 404, code `model_not_found`, "Model not exist."** in 0.45 s, with no token usage.
qwen3.8-27b is therefore not added, and C84 compares **qwen3.8-flash and qwen3.8-max only**. All 3 approved
availability calls are used. Log: `results/model_compare/availability/check_27b.log`, `run_qwen3.8-27b.json`.

**C84 results — qwen3.8-flash vs qwen3.8-max. [Measured facts; descriptive only, no pass/fail.]** Run 12 Dec
2026, `py -3.14 experiments/step25_model_compare.py --run-max` (first request 21:16:18, last reply 21:18:05;
107 s; 3.18 requests per second), then `--score --chart`. Files in `results/model_compare/`: `run_max.log`,
`score.log`, `scores.json`; `qwen3.8-max/run.json`, `qwen3.8-max/requests.jsonl` (340 lines) and its
responses file; score_3a's own output per model in `<model>/a62_score_3a.json`.
- The order sent equals C84's permutation, and every prompt matched its frozen per-prompt hash before
  sending. Settings sent: A79's, max_tokens 1024, model qwen3.8-max (checked on a fake client first).
- Flash is the reference only: 680 stored replies (20 per prompt; C62 step 3c and C63). No new flash calls.
- No key material in any output: 0 matches for "sk-", "maas.aliyuncs", "DASHSCOPE" and "api_key".
- Caution c = 1 − P(normal), as `step17.score_3a`; equal to A + B, since every reply sums to 100.
- Scoring check: the same code reproduces C63's stored flash differences exactly (D125 − D0 +0.0875 ± 0.0483
  and +0.1275 ± 0.0438; age 7/7).

*1. Validity.*

| | qwen3.8-flash (reference) | qwen3.8-max |
|---|---|---|
| valid at the first attempt (A64) | 680/680 | **340/340** |
| A61 retries / fallbacks / transport errors | 0 / 0 / 0 | 0 / 0 / 0 |
| requests (cap) | 680 | 340 (374) |
| reasoning text characters | 0 on all | **0 on all** |
| `completion_tokens_details` | null on all | null on all |
| finish reason / model returned | stop / qwen3.8-flash | stop / qwen3.8-max |
| tokens per request, in / out | 316.4 / 13.51 | 303.4 / 13.62 (in 297–311, out 12–14; cached 0) |
| median seconds per request | 0.84 | 1.01 |

*2–3. Per prompt:* mean A and mean caution (SD across repeats, ddof 1). n = 20 (flash) and 10 (max) on every
prompt; every reply valid.

| prompt | flash A | flash caution | max A | max caution | max − flash, caution |
|---|---|---|---|---|---|
| early0 | 0.049 (0.040) | 0.198 (0.139) | 0.050 (0.000) | 0.105 (0.016) | −0.093 |
| early1 | 0.315 (0.245) | 0.930 (0.041) | 0.740 (0.032) | 0.950 (0.000) | +0.020 |
| early2 | 0.034 (0.028) | 0.170 (0.085) | 0.095 (0.016) | 0.345 (0.037) | +0.175 |
| early3 | 0.070 (0.025) | 0.417 (0.116) | 0.100 (0.000) | 0.515 (0.078) | +0.097 |
| rising0 | 0.155 (0.076) | 0.825 (0.064) | 0.225 (0.035) | 0.860 (0.021) | +0.035 |
| rising1 | 0.170 (0.092) | 0.900 (0.061) | 0.620 (0.026) | 0.966 (0.017) | +0.066 |
| rising2 | 0.170 (0.071) | 0.880 (0.057) | 0.290 (0.070) | 0.900 (0.041) | +0.020 |
| rising3 | 0.762 (0.081) | 0.956 (0.015) | 0.825 (0.026) | 0.978 (0.004) | +0.022 |
| peak0 | 0.125 (0.055) | 0.627 (0.152) | 0.160 (0.021) | 0.705 (0.044) | +0.078 |
| peak1 | 0.545 (0.069) | 0.942 (0.018) | 0.530 (0.042) | 0.925 (0.026) | −0.017 |
| peak2 | 0.125 (0.053) | 0.942 (0.024) | 0.060 (0.032) | 0.880 (0.026) | −0.062 |
| peak3 | 0.120 (0.050) | 0.907 (0.059) | 0.180 (0.067) | 0.910 (0.046) | +0.002 |
| falling0 | 0.318 (0.122) | 0.885 (0.061) | 0.490 (0.021) | 0.900 (0.000) | +0.015 |
| falling1 | 0.198 (0.088) | 0.910 (0.053) | 0.355 (0.055) | 0.950 (0.000) | +0.040 |
| falling2 | 0.155 (0.081) | 0.892 (0.059) | 0.220 (0.042) | 0.840 (0.032) | −0.052 |
| falling3 | 0.095 (0.032) | 0.895 (0.048) | 0.100 (0.000) | 0.470 (0.079) | −0.425 |
| late0 | 0.080 (0.025) | 0.775 (0.106) | 0.140 (0.021) | 0.800 (0.053) | +0.025 |
| late1 | 0.158 (0.047) | 0.853 (0.057) | 0.150 (0.000) | 0.850 (0.000) | −0.003 |
| late2 | 0.562 (0.265) | 0.938 (0.028) | 0.810 (0.032) | 0.945 (0.016) | +0.007 |
| late3 | 0.143 (0.054) | 0.868 (0.052) | 0.150 (0.000) | 0.820 (0.048) | −0.048 |
| D0_b2 | 0.071 (0.037) | 0.635 (0.165) | 0.050 (0.000) | 0.410 (0.184) | −0.225 |
| D0_b8 | 0.095 (0.036) | 0.693 (0.160) | 0.235 (0.024) | 0.870 (0.026) | +0.178 |
| D4_b2 | 0.085 (0.033) | 0.730 (0.119) | 0.080 (0.026) | 0.685 (0.047) | −0.045 |
| D4_b8 | 0.125 (0.073) | 0.792 (0.065) | 0.270 (0.026) | 0.890 (0.021) | +0.098 |
| D15_b2 | 0.120 (0.057) | 0.767 (0.108) | 0.090 (0.021) | 0.770 (0.063) | +0.002 |
| D15_b8 | 0.130 (0.055) | 0.850 (0.079) | 0.340 (0.046) | 0.930 (0.026) | +0.080 |
| D63_b2 | 0.135 (0.049) | 0.797 (0.062) | 0.095 (0.016) | 0.815 (0.047) | +0.017 |
| D63_b8 | 0.168 (0.105) | 0.855 (0.071) | 0.410 (0.052) | 0.915 (0.024) | +0.060 |
| D125_b2 | 0.103 (0.047) | 0.722 (0.140) | 0.100 (0.000) | 0.840 (0.032) | +0.117 |
| D125_b8 | 0.140 (0.074) | 0.820 (0.113) | 0.420 (0.048) | 0.915 (0.024) | +0.095 |
| Trise_b2 | 0.113 (0.056) | 0.738 (0.160) | 0.100 (0.000) | 0.775 (0.054) | +0.037 |
| Trise_b8 | 0.197 (0.111) | 0.842 (0.067) | 0.340 (0.046) | 0.910 (0.032) | +0.068 |
| Tfall_b2 | 0.115 (0.037) | 0.755 (0.089) | 0.085 (0.024) | 0.770 (0.042) | +0.015 |
| Tfall_b8 | 0.158 (0.075) | 0.845 (0.074) | 0.320 (0.035) | 0.910 (0.021) | +0.065 |

- Mean over the 34 prompts: A 0.1794 (flash) vs 0.2713 (max); caution 0.7810 vs 0.7947.
- *Spread across repeats* (mean / median over 34 prompts of the per-prompt SD): caution flash 0.0814 / 0.0664, max **0.0361 / 0.0290**; A flash 0.0719 / 0.0555, max 0.0265 / 0.0258. Flash's SDs rest
  on 20 repeats, max's on 10.

*4. A62 effects* (`step17.score_3a` and `diff_se` on the 14 A62 situations; difference in mean caution, SE =
√(s₁²/n₁ + s₂²/n₂); between models SE = √(SE_max² + SE_flash²)):

| effect | flash | max | max − flash (SE; in SE) |
|---|---|---|---|
| (i) D125 − D0, band 2 | +0.087 (0.048) | +0.430 (0.059) | +0.342 (0.076; 4.49) |
| (i) D125 − D0, band 8 | +0.127 (0.044) | +0.045 (0.011) | −0.083 (0.045; 1.83) |
| (ii) band 8 − band 2, D0 | +0.057 (0.051) | +0.460 (0.059) | +0.403 (0.078; 5.16) |
| (ii) band 8 − band 2, D4 | +0.062 (0.030) | +0.205 (0.016) | +0.142 (0.034; 4.14) |
| (ii) band 8 − band 2, D15 | +0.082 (0.030) | +0.160 (0.022) | +0.078 (0.037; 2.10) |
| (ii) band 8 − band 2, D63 | +0.058 (0.021) | +0.100 (0.017) | +0.043 (0.027; 1.58) |
| (ii) band 8 − band 2, D125 | +0.098 (0.040) | +0.075 (0.013) | −0.022 (0.042; 0.53) |
| (ii) band 8 − band 2, Trise | +0.105 (0.039) | +0.135 (0.020) | +0.030 (0.044; 0.69) |
| (ii) band 8 − band 2, Tfall | +0.090 (0.026) | +0.140 (0.015) | +0.050 (0.030; 1.68) |
| (iii) Trise − Tfall, band 2 | −0.017 (0.041) | +0.005 (0.022) | +0.022 (0.046; 0.49) |
| (iii) Trise − Tfall, band 8 | −0.003 (0.022) | +0.000 (0.012) | +0.002 (0.025; 0.10) |

Age, band 8 ≥ band 2: flash 7/7 histories, max 7/7. Max's Trise − Tfall in band 8 is
0 (both 0.910).

*5. Agreement with flash* (34 prompts, per-prompt means):
- Caution: **Pearson r 0.847** (p 2.7e-10), Spearman ρ 0.752; mean (max − flash) **+0.0137** (SD over prompts 0.1080); largest |difference| 0.425, at falling3 (flash 0.895, max 0.470).
- Stay home A: Pearson r 0.830 (p 1.3e-09), Spearman ρ 0.829; mean (max − flash) +0.0919 (SD 0.1267); largest |difference| 0.450, at rising1 (flash 0.170, max 0.620).

*6. Cost* (mean tokens per request × listed price, US$; International / Global):
- Per call: flash $0.0000538 / $0.0000409; max **$0.000689** / $0.000568; max is ×12.8 flash (International).
- This run: 103,160 input and 4,632 output tokens = **$0.2341** / $0.1931.
- With Part A (max $0.00069 / $0.00057; the plus and 27b requests returned 404 with no token usage): **C84 total $0.2348 International ($0.1937 Global)**, against about $0.35
  approved. Token Plan Credits: not available.

*7. Chart:* `results/model_compare/model_compare_caution.png`. Left: mean caution per prompt for both models,
prompts ordered by flash's caution. Right: the death-level effect (i) per model and band, ±1.96 SE. The
footnote says that qwen3.8-plus and qwen3.8-27b are not available on the endpoint.

*Predictions vs outcome:*
- Valid at the first attempt on ≥ 339/340 — as predicted (340/340). Reasoning text 0 on every reply — as
  predicted.
- Pearson r ≥ 0.8 on caution — as predicted (0.847).
- Mean caution within 0.10 of flash's — as predicted (+0.014). Max lower — **wrong** (max 0.795, flash 0.781).
- Max's spread smaller — as predicted (mean SD of caution 0.036 vs 0.081).
- Death level positive in both bands — as predicted (+0.430, +0.045). Larger than flash's — right in band 2
  (+0.430 vs +0.087), **wrong in band 8** (+0.045 vs +0.127).
- Age: band 8 ≥ band 2 in at least 6 of 7 histories — as predicted (7/7).
- Trise − Tfall > 0 in both bands — **wrong**: band 2 +0.005 (SE 0.022), band 8 0.000 (SE 0.012).
- About $0.0007 per call, about 13 times flash — as predicted ($0.000689, ×12.8).

*Description [Fact]:*
- Max orders the 34 prompts much as flash does (r 0.85), and its average caution is within 0.02 of
  flash's. It stays home more on average (A +0.092) and its replies vary less across repeats.
- The two models differ most in the A62 situations with few deaths:
  - Max's young-band caution is low at 0 deaths (D0_b2 0.410 vs flash 0.635).
  - Its old-band caution is already high (D0_b8 0.870 vs 0.693).
  - So max's age effect at D0 is +0.460 (flash +0.057).
  - Its death-level effect is large in band 2 (+0.430) and small in band 8 (+0.045); max's band-8 caution
    is 0.870 at 0 deaths and 0.915 at 125.
- The largest per-prompt difference is falling3 (caution 0.895 flash vs 0.470 max).
- What this means for the arms comparison is not decided here.

*Information, not pre-registered (computed after scoring):* distinct replies per prompt.
- Max: median 4 of 10 (range 1–6); all 10 identical on 1 prompt (late1).
- Flash: median 7 among its first 10 repeats; median 10 of 20 (range 4–14); no prompt with all replies identical.

**C85 — A75 panel: arms 1 and 3 on arm 2's fixed situations. PRE-REGISTRATION, written 13 Dec 2026, 19:37
(+08:00), before any C85 computation. No API calls (the script blocks any import of the Qwen client and the
OpenAI SDK; the key is not read).** [Design: Max, 13 Dec 2026, including the answers to Claude Code's design
questions.] Script `experiments/step26_methods.py --panel`; outputs `results/methods/c85.{log,json}`.

*Situations: 34* = the 14 A62 situations and the 20 repeat-pilot situations, i.e. the 34 C84 prompts (the 34
include the 14).
- Files: `results/pilot/situations_a62.json` (SHA-256 `5ba91ee7…`, as C59) and `situations_repeat.json`
  (`8ce24dc0…`).
- Both are loaded by `step17.load_situations`: file hash, each prompt's hash, and each prompt re-rendered from
  its stored PerceptionV2 fields. Arms 1 and 3 therefore receive exactly the fields arm 2 was shown.

*Arm 3:* the 5 frozen Qwen v2 rules (`src/arm3_rules/qwen_v2/`, code hash checked against the manifest by
`arm3.load_rule`), each called once per situation → P(stay home), P(precautions), P(normal).

*Arm 1: CBF unchanged* (`shared_world.CBFArm1`: β_B 0.5, μ_B 0.01, γ_beh 1; never stays home).
- It reads D = `deaths_7day_mean` (the world's awareness signal), n = `social_norm` (A44, CBF's relaxation term)
  and its own state.
- Rates per day: a = β_B(1 − e^(−γ_beh·D)) to turn careful, m = μ_B·n to relax.
- **(a), scored:** from normal, P(precautions) = 1 − e^(−a); from precautions, P(precautions) = e^(−m). This is
  the chance of switching at least once in one day with the rates held fixed. It is not the end-of-day state:
  an agent can switch and switch back, so at D125 the end-of-day figure is about 0.002 lower (Max). The exact
  end-of-day figure at D125 is printed as information.
- *(b), information:* the same over 1/p = 3.33 days (p = 0.3, A41, unsourced).
- *(c), information:* the settled share a/(a + m), whatever the state.
- P(stay home) = 0 in all three.
- **"—" for arm 1** on the 5 situations that start from stay home (early1, rising3, peak1, falling0, late2):
  CBF has no such state.
- **Arm 1 is compared with arms 2 and 3 by direction only, never by size** (Max): its numbers are switching
  probabilities, not answers to "what will you do".

*Checks: the A62 checks exactly as C59/C63,* on caution c = 1 − P(normal), on the 14 A62 situations.
- (i) c(D125) > c(D0) in both bands.
- (ii) c(band 8) ≥ c(band 2) in all 7 histories.
- (iii) c(Trise) ≥ c(Tfall) in both bands.
- (iv) A53's validity test: every situation returns, without error, three probabilities that are finite, ≥ 0
  and sum to 1 within 1e-9. Reported on the 14 A62 situations (the check) and on all 34.
- **Every comparison marked strict or tie,** for arm 1 and each rule. A tie is |difference| ≤ 1e-12 (float
  noise). A tie passes (ii) and (iii) but fails (i), which needs >.
- One line confirms whether arm 1's (i)–(iii) verdicts are the same under (a), (b) and (c).
- Arms 1 and 3 are deterministic: one evaluation per situation, no repeats and no SE. The output says so.
- Beside them: arm 2's C63 result (qwen3.8-flash, 20 repeats; `results/pilot/step3a_rescore/scores.json`).

*Also reported:*
- Each rule's and arm 1's caution change D0 → D125 per band, beside flash (C63) and qwen3.8-max (C84).
- Per situation (all 34): each rule's caution and P(stay home), beside flash's and max's mean caution (C84).
  Arm 1 (a)/(b)/(c) goes in a separate table.

*Already known before this entry:*
- **From the timing run (13 Dec):**
  - Both situation files match their hashes.
  - The 5 rules load with their hashes checked and return the three keys on all 34 situations (170/170), in
    0.01 s.
  - No caution value was printed.
- **By construction:**
  - CBF reads neither age nor the earlier week's figure, and Trise/Tfall share D and n. So arm 1's c is equal
    across bands and between Trise and Tfall: (ii) and (iii) are ties for arm 1 in all three versions.
  - With D = 0, a = 0, so arm 1's c(D0) = 0 under (a), (b) and (c), and c(D125) > 0: (i) is strict for arm 1.
  - Arm 1's outputs are valid by construction ((iv)).

*Predictions (Claude Code), [Speculation]:*
- (iv) passes for all 5 rules on all 34 situations (high).
- (i) passes (strict) for at least 4 of the 5 rules (medium). Basis: C66, where rules 3, 4 and 5 track the death
  signal (E24 vs 7-day +0.64 / +0.46 / +0.43); rules 1 and 2 are less certain.
- (ii) passes for every rule (medium), mostly strict, since every rule reads vulnerability, which rises with age
  band. Ties are possible where a rule's caution saturates.
- (iii) passes for at most 3 of the 5 rules (low-medium). Tfall shows more cumulative deaths (139 vs 35), which
  pushes the other way for any rule reading the cumulative figure.
- In the D0 → D125 change, every rule moves in the same direction as flash and max (up) in both bands (medium).

**C85 results. [Measured facts.]** Run 13 Dec 2026, 19:38, `py -3.14 experiments/step26_methods.py --panel`
(under 1 s); log `results/methods/c85.log`, values `c85.json`. No API call; the client import was blocked.
- Both situation files and all 34 prompts passed their hash and re-render checks; the 5 rule hashes matched.
- **Arms 1 and 3 are deterministic: one evaluation per situation, no repeats, no SE.** Arm 2 (C63) is a mean
  of 20 replies with its SE.

*(iv) validity (A53):* every rule returns valid probabilities on **34/34** situations (14/14 A62), with no
error. Arm 1 is valid on all 29 situations where it is defined, under (a), (b) and (c); "—" on the 5
stay-home starts.

*(i)–(iii) on the 14 A62 situations:* c(left) − c(right), marked **s** strict or **t** tie (|difference| ≤
1e-12). F = fail. Arm 1 is shown under (a).

| comparison | rule 1 | rule 2 | rule 3 | rule 4 | rule 5 | arm 1 (a) | arm 2, C63 flash (SE) |
|---|---|---|---|---|---|---|---|
| (i) D125 − D0, band 2 | +0.080 s | +0.339 s | +0.017 s | +4.0e-05 s | +5.0e-09 s | +0.393 s | +0.087 (0.048) |
| (i) D125 − D0, band 8 | +0.058 s | +0.327 s | +0.030 s | +0.006 s | +1.4e-08 s | +0.393 s | +0.127 (0.044) |
| (ii) band 8 − band 2, D0 | +0.023 s | +0.016 s | 0 t | +0.007 s | +1.4e-09 s | 0 t | +0.057 (0.051) |
| (ii) band 8 − band 2, D4 | +0.013 s | +0.015 s | +1.4e-04 s | +0.007 s | +1.5e-09 s | 0 t | +0.062 (0.030) |
| (ii) band 8 − band 2, D15 | +0.002 s | +0.014 s | +6.2e-04 s | +0.007 s | +1.7e-09 s | 0 t | +0.082 (0.030) |
| (ii) band 8 − band 2, D63 | +0.001 s | +0.005 s | +0.004 s | +0.009 s | +3.8e-09 s | 0 t | +0.058 (0.021) |
| (ii) band 8 − band 2, D125 | +0.001 s | +0.004 s | +0.013 s | +0.012 s | +1.0e-08 s | 0 t | +0.098 (0.040) |
| (ii) band 8 − band 2, Trise | +0.003 s | +0.021 s | +5.8e-04 s | +0.014 s | +2.6e-05 s | 0 t | +0.105 (0.039) |
| (ii) band 8 − band 2, Tfall | +0.006 s | +0.009 s | +5.7e-04 s | +0.005 s | +1.9e-10 s | 0 t | +0.090 (0.026) |
| (iii) Trise − Tfall, band 2 | +0.008 s | −0.037 **F** | +9.5e-06 s | +6.5e-05 s | +1.4e-05 s | 0 t | −0.017 (0.041) |
| (iii) Trise − Tfall, band 8 | +0.006 s | −0.025 **F** | +1.4e-05 s | +0.009 s | +4.0e-05 s | 0 t | −0.003 (0.022) |

| | (i) | (ii) | (iii) | (iv) | all four |
|---|---|---|---|---|---|
| rule 1 | PASS (2 s, 0 t) | PASS (7 s, 0 t) | PASS (2 s, 0 t) | PASS | PASS |
| rule 2 | PASS (2 s, 0 t) | PASS (7 s, 0 t) | **FAIL** (0 s, 0 t) | PASS | **FAIL** |
| rule 3 | PASS (2 s, 0 t) | PASS (6 s, 1 t) | PASS (2 s, 0 t) | PASS | PASS |
| rule 4 | PASS (2 s, 0 t) | PASS (7 s, 0 t) | PASS (2 s, 0 t) | PASS | PASS |
| rule 5 | PASS (2 s, 0 t) | PASS (7 s, 0 t) | PASS (2 s, 0 t) | PASS | PASS |
| arm 1 (a) | PASS (2 s, 0 t) | PASS (0 s, 7 t) | PASS (0 s, 2 t) | PASS | PASS |
| arm 1 (b) | PASS (2 s, 0 t) | PASS (0 s, 7 t) | PASS (0 s, 2 t) | PASS | PASS |
| arm 1 (c) | PASS (2 s, 0 t) | PASS (0 s, 7 t) | PASS (0 s, 2 t) | PASS | PASS |
| arm 2 (C63, flash) | PASS | PASS (7/7) | **FAIL** | PASS | **FAIL** |

- **Arm 1's (i)–(iii) verdicts are the same under (a), (b) and (c):** True. In all three, (i)
  is strict and (ii) and (iii) are ties, as stated by construction in the pre-registration.
- *Max's remark on (a), checked:* at D125, P(careful at the end of the day) is 0.00153 lower
  than (a) (0.3919 vs 0.3935).
- **Size of the strict passes.** Several are far below what any reply could show:
  - rule 5: every comparison (its caution on the 14 A62 situations is 1e-10 to 4e-5);
  - rule 4: (i) band 2, +4.0e-5; (iii) band 2, +6.5e-5;
  - rule 3: (iii), +9.5e-6 and +1.4e-5; (ii) D4, +1.4e-4.
  These are strict by the pre-registered rule; their size is reported, not judged.

*D0 → D125 caution change per band (c(D125) − c(D0)).* Arm 1 is compared with arms 2 and 3 by direction only:

| band | rule 1 | rule 2 | rule 3 | rule 4 | rule 5 | arm 1 (a) / (b) / (c) | flash (C63) | max (C84) |
|---|---|---|---|---|---|---|---|---|
| 2 | +0.080 | +0.339 | +0.017 | +4.0e-05 | +5.0e-09 | +0.393 / +0.811 / +0.983 | +0.087 (0.048) | +0.430 (0.059) |
| 8 | +0.058 | +0.327 | +0.030 | +0.006 | +1.4e-08 | +0.393 / +0.811 / +0.983 | +0.127 (0.044) | +0.045 (0.011) |

*Per situation:* caution c [P(stay home)] for each rule, beside arm 2's mean caution (C84: flash 20 repeats,
max 10).

| situation | rule 1 | rule 2 | rule 3 | rule 4 | rule 5 | flash | max |
|---|---|---|---|---|---|---|---|
| D0_b2 | 0.915 [0.008] | 0.599 [0.172] | 0.025 [0.004] | 0.321 [0.154] | 8e-10 [4e-13] | 0.635 | 0.410 |
| D0_b8 | 0.938 [0.010] | 0.614 [0.177] | 0.025 [0.004] | 0.328 [0.157] | 2e-09 [1e-12] | 0.693 | 0.870 |
| D4_b2 | 0.952 [0.009] | 0.623 [0.179] | 0.025 [0.004] | 0.321 [0.154] | 8e-10 [4e-13] | 0.730 | 0.685 |
| D4_b8 | 0.966 [0.011] | 0.638 [0.184] | 0.025 [0.004] | 0.328 [0.157] | 2e-09 [1e-12] | 0.792 | 0.890 |
| D15_b2 | 0.992 [0.012] | 0.694 [0.202] | 0.026 [0.005] | 0.321 [0.154] | 1e-09 [5e-13] | 0.767 | 0.770 |
| D15_b8 | 0.994 [0.014] | 0.707 [0.207] | 0.027 [0.005] | 0.329 [0.157] | 3e-09 [2e-12] | 0.850 | 0.930 |
| D63_b2 | 0.995 [0.013] | 0.907 [0.279] | 0.031 [0.008] | 0.321 [0.154] | 2e-09 [1e-12] | 0.797 | 0.815 |
| D63_b8 | 0.997 [0.015] | 0.912 [0.281] | 0.035 [0.010] | 0.331 [0.158] | 6e-09 [5e-12] | 0.855 | 0.915 |
| D125_b2 | 0.995 [0.013] | 0.937 [0.293] | 0.042 [0.015] | 0.321 [0.154] | 6e-09 [4e-12] | 0.722 | 0.840 |
| D125_b8 | 0.997 [0.015] | 0.941 [0.294] | 0.055 [0.025] | 0.334 [0.159] | 2e-08 [2e-11] | 0.820 | 0.915 |
| Trise_b2 | 0.988 [0.013] | 0.673 [0.196] | 0.026 [0.005] | 0.322 [0.154] | 1e-05 [7e-08] | 0.738 | 0.775 |
| Trise_b8 | 0.991 [0.015] | 0.694 [0.202] | 0.027 [0.005] | 0.335 [0.159] | 4e-05 [3e-07] | 0.842 | 0.910 |
| Tfall_b2 | 0.980 [0.009] | 0.710 [0.208] | 0.026 [0.005] | 0.321 [0.154] | 1e-10 [3e-14] | 0.755 | 0.770 |
| Tfall_b8 | 0.986 [0.011] | 0.719 [0.211] | 0.027 [0.005] | 0.326 [0.156] | 3e-10 [1e-13] | 0.845 | 0.910 |
| early0 | 0.054 [0.053] | 0.330 [0.190] | 0.012 [0.007] | 0.306 [0.146] | 0.003 [0.003] | 0.198 | 0.105 |
| early1 | 0.852 [0.488] | 0.658 [0.320] | 0.152 [0.115] | 0.555 [0.346] | 0.001 [0.001] | 0.930 | 0.950 |
| early2 | 0.049 [0.015] | 0.305 [0.119] | 0.012 [0.003] | 0.293 [0.139] | 2e-11 [4e-12] | 0.170 | 0.345 |
| early3 | 0.309 [0.032] | 0.420 [0.150] | 0.014 [0.004] | 0.304 [0.145] | 7e-11 [2e-11] | 0.417 | 0.515 |
| rising0 | 0.533 [0.166] | 0.708 [0.340] | 0.439 [0.050] | 0.549 [0.215] | 4e-06 [2e-06] | 0.825 | 0.860 |
| rising1 | 0.800 [0.391] | 0.736 [0.381] | 0.285 [0.053] | 0.554 [0.214] | 4e-05 [4e-05] | 0.900 | 0.966 |
| rising2 | 0.869 [0.037] | 0.765 [0.305] | 0.554 [0.038] | 0.556 [0.219] | 5e-06 [9e-12] | 0.880 | 0.900 |
| rising3 | 0.996 [0.392] | 0.951 [0.511] | 0.590 [0.483] | 0.643 [0.412] | 0.478 [0.478] | 0.956 | 0.978 |
| peak0 | 0.841 [0.060] | 0.814 [0.323] | 0.083 [0.022] | 0.370 [0.182] | 4e-06 [1e-09] | 0.627 | 0.705 |
| peak1 | 0.956 [0.224] | 0.882 [0.416] | 0.468 [0.321] | 0.608 [0.389] | 4e-06 [1e-07] | 0.942 | 0.925 |
| peak2 | 0.201 [0.035] | 0.591 [0.252] | 0.495 [0.033] | 0.532 [0.210] | 1e-07 [3e-15] | 0.942 | 0.880 |
| peak3 | 0.841 [0.042] | 0.751 [0.300] | 0.558 [0.037] | 0.554 [0.219] | 1e-05 [6e-11] | 0.907 | 0.910 |
| falling0 | 0.950 [0.316] | 0.761 [0.348] | 0.257 [0.176] | 0.570 [0.359] | 4e-09 [2e-09] | 0.885 | 0.900 |
| falling1 | 0.902 [0.517] | 0.844 [0.460] | 0.466 [0.092] | 0.576 [0.226] | 0.930 [0.930] | 0.910 | 0.950 |
| falling2 | 0.802 [0.257] | 0.756 [0.363] | 0.457 [0.055] | 0.553 [0.217] | 0.014 [0.014] | 0.892 | 0.840 |
| falling3 | 0.363 [0.202] | 0.509 [0.246] | 0.272 [0.031] | 0.514 [0.198] | 3e-09 [4e-12] | 0.895 | 0.470 |
| late0 | 0.605 [0.360] | 0.542 [0.263] | 0.241 [0.031] | 0.511 [0.196] | 4e-09 [8e-10] | 0.775 | 0.800 |
| late1 | 0.957 [0.099] | 0.676 [0.279] | 0.317 [0.030] | 0.531 [0.204] | 8e-09 [4e-11] | 0.853 | 0.850 |
| late2 | 0.975 [0.948] | 0.727 [0.442] | 0.295 [0.253] | 0.572 [0.361] | 4e-04 [4e-04] | 0.938 | 0.945 |
| late3 | 0.897 [0.113] | 0.631 [0.258] | 0.313 [0.027] | 0.521 [0.201] | 1e-08 [4e-12] | 0.868 | 0.820 |

*Arm 1 per situation* (caution under (a) / (b) / (c); P(stay home) = 0; "—" = starts from stay home):
- D0_b2, D0_b8, early2, early3: 0.0000 / 0.0000 / 0.0000
- D4_b2, D4_b8: 0.1873 / 0.4990 / 0.9606
- D15_b2, D15_b8, Trise_b2, Trise_b8, Tfall_b2, Tfall_b8: 0.3568 / 0.7703 / 0.9811
- D63_b2, D63_b8: 0.3934 / 0.8111 / 0.9833
- D125_b2, D125_b8: 0.3935 / 0.8111 / 0.9833
- early0: 0.0465 / 0.1467 / 0.8274
- early1, rising3, peak1, falling0, late2: —
- rising0: 0.9961 / 0.9870 / 0.9768
- rising1: 0.9930 / 0.9769 / 0.0000
- rising2: 0.9972 / 0.9906 / 0.9830
- peak0: 0.1786 / 0.4810 / 0.9869
- peak2: 0.9971 / 0.9903 / 0.9825
- peak3: 0.9973 / 0.9911 / 0.9865
- falling1: 0.9964 / 0.9882 / 0.9903
- falling2: 0.9963 / 0.9877 / 0.9908
- falling3: 0.9935 / 0.9785 / 0.9521
- late0: 0.9927 / 0.9760 / 0.0000
- late1: 0.9931 / 0.9773 / 0.8737
- late3: 0.9933 / 0.9778 / 0.9670

*Reading by direction only [Fact]:*
- **(i), death level:** arm 1 and every rule rise from D0 to D125 in both bands, as flash and max do. Rule 5's and
  rule 4's band-2 rise is below 1e-4.
- **(ii), age:** every rule is at least as cautious for band 8 in all 7 histories (rule 3 ties at D0), as flash
  is (7/7). Arm 1 cannot differ by age: a tie in every history.
- **(iii), trend:** rules 1, 3, 4 and 5 are more cautious when deaths are rising; rule 2 is less cautious in
  both bands, failing (iii). Flash's rising − falling is negative in both bands but within 1 SE (C63), and so
  fails. Arm 1 cannot see the trend: a tie.
- So on the A62 checks, rules 1, 3, 4 and 5 and arm 1 pass all four, and rule 2 and arm 2 (flash) fail (iii).
  Arm 1's passes of (ii) and (iii) are ties by construction.

*Predictions vs outcome:*
- (iv) for all 5 rules on all 34 — as predicted.
- (i) strict for at least 4 of 5 rules — as predicted (5/5; rule 5's by about 1e-8).
- (ii) passes for every rule — as predicted (34 of 35 comparisons strict, 1 tie: rule 3 at D0).
- (iii) passes for at most 3 of 5 rules — **wrong** (4 of 5 pass; rule 2 fails).
- Every rule rises D0 → D125 in both bands — as predicted (by direction; rule 5's rise is about 1e-8).

**C86 — Pass mark (b) for arm 1 at N = 15,000 with the 7-day signal. PRE-REGISTRATION, written 13 Dec 2026,
19:39 (+08:00), before any C86 run. No API calls (client import blocked).** [Design: Max, 13 Dec 2026.] Script
`experiments/step26_methods.py --passb`; outputs `results/methods/c86.{log,json}`, `c86_runs.npz`.

*Question:* does arm 1 still pass pass mark (b) (A31) in the settings adopted for all further work (A71:
N = 15,000, 7-day signal)? C23–C28 measured (b) only at N ≤ 3,000 with the 28-day signal.

*ABM:* arm 1 = `CBFArm1` in `run_shared_world`, exactly as C55 except for the run length.
- N = 15,000, the frozen quota population (`build_population(N=15000, seed=0)`), per-agent f_D (A26).
- The world's 7-day mean of 70%-reported deaths (A71, A25); 48 sub-steps; 10 initial infected.
- **900 days** (A32's convention for DDE comparisons).
- S1 (R0 3, T_H 14), S2 (R0 2, T_H 14), S3 (R0 3, T_H 28).
- Final S = the never-infected share at day 900.
- *Check:* days 0–599 of seeds 0–9 must be bit-identical to C55's stored 600-day arm-1 runs, in each scenario.

*DDE reference:* C18/C23's `cbf_real_mechanism_test.ode_final_S` with:
- window 7 (the signal at time t is the mean over the trailing 7 days, or over the days so far before day 7);
- β_B 0.5, μ_B 0.01, γ_beh 1 (CBF's own values, read from `CBFArm1`) and r = 0.5 (the world's precaution
  multiplier);
- detection 0.7, which scales the signal only;
- N = 15,000, so the signal is a count of deaths per day, as in the world;
- R0 and T_H per scenario, latent 2 d, infectious 6 d, 900 days, RK4 with dt 0.25;
- **f_D = the frozen N = 15,000 population's mean per-agent f_D (0.009721).**
- *Per-agent f_D:* CBF's rates and r do not depend on age, so the infection hazard does not either. Expected
  deaths are then mean f_D × exits from I, which is exact in expectation (A26, C23).
- *Reference:* the continuous signal update (C18/C23's reference). Shown beside it as a diagnostic: the DDE with
  the signal held fixed within each day (the world's own convention), as C23 did.

*Rule (A31):*
- relative error = |ABM mean final S − DDE| / DDE; gap = (ABM mean − DDE) / SEM, with SEM = SD / √n.
- **Seeds 0–29 are a screen:** ≤ 6% → PASS. Any scenario above 6% is run on seeds 30–89, and the 90-seed result
  is the verdict: FAIL only if relative error > 6% AND |gap| > 2 SEM; otherwise PASS.
- Each scenario is judged separately.

*Also shown (information):* final S at day 600 (mean, and how many runs change after day 600); the DDE run to
600 days; the latest last-active day.

*Already known before this entry:*
- **From the timing run (13 Dec):**
  - DDE with behaviour off, window 7, N = 100,000, 900 days: **0.05952** (Test 1's target; 0.0002%).
  - The frozen population's mean per-agent f_D is **0.009721**.
  - Seed 0's 900-day runs are bit-identical to C55's stored seed 0 over days 0–599 in S1–S3, with last active
    days 141 / 243 / 110.
  - 2–4 s per run. No final S value and no 7-day behavioural DDE value was printed.
- **From C55 (seeds 0–9, 600 days):** arm 1's mean final S is 0.280 / 0.665 / 0.243 (S1 / S2 / S3).

*Predictions (Claude Code), [Speculation]:*
- In every scenario the ABM's mean final S is below the DDE's (medium). CBF's adoption 1 − e^(−D) is concave in
  D, so a noisy daily signal gives less adoption on average than the DDE's smooth one. This was C23 config 1's
  mechanism (one-day signal: −17%).
- S1 and S3 pass at the 30-seed screen (medium).
- S2 is above 6% at 30 seeds (low-medium, about 40%). It has fewer deaths, so its signal is noisier.
- Final verdict PASS in all three scenarios (medium).
- The diagnostic (signal held within each day) is closer to the ABM than the reference in every scenario
  (low-medium).

**C86 results. [Measured facts.]** Run 13 Dec 2026, 19:40, `py -3.14 experiments/step26_methods.py --passb`
(90 runs, 55 s on 10 workers). The first run printed every result below and saved `c86_runs.npz`, then failed
writing `c86.json` (a numpy integer). After a one-line cast fix it was re-run: the log is identical apart from
timings. No API calls.
- DDE with behaviour off, window 7: 0.05952 (Test 1 0.05952). f_D in the DDE: 0.009721.
- Days 0–599 of seeds 0–9 are bit-identical to C55's stored arm-1 runs in S1, S2 and S3.
- **Every scenario passes at the 30-seed screen, so no 90-seed run was needed.**

| scenario | ABM final S, n = 30 (SEM) | DDE (7-day, continuous) | relative error | gap | A31 verdict | diagnostic DDE, signal held within each day: value, rel. error, gap |
|---|---|---|---|---|---|---|
| S1 | 0.28518 (0.00607) | 0.29535 | 3.44% | −1.67 SEM | **PASS** | 0.29145, 2.15%, −1.03 SEM |
| S2 | 0.66689 (0.01032) | 0.63611 | 4.84% | +2.98 SEM | **PASS** | 0.63389, 5.21%, +3.20 SEM |
| S3 | 0.24640 (0.00807) | 0.25878 | 4.78% | −1.53 SEM | **PASS** | 0.25460, 3.22%, −1.02 SEM |

*Information:*
- No run changes after day 600 (0/30 in each scenario). The latest last-active day is 210 / 579 / 194 (S1 / S2 / S3).
- The DDE run to 600 days gives 0.29535 / 0.66327 / 0.25878. In S2 the DDE
  is still falling between day 600 and day 900 (0.66327 → 0.63611). Against
  the 600-day DDE, the ABM's S2 mean is 0.55% above it.
- S2's gap is +2.98 SEM. A31 judges a screen at ≤ 6% as PASS whatever the gap, so the
  verdict stands; the ABM sits above the DDE in S2 and below it in S1 and S3.
- [Speculation, medium] S2's sign may come from the slow tail: the deterministic DDE keeps a small epidemic
  going after day 600, while all 30 stochastic runs had died out by day 579. Not tested here.
- *Comparison with N = 3,000 and the 28-day signal (C23/C28):* config 2 was 13.12% at 30 seeds and 1.52% at 90.
  Here every scenario is within 6% at 30 seeds.

*Predictions vs outcome:*
- ABM below the DDE in every scenario — **wrong in S2** (above, +2.98 SEM); right in S1 and S3.
- S1 and S3 pass at the 30-seed screen — as predicted.
- S2 above 6% at 30 seeds — **wrong** (4.84%).
- Final verdict PASS in all three — as predicted.
- The diagnostic closer to the ABM than the reference in every scenario — **wrong in S2** (5.21% vs 4.84%);
  right in S1 and S3.

**C87 — E24 and E26 with both death signals, every arm and scenario. PRE-REGISTRATION, written 13 Dec 2026,
19:45 (+08:00), before any C87 computation. No API calls (client import blocked).** [Design: Max, 13 Dec 2026,
including the answers to Claude Code's design questions.] Script `experiments/step26_methods.py --e26`; outputs
`results/methods/c87.{log,json}`.

*Register check first (asked):* **E26 has never been computed against the world's 7-day signal.**
- C55, C66, C73, C74 and C81 report only E24's lag-0 correlation against the 7-day signal, as information.
- E24 itself and E26 always used the 28-day mean of reported deaths, rebuilt from each run's deaths.
- So nothing is skipped.

*Signals* (both: the mean of 0.7 × realised deaths over the days strictly before today, or the days so far if
fewer; `step8.signal28` with window 28 or 7):
- N = 15,000 runs (7-day worlds): the 28-day signal is rebuilt from the stored deaths (as C55/C66), and the 7-day
  signal is the world's own stored signal. The 7-day signal rebuilt from deaths must equal the stored one on every
  active day of every run (checked).
- C50's known cases (28-day worlds): both signals are rebuilt from daily deaths and **rounded to 12 decimals, as
  C50 did.**

*Cases (all stored series, except rule 2's re-run):*
- arm 1 and each of the 5 Qwen rules, S1–S3, seeds 0–9 (`step12_runs.npz`, `arm3_qwen_runs.npz`);
- arm 2, S1 and S2, seeds 0–2 (`results/arm2/…/outputs.npz` through `step19.make_record`, after the C73 settings
  check);
- C74's stand-ins (a) and (b) in S1 and C76's stand-in (b) in S2, seeds 0–9 (`results/arm2/noreaction/`);
- **known cases:**
  - should PASS: the Weitz rule at N = 30,000 (C43 step B, 10 runs);
  - **should PASS, added by Max: C54** (Weitz test rule, step C, 7-day, S1, N = 15,000, p = 0.3, seeds 0–9;
    `step12_runs.npz`), since its agents read the 7-day signal;
  - should FAIL: C31's everyone-careful runs (S1 and S2, 30 each) and C39 rule 2 (S1–S3, 30 each), as in C50.

*Daily deaths for C50's known cases* (the caches store none):
- **C43 and the ceiling runs:** rebuilt from the stored compartments, deaths to date = N − S − E − I − H − R.
- **Rule 2 (C39):** its cache stores neither H nor R, so the compartment rebuild is impossible. It is re-run
  exactly as `step5_arm3_runs.run_one` (Haiku v1 rule 2, N = 3,000, 28-day, p = 0.3, A55 stop), keeping the deaths
  (90 runs, N = 3,000, about 15 s). The re-run is used only if incidence, prevalence, exposed, S and the awareness
  signal are bit-identical to the C39 cache, and its whole-agent caution equals the cache's converted caution (as
  C47/`step8.e24`). Caution for scoring is the converted cached caution, as C50 used.
- **Accepted only if** the rebuilt 28-day signal equals the stored world signal on every active day of every run,
  AND the 28-day E26 reproduces C50's known-case rows (`step8_e26.json`) to 3 decimals: means to 5e-4; counts,
  numbers defined and verdicts exactly.
- **Rule 2 fails on (iii) and the ceiling cases on (ii)** (C50: rule 2 meets (iii) in 0/30 runs in each scenario;
  the ceilings meet (ii) in 0/30). Neither criterion uses the death signal, so these verdicts cannot flip.

*Measures, per case and signal:*
- E24 = lag-0 Spearman DR (C39 implementation), mean over defined runs, with n.
- E26, C50 version:
  - (i) the maximum Spearman over lags −42…+42 ≥ 0.3;
  - (ii) caution SD ≥ 0.05;
  - (iii) attack ≥ 0.10;
  - PASS if more than half of the runs meet all three.
- **Every threshold is kept as it is.** Reported: max-lag DR mean and best-lag median, runs meeting
  (i)/(ii)/(iii)/all, and the verdict.

*Reproduction checks* (computed before any comparison is read): the 28-day E26 rows and the stored 7-day lag-0 E24
values must be reproduced to 3 decimals for every case that has a stored row:
- C66 `step19/scores.json`; C73 `step21_scores.json`; C81 `step23_scores.json`;
- C74 `noreaction/scores.json`; C54 `step12_scores.json`; C50 `step8_e26.json`.

The stored 28-day paired E24 differences must also be reproduced (C73/C81 Part C, their arm 1 − rule references
and C74's stand-in rows). C76's S2 stand-in was never scored, so it has no target.

*The 30 E24 comparisons* (paired per run over the runs where both are defined; mean, SE = SD/√n, |mean|/SE).
Graded as the register first did:
- **seeds 0–2:** N (no evidence) ≤ 2 SE, W (weak) ≤ 4.30 SE, C (clear) > 4.30 SE, also when n = 2 (as C81);
- **seeds 0–9:** 2 SE and t(0.975, n − 1) = 2.26 SE at n = 10 (as C73/C81's reference), with the 4.30 reading
  as information.

The comparisons:
- arm 2 − arm 1 and arm 2 − each rule, S1 and S2, seeds 0–2 (12; C73, C81);
- arm 1 − each rule, S1–S3, seeds 0–9 (15);
- stand-in (a) − arm 2 and stand-in (b) − arm 2 in S1, and stand-in (b) − arm 2 in S2, seeds 0–2 (3; C74's
  direction).

*Output:* one side-by-side table (each case: E24 and E26 under the 28-day and the 7-day signal). A list of every
case where an E26 verdict, or the grade of an E24 comparison, changes between the two signals.

*Already known before this entry:*
- **From the timing run (13 Dec):**
  - C43 seed 0's deaths rebuilt from compartments are whole numbers ≥ 0.
  - Their 28-day signal equals the stored signal on all 600 active days (largest difference 4.5e-13).
  - Arm 1 S1 seed 0 took 3.3 s for both signals.
  - No E24 or E26 value was printed.
- **In the register:**
  - The 28-day E24 and E26 of every stored case (C50, C54, C66, C73, C74, C81).
  - The 7-day lag-0 E24 means (information):
    - arm 1: +0.713 / +0.606 / +0.699;
    - rules 1–5 in S1: −0.019, +0.070, +0.637, +0.458, +0.427;
    - arm 2: +0.728 (S1), +0.475 (S2);
    - stand-ins (a) and (b) in S1: +0.430 and +0.687 (seeds 0–9).
- **By construction:**
  - (ii) and (iii) do not read the signal, so a case can change verdict only through (i).
  - Under the stored 28-day rows, these cases meet (ii) or (iii) in at most half their runs, so they cannot pass
    under either signal: rules 2, 3 and 4 (S1–S3), rule 1 S2, rule 5 S2, arm 2 S2, stand-in (a) S1, the ceilings
    and C39 rule 2.
  - A verdict change is therefore possible only for arm 1 (S1–S3), rule 1 (S1, S3), rule 5 (S1, S3), arm 2 S1,
    stand-in (b) S1, C54 and C43, and for the never-scored S2 stand-in (b).

*Predictions (Claude Code), [Speculation]:*
- Every rebuild is accepted (high).
- C43 and C54 PASS with the 7-day signal (medium).
- Every should-FAIL case fails with both signals (certain, by construction).
- Arm 1 passes in S1–S3 with the 7-day signal (high); arm 2 S1 and stand-in (b) S1 still pass (high).
- No E26 verdict changes (medium). Rule 1 S1 (28-day (i) in 3/10 runs) and S3 (9/10) are the likeliest to change.
- 7-day E24 is lower than 28-day for arm 1 and arm 2 (high, from the stored lag-0 values) and higher for rules 3,
  4 and 5 (high, same source).
- At least 3 of the 30 E24 comparisons change grade (medium). The likeliest are arm 2 − rules 3–5 and arm 1 −
  rules 3–5: their 7-day differences are smaller.

*Note 13 Dec 2026, 19:46 (+08:00), before any C87 value was computed (the text above is unchanged):* the first
run stopped while loading the cases, before scoring anything.
- **The C31 ceiling cache (`real_plateau_runs.npz`, `ceil|…`) stores only S, E, I, the awareness signal and
  caution: no H and no R.** So the compartment rebuild above is impossible for the ceilings, as for rule 2.
- **The ceilings are therefore re-run like rule 2,** exactly as `step7_real_plateau_check.run_ceiling` (all
  precautions from day 0, N = 3,000, 28-day, 600 days), keeping the deaths.
- The re-run is used only if prevalence, exposed, S, the awareness signal and caution are bit-identical to the
  stored runs. The acceptance test above is unchanged.
- Only C43 uses the compartment rebuild.
- The ceiling verdicts cannot flip: they fail (ii) with caution constant at 1, so E24 is undefined under any
  signal.

*Note 13 Dec 2026, 19:50 (+08:00), written after the second run and before the third (reworded 21:50 at Max's
request: the first wording said "before any C87 result was written", which hid that the second run had already
scored every case):*
- **What the second run computed and printed.** It ran to the end:
  - it re-ran the ceilings and rule 2, and scored all 30 cases under both signals;
  - it printed every check, the reproduction list, the full side-by-side table, the 30 comparisons and the
    changes list, and saved them to `c87.log` and `c87.json`;
  - it also printed "REBUILD ACCEPTED: False".
- **I saw every result value before writing this note.** The run's whole output was on screen, including the
  table, the comparisons and the changes list.
- **Why it printed False: a mistake in my own ceiling identity check.**
  - The C31 ceiling cache was written at C46, before the C49 whole-agent fix. Its caution is the old fractional
    value: in S1, 252 of 18,000 finite days hold 1.0000000000000002 or 0.9999999999999999 where the fresh run
    gives 1.0.
  - My check compared the fresh caution with that raw value. It should have used the value after
    `step8.convert`, as the rule-2 check and C50 itself do.
  - Against the converted value, the fresh caution is bit-identical on all 600 days of all 60 runs. Prevalence,
    exposed, S and the awareness signal were already bit-identical.
- Both conditions Max set were met in the second run: the 28-day signal matched on every active day of every
  run, and every C50 known-case row was reproduced.
- **The fix changed no number.** The ceiling rows were scored on the converted caution in both runs. After the
  third run I compared it with the second:
  - the logs differ only in this check's line and the acceptance line (timings aside);
  - in `c87.json`, the rows, comparisons, changes list, per-run values and reproductions are identical, and only
    this check (renamed, False → True) and the acceptance flag differ.
- The results below come from that third run.

**C87 results. [Measured facts.]** Run 13 Dec 2026, 19:50, `py -3.14 experiments/step26_methods.py --e26` (third
run, after the 19:46 and 19:50 notes). The 60 ceiling and 90 rule-2 runs at N = 3,000 were re-run first (about 14 s).
Then 386 runs in 30 cases were scored under both signals (about 20 s). No API calls.

*Checks (all passed in this run):*
- **N = 15,000 worlds:** the 7-day signal equals the 7-day signal rebuilt from deaths on every active day of every run.
- **Rule 2 (C39) re-run:** incidence, prevalence, exposed, S and the awareness signal are bit-identical to the cache
  in S1–S3. The whole-agent caution equals the converted cached caution.
- **Ceiling re-run:** the same holds in S1 and S2: prevalence, exposed, S and the awareness signal are bit-identical,
  and the whole-agent caution equals the converted cached caution (19:50 note).
- **28-day signal:** the rebuilt signal equals the stored world signal on every active day of every run (C43, both
  ceilings, rule 2 S1–S3).
- **Stored rows:** all 29 of the 29 cases that have one are reproduced to 3 decimals (the 28-day E26 row, and
  the 7-day lag-0 E24 where stored). C76's S2 stand-in (b) has no stored row.
- **Paired 28-day E24 differences:** 24 of 24 stored values reproduced (mean, SE, n). Six comparisons had none: arm
  1 − each rule in S3, and stand-in (b) − arm 2 in S2.
- **The rebuild is accepted.**

*Table 1 — E24 and E26 under the 28-day and the 7-day signal.*
- **"rule 1" to "rule 5"** are the five frozen Qwen v2 rules (C62; "Qwen rule 2" below). "C39 rule 2" is
  the Haiku v1 rule that C50 used as a should-FAIL case.
- **E24** = mean lag-0 DR over the runs where it is defined (n defined).
- **(ii) and (iii)** do not read the signal. They are the same under both signals (checked).
- **"(i) / all"** = runs whose max-lag DR is ≥ 0.3 / runs that meet (i), (ii) and (iii). PASS needs more than half
  of the runs to meet all three.
- **Best lag:** median over runs, in days. Positive means caution follows the signal.
- **Bold:** a verdict that changes between the two signals.

| case | runs | E24 28-day (n) | E24 7-day (n) | (ii) / (iii) runs | 28-day: (i) / all, verdict | 28-day: max-lag DR mean (best lag) | 7-day: (i) / all, verdict | 7-day: max-lag DR mean (best lag) |
|---|---|---|---|---|---|---|---|---|
| arm 1, S1 | 10 | +0.919 (10) | +0.713 (10) | 10 / 10 | 10 / 10, PASS | +0.962 (+7) | 10 / 10, PASS | +0.893 (+16) |
| rule 1, S1 | 10 | +0.009 (10) | −0.019 (10) | 10 / 10 | 3 / 3, FAIL | +0.281 (+42) | 2 / 2, FAIL | +0.117 (+40.5) |
| rule 2, S1 | 10 | +0.174 (10) | +0.070 (10) | 10 / 3 | 8 / 1, FAIL | +0.430 (−25) | 7 / 0, FAIL | +0.346 (−8.5) |
| rule 3, S1 | 10 | +0.370 (10) | +0.637 (10) | 0 / 10 | 10 / 0, FAIL | +0.857 (−23) | 10 / 0, FAIL | +0.805 (−11) |
| rule 4, S1 | 10 | +0.193 (10) | +0.458 (10) | 0 / 10 | 10 / 0, FAIL | +0.900 (−36) | 10 / 0, FAIL | +0.860 (−27) |
| rule 5, S1 | 10 | +0.086 (10) | +0.427 (10) | 10 / 10 | 10 / 10, PASS | +0.785 (−27) | 10 / 10, PASS | +0.741 (−18) |
| arm 1, S2 | 10 | +0.833 (10) | +0.606 (10) | 10 / 10 | 10 / 10, PASS | +0.907 (+13.5) | 10 / 10, PASS | +0.780 (+21.5) |
| rule 1, S2 | 10 | +0.060 (7) | +0.134 (7) | 10 / 0 | 7 / 0, FAIL | +0.472 (+34) | 6 / 0, FAIL | +0.376 (+2) |
| rule 2, S2 | 10 | +0.457 (5) | +0.128 (5) | 10 / 0 | 4 / 0, FAIL | +0.667 (+1) | 4 / 0, FAIL | +0.500 (+6) |
| rule 3, S2 | 10 | +0.551 (10) | +0.667 (10) | 0 / 10 | 10 / 0, FAIL | +0.811 (−22.5) | 10 / 0, FAIL | +0.762 (−10.5) |
| rule 4, S2 | 10 | +0.104 (10) | +0.215 (10) | 0 / 10 | 10 / 0, FAIL | +0.512 (−42) | 10 / 0, FAIL | +0.517 (−42) |
| rule 5, S2 | 10 | +0.220 (10) | +0.471 (10) | 0 / 10 | 10 / 0, FAIL | +0.724 (−36) | 10 / 0, FAIL | +0.691 (−27.5) |
| arm 1, S3 | 10 | +0.907 (10) | +0.699 (10) | 10 / 10 | 10 / 10, PASS | +0.942 (+6) | 10 / 10, PASS | +0.875 (+18.5) |
| rule 1, S3 | 10 | +0.222 (10) | +0.145 (10) | 10 / 10 | 9 / 9, **PASS** | +0.555 (+42) | 5 / 5, **FAIL** | +0.342 (+40.5) |
| rule 2, S3 | 10 | +0.160 (9) | +0.049 (9) | 10 / 3 | 6 / 0, FAIL | +0.317 (−3) | 5 / 0, FAIL | +0.291 (+2) |
| rule 3, S3 | 10 | +0.205 (10) | +0.487 (10) | 0 / 10 | 10 / 0, FAIL | +0.878 (−27.5) | 10 / 0, FAIL | +0.825 (−17.5) |
| rule 4, S3 | 10 | −0.005 (10) | +0.271 (10) | 1 / 10 | 10 / 1, FAIL | +0.880 (−42) | 10 / 1, FAIL | +0.819 (−33) |
| rule 5, S3 | 10 | +0.030 (10) | +0.405 (10) | 9 / 10 | 10 / 9, PASS | +0.819 (−31) | 10 / 9, PASS | +0.758 (−20) |
| arm 2, S1 | 3 | +0.838 (3) | +0.728 (3) | 3 / 3 | 3 / 3, PASS | +0.847 (−7) | 3 / 3, PASS | +0.751 (+3) |
| arm 2, S2 | 3 | +0.799 (3) | +0.475 (3) | 3 / 1 | 3 / 1, FAIL | +0.802 (0) | 3 / 1, FAIL | +0.640 (+4) |
| stand-in (a) constant mix, S1 | 10 | +0.408 (10) | +0.430 (10) | 2 / 10 | 10 / 2, FAIL | +0.629 (−25) | 9 / 2, FAIL | +0.582 (−15.5) |
| stand-in (b) matched resampling, S1 | 10 | +0.754 (10) | +0.687 (10) | 10 / 10 | 10 / 10, PASS | +0.794 (−7) | 10 / 10, PASS | +0.730 (+3) |
| stand-in (b) matched resampling, S2 (C76) | 10 | +0.267 (7) | +0.158 (7) | 10 / 5 | 5 / 4, FAIL | +0.360 (+1) | 3 / 3, FAIL | +0.287 (+19) |
| SHOULD PASS: Weitz test rule, step C, 7-day, S1, N = 15,000, p = 0.3 (C54) | 10 | +0.759 (10) | +0.881 (10) | 10 / 10 | 10 / 10, PASS | +0.801 (−5) | 10 / 10, PASS | +0.910 (+1) |
| SHOULD PASS: Weitz rule N = 30,000 (C43 step B) | 10 | +0.187 (10) | +0.135 (10) | 10 / 10 | 10 / 10, PASS | +0.505 (−15) | 10 / 10, PASS | +0.571 (−8) |
| SHOULD FAIL: C31 ceiling (a) S1 | 30 | undef. (0) | undef. (0) | 0 / 30 | 0 / 0, FAIL | undef. | 0 / 0, FAIL | undef. |
| SHOULD FAIL: C31 ceiling (c) S2 | 30 | undef. (0) | undef. (0) | 0 / 6 | 0 / 0, FAIL | undef. | 0 / 0, FAIL | undef. |
| SHOULD FAIL: C39 rule 2, S1 | 30 | +0.691 (8) | +0.258 (8) | 30 / 0 | 8 / 0, FAIL | +0.832 (+2) | 8 / 0, FAIL | +0.692 (+10.5) |
| SHOULD FAIL: C39 rule 2, S2 | 30 | +0.711 (3) | +0.377 (3) | 30 / 0 | 3 / 0, FAIL | +0.823 (−10) | 3 / 0, FAIL | +0.659 (+6) |
| SHOULD FAIL: C39 rule 2, S3 | 30 | +0.621 (5) | +0.175 (5) | 30 / 0 | 5 / 0, FAIL | +0.836 (+4) | 5 / 0, FAIL | +0.671 (+11) |

*Table 2 — the 30 E24 comparisons.*
- **Pairing:** per run, over the runs where both sides are defined. Each cell gives mean (SE), |mean|/SE and the grade.
- **Grades:** N ≤ 2 SE < W ≤ hi < C.
- **hi:** 4.30 for seeds 0–2 (also at n = 2). For seeds 0–9 it is t(0.975, n − 1): 2.26 at n = 10, 2.31 at n = 9,
  2.45 at n = 7, 2.78 at n = 5. For seeds 0–9 the 4.30 reading is in brackets, as information.

| comparison | n | hi | 28-day | 7-day | change |
|---|---|---|---|---|---|
| arm 2 − arm 1, S1 (seeds 0–2) | 3 | 4.30 | −0.065 (0.043), 1.52, N | +0.018 (0.067), 0.27, N | sign reverses |
| arm 2 − rule 1, S1 (seeds 0–2) | 3 | 4.30 | +0.638 (0.100), 6.36, C | +0.644 (0.118), 5.48, C | — |
| arm 2 − rule 2, S1 (seeds 0–2) | 3 | 4.30 | +0.715 (0.089), 7.99, C | +0.670 (0.114), 5.89, C | — |
| arm 2 − rule 3, S1 (seeds 0–2) | 3 | 4.30 | +0.430 (0.154), 2.80, W | +0.042 (0.097), 0.44, N | **W → N** |
| arm 2 − rule 4, S1 (seeds 0–2) | 3 | 4.30 | +0.695 (0.118), 5.88, C | +0.292 (0.138), 2.12, W | **C → W** |
| arm 2 − rule 5, S1 (seeds 0–2) | 3 | 4.30 | +0.578 (0.125), 4.61, C | +0.117 (0.110), 1.06, N | **C → N** |
| arm 2 − arm 1, S2 (seeds 0–2) | 3 | 4.30 | −0.024 (0.040), 0.60, N | −0.099 (0.079), 1.25, N | — |
| arm 2 − rule 1, S2 (seeds 0–2) | 3 | 4.30 | +0.760 (0.100), 7.58, C | +0.260 (0.108), 2.41, W | **C → W** |
| arm 2 − rule 2, S2 (seeds 0–2) | 2 | 4.30 | +0.220 (0.010), 22.35, C | +0.335 (0.286), 1.17, N | **C → N** |
| arm 2 − rule 3, S2 (seeds 0–2) | 3 | 4.30 | +0.271 (0.003), 79.33, C | −0.213 (0.009), 24.46, C | sign reverses |
| arm 2 − rule 4, S2 (seeds 0–2) | 3 | 4.30 | +0.694 (0.034), 20.48, C | +0.250 (0.010), 26.02, C | — |
| arm 2 − rule 5, S2 (seeds 0–2) | 3 | 4.30 | +0.677 (0.145), 4.68, C | +0.074 (0.131), 0.57, N | **C → N** |
| arm 1 − rule 1, S1 (seeds 0–9) | 10 | 2.26 | +0.910 (0.073), 12.39, C [4.30: C] | +0.732 (0.049), 15.03, C [4.30: C] | — |
| arm 1 − rule 2, S1 (seeds 0–9) | 10 | 2.26 | +0.745 (0.062), 12.07, C [4.30: C] | +0.643 (0.036), 17.76, C [4.30: C] | — |
| arm 1 − rule 3, S1 (seeds 0–9) | 10 | 2.26 | +0.548 (0.046), 11.82, C [4.30: C] | +0.076 (0.039), 1.97, N [4.30: N] | **C → N** |
| arm 1 − rule 4, S1 (seeds 0–9) | 10 | 2.26 | +0.726 (0.033), 21.71, C [4.30: C] | +0.255 (0.023), 10.99, C [4.30: C] | — |
| arm 1 − rule 5, S1 (seeds 0–9) | 10 | 2.26 | +0.833 (0.073), 11.38, C [4.30: C] | +0.286 (0.063), 4.55, C [4.30: C] | — |
| arm 1 − rule 1, S2 (seeds 0–9) | 7 | 2.45 | +0.753 (0.146), 5.14, C [4.30: C] | +0.441 (0.116), 3.80, C [4.30: W] | — |
| arm 1 − rule 2, S2 (seeds 0–9) | 5 | 2.78 | +0.394 (0.154), 2.56, W [4.30: W] | +0.460 (0.140), 3.29, C [4.30: W] | **W → C** |
| arm 1 − rule 3, S2 (seeds 0–9) | 10 | 2.26 | +0.282 (0.051), 5.58, C [4.30: C] | −0.061 (0.044), 1.38, N [4.30: N] | **C → N**; sign reverses |
| arm 1 − rule 4, S2 (seeds 0–9) | 10 | 2.26 | +0.730 (0.048), 15.26, C [4.30: C] | +0.391 (0.045), 8.68, C [4.30: C] | — |
| arm 1 − rule 5, S2 (seeds 0–9) | 10 | 2.26 | +0.614 (0.059), 10.40, C [4.30: C] | +0.135 (0.046), 2.93, C [4.30: W] | — |
| arm 1 − rule 1, S3 (seeds 0–9) | 10 | 2.26 | +0.685 (0.082), 8.36, C [4.30: C] | +0.555 (0.060), 9.23, C [4.30: C] | — |
| arm 1 − rule 2, S3 (seeds 0–9) | 9 | 2.31 | +0.744 (0.094), 7.95, C [4.30: C] | +0.643 (0.041), 15.61, C [4.30: C] | — |
| arm 1 − rule 3, S3 (seeds 0–9) | 10 | 2.26 | +0.703 (0.047), 14.82, C [4.30: C] | +0.212 (0.040), 5.31, C [4.30: C] | — |
| arm 1 − rule 4, S3 (seeds 0–9) | 10 | 2.26 | +0.912 (0.052), 17.61, C [4.30: C] | +0.428 (0.046), 9.33, C [4.30: C] | — |
| arm 1 − rule 5, S3 (seeds 0–9) | 10 | 2.26 | +0.878 (0.036), 24.56, C [4.30: C] | +0.295 (0.032), 9.17, C [4.30: C] | — |
| stand-in (a) − arm 2, S1 (seeds 0–2) | 3 | 4.30 | −0.386 (0.145), 2.66, W | −0.259 (0.118), 2.19, W | — |
| stand-in (b) − arm 2, S1 (seeds 0–2) | 3 | 4.30 | −0.043 (0.102), 0.42, N | −0.041 (0.098), 0.42, N | — |
| stand-in (b) − arm 2, S2 (seeds 0–2) | 2 | 4.30 | −0.697 (0.099), 7.06, C | −0.410 (0.102), 4.03, W | **C → W** |

*Changes between the two signals (the list asked for):*
- **E26 verdict, 1 of 30 cases: rule 1, S3, PASS → FAIL.** Under the 7-day signal 5 of 10 runs meet all three, and
  "more than half" needs 6. Under the 28-day signal 9 of 10 do.
- **E24 grade, 10 of 30 comparisons:**
  - arm 2 − rule 3, S1: W → N; arm 2 − rule 4, S1: C → W; arm 2 − rule 5, S1: C → N;
  - arm 2 − rule 1, S2: C → W; arm 2 − rule 2, S2: C → N (n = 2); arm 2 − rule 5, S2: C → N;
  - arm 1 − rule 3, S1: C → N; arm 1 − rule 3, S2: C → N;
  - arm 1 − rule 2, S2: W → C (n = 5). This is the only grade that rises;
  - stand-in (b) − arm 2, S2: C → W (n = 2).
- **Nothing else changes.** Among the unchanged:
  - arm 2 − arm 1 is N in S1 and S2 under both signals;
  - arm 1 − every rule in S3 is C under both;
  - arm 2 − rules 1 and 2 in S1 are C under both;
  - in S1, stand-in (a) − arm 2 is W and stand-in (b) − arm 2 is N under both.

*Information, not in the list:*
- **Arm 2 − rule 3, S2 reverses sign without changing grade:** C under both signals, +0.271 with the 28-day signal
  and −0.213 with the 7-day signal (n = 3).
  - Two other comparisons change sign: arm 2 − arm 1, S1 (N under both) and arm 1 − rule 3, S2 (C → N, listed
    above).
- **Grade totals over the 30:** 28-day 24 C / 3 W / 3 N; 7-day 17 C / 4 W /
  9 N.
- **Under the 4.30 reading for seeds 0–9** (information), four grades change:
  - arm 1 − rule 3, S1 and S2: C → N, as above;
  - arm 1 − rule 1, S2 and arm 1 − rule 5, S2: C → W.
  - Arm 1 − rule 2, S2 is W under both signals, so the one rise disappears.
- **E24 against the 7-day signal, compared with the 28-day signal:**
  - lower for arm 1 (S1–S3), arm 2 (S1, S2), rule 1 (S1, S3), Qwen rule 2 (S1–S3), stand-in (b) (S1, S2), C43 and
    C39 rule 2;
  - higher for rules 3, 4 and 5 in every scenario, rule 1 S2, stand-in (a) S1 and C54 (+0.759 → +0.881; its agents
    read the 7-day signal).
- **Best lags under the 7-day signal:**
  - Every arm-1 best lag moves later: S1 +7 → +16, S2 +13.5 → +21.5, S3 +6 → +18.5.
  - Every rule 3–5 best lag moves toward 0 by 8.5 to 12 days (for example rule 3 S1 −23 → −11), except rule 4 S2,
    which stays at −42, the edge of the window.
  - Arm 2's best lags move from −7 to +3 (S1) and from 0 to +4 (S2).
  - Rule 1's best lag sits at or next to +42 in S1 and S3 under both signals, again at the window's edge.
- **[Fact, arithmetic]** The 28-day mean of the days before today has a mean age of 14.5 days, and the 7-day mean 4
  days: 10.5 days apart. [Speculation, medium] The arm-1 and rule 3–5 shifts (8 to 12.5 days) are about that size,
  so the 7-day signal may mostly move the same response earlier in time rather than change it. Arm 2's smaller shift
  in S2 does not fit as well. Not tested here.
- **Rule 2 and the ceilings, as stated before running:**
  - C39 rule 2 meets (iii) in 0/30 runs in each scenario under both signals, and the ceilings meet (ii) in 0/30.
    All FAIL under both, as they had to.
  - Qwen rule 2 also fails under both: (iii) is met in 3, 0 and 3 runs of 10 (S1–S3).
- **Not decided here:** which signal the report's E24 and E26 should use. The N = 15,000 agents read the 7-day
  signal; E24 and E26 were defined on the 28-day signal. This is a design question for Max (CLAUDE.md).
  *Note 13 Dec 2026:* decided by Max: report both signals side by side, neither as the main one
  (A84).

*Predictions vs outcome:*
- Every rebuild accepted — **as predicted**, once my ceiling check was corrected (19:50 note).
- C43 and C54 PASS with the 7-day signal — **as predicted** (10/10 runs each meet all three).
- Every should-FAIL case fails with both signals — **as predicted**.
- Arm 1 passes S1–S3 with the 7-day signal, and arm 2 S1 and stand-in (b) S1 still pass — **as predicted**.
- No E26 verdict changes — **wrong:** rule 1 S3 goes PASS → FAIL. It was one of the two cases named as likeliest
  to change.
- 7-day E24 lower than 28-day for arm 1 and arm 2, and higher for rules 3, 4 and 5 — **as predicted**, in every
  scenario.
- At least 3 of the 30 comparisons change grade — **as predicted** (10).
  - Among those named as likeliest, these changed: arm 2 − rules 3, 4, 5 in S1; arm 2 − rule 5 in S2; arm 1 −
    rule 3 in S1 and S2.
  - These did not: arm 2 − rule 3 in S2 (C kept, sign reversed), arm 2 − rule 4 in S2, and arm 1 − rules 4 and 5 in
    S1–S3. Arm 1 − rule 5 S2 changes only under the 4.30 reading.
  - Four changes lie outside the named set: arm 2 − rule 1 S2, arm 2 − rule 2 S2, arm 1 − rule 2 S2 and stand-in
    (b) − arm 2 S2.

*Note 16 Dec 2026 (the text above is unchanged):* **C87's two arm-2 rows with n = 2 were graded against 4.30;
C89's grading uses t(0.975, n − 1), which is 12.71 at n = 2.**
- **Stand-in (b) − arm 2, S2:** with the 28-day signal (7.06 SE) it is **weak, not clear**. With the 7-day signal
  (4.03 SE) it stays weak. So this comparison no longer changes grade between the two signals.
- **Arm 2 − rule 2, S2:** with the 28-day signal (22.35 SE) it **stays clear**. With the 7-day signal (1.17 SE) it
  stays "no evidence"; its change C → N stands.
- Under this grading, C87's list holds 9 grade changes, not 10, and the 28-day grade totals become 23 C / 4 W / 3 N.
  A84's example "10 of the 30 E24 grades" reads 9 under this grading.

**C88 — Arm 2, S3: setup, tests, request estimate and caps (A85). [Measured facts, except where labelled.]**
Written 16 Dec 2026, before any S3 request. No API calls; the key was not read. No S3 result of any arm was computed or
printed: the estimate prints request counts only, and no file under `results/arm2/S3_*` exists.
- *Runs:* arm 2, **S3, seeds 0–2**, set up exactly as S2 (C75) with **R0 = 3 and T_H = 28** (Scenario_Spec §3):
  `py -3.14 experiments/step18_arm2_run.py --run --scenario S3 --n 15000 --seed <k> --cap <cap>`, folder
  `results/arm2/S3_N15000_seed<k>`, answer keys `S3|15000|<k>|…` (A80). Nothing else changes: frozen v2 prompt,
  A79 sampling settings, m = 3 (A78/A81/A82), p = 0.3, A55 stop, 600 days.
- *Runner change, plumbing only:* `SCENARIOS` gains `"S3": dict(R0=3.0, T_H=28.0)`, so `--scenario` accepts S3; the
  docstring and the comment citing C75's drop are updated. The decision logic, prompt and sampling are untouched.
- *Model check:* `experiments/step20_model_check.py --check S3` writes a third check to `results/arm2/model_check_S3/`
  with the same 20 prompts, client, comparison and cap of 25. Its go/no-go rule is C68's, exactly as C77 applied it to
  the S2 check: (1) 20/20 replies valid first time with no reasoning text; (2) prompt token counts equal the pilot's,
  20/20; (3) the shifts in mean A and in mean A + B each within 2 SE of 0. `--plan`: 20 requests, about $0.0011
  ($0.0013 at the cap). The S1 and S2 check files have the same SHA-256 before and after these changes.
- *Tests [Measured]:* `tests/test_arm2_runner.py` and `tests/test_model_check.py`, 38 passed, none skipped:
  - S1 seed 0 replayed from its stored answers is bit-identical to `outputs.npz` (14 arrays, values, dtypes and
    shapes), with no scenario and with `--scenario S1`;
  - the runner's `run_shared_world` arguments for S3 (and S1, S2) equal `step19.run_one`'s for arm 3 (C66): N =
    15,000, the same per-agent f_D array, seed, 600 days, 7-day window, detection 0.7, p = 0.3, A55 stop, R0 3, T_H
    28, equal to `step12.SCEN["S3"]`;
  - with every answer "normal", the runner's S3 world reproduces C55's S3 no-behaviour controls for seeds 0–2 bit for
    bit (incidence, prevalence, exposed, S, awareness signal, recovered, deaths), as S2 did;
  - a folder holding another scenario's answers is refused before any request (S1→S2, S1→S3, S2→S3, S3→S1, S3→S2);
  - S3 gets its own folders, keys and parameters; the step-4 pilot stays S1 only; S4 and lower-case names are
    refused; a `--check S3` model check writes only its own folder and leaves finished S1/S2 checks untouched.
  - Full suite: `py -3.14 -m pytest`, 35:57: 159 passed, 1 failed:
    `test_meanfield_recovery`, the known Test-2 gap (C11, E16); `src/` is not changed here.
- *Estimate, C75's method:*
  - **Stand-in recovered [Measured].** C75's cost-check stand-in (resampled answers of arm-2 S1 seed 0; equal
    weights, k = 20; 10 repeats per seed; no network) was scratch code and was lost when the session's scratch folder
    was cleared. Its code was recovered unchanged from the session transcript into
    `experiments/step27_s3_estimate.py`; only diagnostics that never touched the counts were dropped. Before use it
    reproduced, exactly, the answer pool of 4 Dec (seed-0 replay: 1,358,427 decisions, 768,282 answers, last asking
    day 466, 395,757 distinct questions) and the recorded counts (mean, SD, minimum and maximum of 10 repeats) for S1
    seeds 0–2 (549,894 / 626,355 / 612,302) and S3 seed 0 (510,256, run on 4 Dec). S3 seeds 1–2 are new.
  - **Scaling:** S1 real / stand-in 1.397 / 0.933 / 1.299, pooled **1.2009** (2,147,800 / 1,788,551). Cost at S1's
    measured **$0.00005365 per request** ($0.15 / $0.47 per M, C57/C72); time at S1's **9.44 requests per second**.
  - **Caps (Max, 16 Dec 2026): max(1,500,000, 2 × the seed's estimate).**

| S3 seed | stand-in requests, mean (SD; range), n = 10 | estimate (× 1.2009) | cost | time | cap | cost / time at the cap |
|---|---|---|---|---|---|---|
| 0 | 510,256 (26,570; 464,068–554,521) | **612,747** | $32.87 | 18.0 h | **1,500,000** | $80.47 / 44.1 h |
| 1 | 643,137 (154,415; 496,886–929,502) | **772,318** | $41.43 | 22.7 h | **1,544,636** | $82.87 / 45.4 h |
| 2 | 513,868 (34,765; 433,912–556,818) | **617,084** | $33.11 | 18.2 h | **1,500,000** | $80.47 / 44.1 h |
| **S3** | | **2,002,149** | **$107.41** | **58.9 h** | 4,544,636 | $243.82 / 133.7 h |

  - Scaled by the largest S1 ratio (1.397), no repeat in any seed exceeds its cap (0/10 each).
  - *Information:* this estimator's S2 record (C77, C78, C80): real / scaled estimate = 0.72 / **5.19** / 0.50. S2
    seed 1 ran 1,246,135 requests against an estimate of 240,194. A run reaching its cap pauses and can be resumed
    with a higher cap (C65).
  - *Information:* the runner's `--plan` stub dry runs for S3 (m = 3 calls): stub 10/60/30 278,066 / 269,568 /
    274,002 and stub 40/50/10 638,014 / 198,262 / 448,558 for seeds 0 / 1 / 2.
  - Outputs: `results/arm2/estimate_S3/` (`estimate.log`; `standin_counts.json` SHA-256
    `40b12b675ca9ec20515a73cf4e63d1ccf08466963224c7e3a4a432a240bb5aed`; `estimate.json`). Only request counts were
    kept from the stand-in's S3 worlds.
- *Budget:* A85 sets no dollar figure. [Estimate, not a measurement] S3 at the estimate $107.41; all three at their
  caps $243.82 (pay-as-you-go equivalents; Token Plan Credits: not available).
- *Blinding until the S3 analysis plan is registered:* the runner writes final S, peak prevalence, peak day and total
  infected to `summary.json` at the end of each run, and `--summary` prints them. Neither is read or printed until the
  plan is in the register. Completion entries record requests, cost, hours, retries, invalid replies and fallbacks
  only, as C69 and C77.


*Operational note, 17 Dec 2026 (Max reported the completion; figures from the ledger and the console log only;
blinding kept: `summary.json`, `outputs.npz`, `--summary` and the console's asked counts were not opened, printed or
used). [Measured facts.]*
- **S3 model check:** sent 16 Dec 2026, 02:08:05–02:08:07 (+08:00), before seed 0.
  - 20 requests, all HTTP 200;
  - 6,301 input and 265 output tokens = $0.0011;
  - scored GO (C68's rule, as cited in C89);
  - `results/arm2/model_check_S3/run.json` SHA-256 `0c6d501ebd7861ca99bb431aa0d25a4c46e45b53985fc2f37680257ba0e2f78a`.
- **Seed 0: COMPLETE.** `--run --scenario S3 --n 15000 --seed 0 --cap 1500000`, one session, first request 16 Dec
  2026 02:09:50, last reply 23:45:47 (+08:00). Console: "COMPLETE; requests in ledger 747955 (+747955 this
  session); answers stored 747954; wall 77757s".
  - **Requests: 747,955 in the ledger (cap 1,500,000), 747,954 answers stored.**
    - The one extra is a request that got HTTP 429 (RateLimitError; ledger id 244,614, 16 Dec 09:02:15) and was
      re-sent by the client's transport retry, which got a valid reply.
    - 1 key has two ledger lines (error, then valid); 0 keys were re-sent after a valid answer.
    - Every request id has a recorded response, and every answer key starts `S3|15000|0|` (A80).
  - **Replies:**
    - all 747,954 valid at the first attempt (A64); invalid replies 0; A61 retries 0;
    - **fallbacks 0** (the "fallbacks applied" field summed over the console's 449 day lines);
    - HTTP errors: the one 429 above, nothing else;
    - finish "stop" on all; reasoning text 0 characters; model served "qwen3.8-flash"; cached input tokens 0.
  - **Cost (pay-as-you-go equivalent):**
    - 236,047,965 input and 10,026,696 output tokens (315.59 and 13.41 per reply);
    - **$40.12** at $0.15 / $0.47 per M (C57), $30.50 at $0.113 / $0.382 per M (Max's prices, C77);
    - the 429 request returned no token counts;
    - Token Plan Credits: not available.
  - **Time: 77,757 s (21.60 h)**, 9.62 requests per second.
  - **Against this entry's estimate:**
    - requests 747,955 against 612,747 (× 1.221);
    - cost $40.12 against $32.87 (× 1.221; $0.00005364 per request against S1's $0.00005365);
    - time 21.6 h against 18.0 h (9.62 against 9.44 requests per second).

*Operational note, 17 Dec 2026, seed 1 (Max reported the completion; figures from the ledger and the console log only;
blinding kept as for seed 0). [Measured facts.]*
- **Seed 1: COMPLETE.** `--run --scenario S3 --n 15000 --seed 1 --cap 1544636`, one session, first request 17 Dec
  2026 00:12:36, last reply 15:15:39 (+08:00). Console: "COMPLETE; requests in ledger 516256 (+516256 this
  session); answers stored 516256; wall 54183s".
  - **Requests: 516,256 in the ledger (cap 1,544,636), 516,256 answers stored. No gap:** every request got a valid
    answer on its first send.
    - No key has two ledger lines; every request id has a recorded response; every answer key starts
      `S3|15000|1|` (A80).
  - **Replies:**
    - all 516,256 valid at the first attempt (A64); invalid replies 0; A61 retries 0;
    - **fallbacks 0** (the "fallbacks applied" field summed over the console's 315 day lines);
    - **HTTP errors 0** (all 200);
    - finish "stop" on all; reasoning text 0 characters; model served "qwen3.8-flash"; cached input tokens 0.
  - **Cost (pay-as-you-go equivalent):**
    - 162,874,012 input and 6,924,523 output tokens (315.49 and 13.41 per reply);
    - **$27.69** at $0.15 / $0.47 per M (C57), $21.05 at $0.113 / $0.382 per M;
    - Token Plan Credits: not available.
  - **Time: 54,183 s (15.05 h)**, 9.53 requests per second.
  - **Against this entry's estimate:**
    - requests 516,256 against 772,318 (× 0.668);
    - cost $27.69 against $41.43;
    - time 15.05 h against 22.7 h.
  - **S3 so far (seeds 0–1):** 1,264,211 requests, $67.81, 36.65 h. The pooled ratio of real to estimated requests
    is × 0.913.

*Operational note, 18 Dec 2026, seed 2 (Max reported the completion; figures from the ledger and the console log only;
blinding kept as for seeds 0 and 1). [Measured facts.]*
- **Seed 2: COMPLETE.** `--run --scenario S3 --n 15000 --seed 2 --cap 1500000`, one session, first request 17 Dec
  2026 23:17:58, last reply 18 Dec 15:04:40 (+08:00). Console: "COMPLETE; requests in ledger 524477 (+524477 this
  session); answers stored 524477; wall 56802s".
  - **Requests: 524,477 in the ledger (cap 1,500,000), 524,477 answers stored. No gap.** No key has two ledger
    lines; every request id has a recorded response; every answer key starts `S3|15000|2|` (A80).
  - **Replies:** all valid at the first attempt (A64); invalid replies 0; A61 retries 0; **fallbacks 0** (summed over
    the console's 306 day lines); **HTTP errors 0**; finish "stop" on all; reasoning text 0 characters; model served
    "qwen3.8-flash"; cached input tokens 0.
  - **Cost (pay-as-you-go equivalent):** 165,443,843 input and 7,031,907 output tokens (315.45 and 13.41 per reply) =
    **$28.12** at $0.15 / $0.47 per M (C57), $21.38 at $0.113 / $0.382 per M.
  - **Time: 56,802 s (15.78 h)**, 9.23 requests per second.
  - **Against this entry's estimate:** requests 524,477 against 617,084 (× 0.850); cost $28.12 against $33.11; time
    15.8 h against 18.2 h.

| S3 (operational totals) | requests | estimate | ratio | $0.15 / $0.47 | $0.113 / $0.382 | wall time |
|---|---|---|---|---|---|---|
| seed 0 | 747,955 | 612,747 | 1.221 | $40.12 | $30.50 | 21.60 h |
| seed 1 | 516,256 | 772,318 | 0.668 | $27.69 | $21.05 | 15.05 h |
| seed 2 | 524,477 | 617,084 | 0.850 | $28.12 | $21.38 | 15.78 h |
| **S3** | **1,788,688** | 2,002,149 | **0.893** | **$95.93** | **$72.93** | **52.43 h** |

- **The S3 blinding ends when this note is pushed (Max, 18 Dec 2026).** No S3 arm-2 result was opened before it.

**C89 — Arm 2, S3: PRE-REGISTERED analysis (Max, 16 Dec 2026). PRE-REGISTRATION, written 16 Dec 2026 while S3
seed 0 was running. Seen so far: request counts and console progress lines only; no S3 result of arm 2 or of an S3
stand-in had been computed or read.** No API calls. Claude Code has not opened anything under
`results/arm2/S3_N15000_seed*`.

*Already known, for transparency:*
- **S3 results of the other arms:** arm 1's (C55, seeds 0–9: pass marks, measures, caution), the five Qwen rules'
  (C66, seeds 0–9), the S3 no-behaviour controls (C55), and arm 1's and the rules' E24 and E26 in S3 under both death
  signals (C87).
- **Checked while writing this entry, from C55's cache:** the S1 and S3 controls of seeds 0–2 are bit-identical in
  incidence, prevalence, exposed, S and recovered. Only deaths and the awareness signal differ. This is the basis of
  Part A's first prediction.
- **C88's cost-check stand-in:** this is a different stand-in (nearest-neighbour resampling of arm-2 S1 seed 0's
  answers). It was run in S3 for request counts only; no infection, caution or death figure from it was printed or
  kept.
- **The S3 model check (C88 setup; scored GO on 16 Dec):** 20 pilot prompts, no S3 world data.
- **Arm 2's S1 and S2 results and their analyses:** C73, C74 (stand-in (b) in S1), C76/C81 (stand-in (b) in S2),
  C82, C83 (fixed window), C87. Part D's S1 + S2 values are in C81: slope +0.0147 per weekly death, caution 0.7196
  at zero.

*Grading, all parts:*
- C70's rules, with the "clear" bar set by the number of usable runs n (runs on which the statistic is defined).
- Within 2 SE gives no evidence either way; it does not show equality.
- Beyond 2 SE but not beyond t(0.975, n − 1) is **weak** evidence; beyond it is **clear** evidence.
  - t = 4.30 at n = 3 and 12.71 at n = 2. With 1 usable run a statistic is not graded.
  - Seeds 0–9 information rows use t(0.975, n − 1), which is 2.26 at n = 10, as C73 and C81 did.
- SE = SD/√n of the per-seed values, or of the paired per-seed differences.
- Pass marks keep their own definitions: pass mark (a) is A28/A31's "> 2 SEM", and E26 is C50's rule.
- Every statistic is reported with its denominator.

**Part A — Main test: timing.** S3 changes only when deaths happen (C27).
- *Measure:* for each run, caution averaged over **days 0–60**, all days, a fixed window as in C82–C83.
  - Caution is C66's: C39's for arm 2, stand-in (b) and the rules (precautions + stay home among S + E deciders;
    `step19.make_record`), and C55's S^B share of S + E for arm 1.
  - Days with no deciders are skipped and counted.
- *Δ(s)* = S3 minus S1 for the same seed s. Report each seed's Δ, then mean Δ, SE and |mean|/SE, graded.
- *Arms:*
  - **Stand-in (b)**, seeds 0–2, built exactly as in C76: C74's pool (arm 2's S1 answers given at a zero 7-day
    death figure, seeds 0–2), C74's cells, and its own stream (seed, 74). Only R0 and T_H change. The S1 runs are
    C74's. `experiments/step22_noreaction.py` gains S3 in its scenario option, plumbing only.
  - **Arm 1**, seeds 0–2: the positive control. Seeds 0–9 as information.
  - **Arm 2**, seeds 0–2.
  - **Rules 1–5**, seeds 0–9: information.
- *Information:* the same Δ with days 0–120. A plot of S3 − S1 caution by day (days 0–200, mean over seeds) for
  each arm.
- *Predictions [Speculation]:*
  - **Stand-in (b):** its S3 runs equal its S1 runs in infections and decisions, so its Δ is exactly 0 (high).
    Checked as bit-identity over all 600 days, seeds 0–9: incidence, prevalence, exposed, S, recovered, caution
    and the daily decision counts. **If not, stop and report before reading anything else.**
  - **Arm 1:** Δ negative, beyond 4.30 SE (medium). Its caution starts only after deaths, which come about two
    weeks later in S3.
  - **Arm 2:** |Δ| below 0.05 and within 2 SE of zero (medium); if anything, slightly negative (low).
- *Reading rule:* arm 2's Δ is read only if arm 1's is beyond 2 SE in the predicted direction (negative).
  Arm 2's mean Δ is also reported as a share of arm 1's (mean Δ_arm2 / mean Δ_arm1, seeds 0–2).

**Part B — Standard measures, as C81 did for S2,** with C73/C81's code (step21's measures through step23,
which gains S3 in its scenario option, plumbing only):
- pass mark (a) against the S3 control (C55's same-seed controls);
- peak reduction, final S and stretch;
- E24 and E26 under both death signals (A84; C87's code for the 7-day signal);
- arm 2 against arm 1 and rules 1–5, paired on seeds 0–2.
- *Predictions [Speculation]:*
  - pass mark (a) passes (high);
  - arm 2's peak reduction is within 10 points of its S1 value, 84.9% (medium);
  - E26 passes under both signals (medium).

**Part C — Placebo comparison.**
- *Stand-in (b) in S3, seeds 0–9:* E24 and E26 under both signals.
- *Paired comparisons, seeds 0–2:* stand-in (b) − arm 2 on E24, under both signals; arm 2 − stand-in (b) on peak
  reduction and on final S.
- **By Part A's logic, the stand-in's S3 caution equals its S1 caution, so its result is not independent of C74.
  The new information is arm 2's side.**
- *Predictions [Speculation]:*
  - stand-in (b) passes E26 under both signals (high);
  - stand-in (b) − arm 2 on E24 is within 2 SE under both signals (medium);
  - arm 2 beats stand-in (b) on peak reduction and final S, beyond 2 SE (medium-high).

**Part D — Answer-level slope, as in C76 (point 3) and C81, on S3's stored answers (seeds 0–2).**
- *Data:* each stored answer counted once. Prompt fields are recovered by replaying each run from its stored
  answers (0 requests); **the replay must reproduce `outputs.npz` bit for bit.**
- *Outcome:* stated caution, i.e. the answer's stay-home share plus its precautions share.
- *Predictor:* x, the weekly deaths figure as shown in the prompt.
- *Model:* OLS with a fixed effect for each current action × age band cell (30 cells). The slope's SE is CR1,
  clustered by seed (3 clusters), graded against 2 SE and 4.30 SE.
- *Also reported:*
  - stated caution at zero deaths: the raw mean of answers with x = 0, with its count;
  - the slope with the prompt's other numbers added: the previous week's figure, cumulative deaths, social
    norm, day, occupation flexibility and response efficacy.
  - Information: C76's level contrast, x = 0 against the highest-death tenth.
- *Caveat:* with 3 clusters the SE is fragile.
- *Predictions [Speculation]:*
  - slope +0.010 to +0.025 per weekly death (medium);
  - zero-death caution 0.70–0.74 (medium-high);
  - with the other numbers added, the slope shrinks but stays positive (medium).

*Order of work:*
- After this entry is committed, Claude Code may compute and report the parts that do not use arm 2's S3 runs:
  stand-in (b) in S3 (Part A's first prediction and Part C's stand-in rows) and arm 1's and the rules' Δ.
- Arm 2's S3 `summary.json` and `outputs.npz` are not opened until all three seeds have finished.
- Then Parts A–D run with C81's code and are reported against each prediction above.

*Results, part 1 (computed before any arm-2 S3 data was opened), 16 Dec 2026. [Measured facts, except where
labelled.]*
- *Source:* `experiments/step28_s3_arm2.py --pre`, output in `results/arm2/s3_plan/pre.{log,json}`.
- *Stand-in (b)'s S3 runs:* `experiments/step22_noreaction.py --sim --scenario S3` (10 runs, seeds 0–9).
- Arm 1's and the rules' runs are C55's and C66's caches.
- Nothing under `results/arm2/S3_N15000_seed*` was opened, and no API call was made.

**Part A, first prediction: stand-in (b) in S3 against its S1 runs (C74), seeds 0–9, all 600 days.**
- Bit-identical in all 10 runs: incidence, prevalence, exposed, S, recovered, caution, stay-home share and wave count
  (m1).
- Different in all 10 runs: only H, deaths and the awareness signal, which is what T_H = 28 should change.
- Total decisions and total answers drawn are equal in 10/10 runs.
- **Deviation from C89's wording:** stand-in runs do not store daily decision counts. Only the totals were compared,
  not the counts day by day.
- Δ is exactly 0 in every run and in both windows (SE 0, so not graded).
- **Prediction (Δ exactly 0): holds.**

**Part A: arm 1 and the rules.**
- Mean caution over the window, all days; Δ = S3 − S1, same seed.
- No run had a day without deciders in either window (0 days skipped).
- The "clear" bar is 4.30 at n = 3 and 2.26 at n = 10.

| Arm, seeds (role) | Days 0–60: mean Δ ± SE (n) | \|mean\|/SE → grade | Days 0–120 (information): mean Δ ± SE (n) | \|mean\|/SE → grade |
|---|---|---|---|---|
| arm 1, 0–2 (positive control) | −0.0831 ± 0.0591 (3) | 1.41 → no evidence either way | −0.0371 ± 0.0336 (3) | 1.11 → no evidence either way |
| arm 1, 0–9 (information) | −0.0480 ± 0.0175 (10) | 2.74 → clear | −0.0197 ± 0.0098 (10) | 2.00 (2.005) → weak |
| rule 1, 0–9 (information) | −0.0009 ± 0.0003 (10) | 3.13 → clear | −0.0066 ± 0.0011 (10) | 6.04 → clear |
| rule 2, 0–9 (information) | +0.0001 ± 0.0001 (10) | 0.81 → no evidence either way | +0.0001 ± 0.0002 (10) | 0.75 → no evidence either way |
| rule 3, 0–9 (information) | −0.0001 ± 0.0002 (10) | 0.58 → no evidence either way | +0.0001 ± 0.0003 (10) | 0.33 → no evidence either way |
| rule 4, 0–9 (information) | −0.0000 ± 0.0002 (10) | 0.02 → no evidence either way | +0.0002 ± 0.0004 (10) | 0.60 → no evidence either way |
| rule 5, 0–9 (information) | −0.0078 ± 0.0054 (10) | 1.45 → no evidence either way | −0.0043 ± 0.0034 (10) | 1.28 → no evidence either way |

- Arm 1's per-seed Δ for seeds 0–2:
  - days 0–60: −0.2013 / −0.0249 / −0.0231;
  - days 0–120: −0.1042 / −0.0017 / −0.0055.
- **Prediction (arm 1's Δ negative, beyond 4.30 SE): fails.**
  - The sign is right.
  - Seeds 0–2: −0.0831 ± 0.0591, 1.41 SE, no evidence either way.
  - Seeds 0–9 (information): −0.0480 ± 0.0175, 2.74 SE, clear.
  - So the reading rule's condition (arm 1 beyond 2 SE, negative, on seeds 0–2) is not met; see the note below.
- Arm 2's Part A row and the plot of S3 − S1 caution by day wait for arm 2's runs.

**Part C: stand-in (b) in S3, seeds 0–9, with C87's code.**
- Check: the 7-day signal rebuilt from deaths equals the world's stored signal on every active day.

| Death signal | E24 mean DR (runs defined) | E26: runs meeting (i), (ii), (iii), all | E26 verdict | Max-lag DR mean (best-lag median) |
|---|---|---|---|---|
| 28-day | +0.723 (10/10) | 10, 10, 10, 10 of 10 | PASS | +0.830 (−18.5 d) |
| 7-day | +0.682 (10/10) | 10, 10, 10, 10 of 10 | PASS | +0.742 (−9 d) |

- **Prediction (stand-in (b) passes E26 under both signals): holds.**
- By Part A's identity these rows are not independent of C74 (as C89 states).
- The paired comparisons with arm 2 wait for arm 2's runs.

**Information, requested by Max with the note below: why arm 1's Δ is large in seed 0 and small in seeds 1–2. Not
graded.**
- *Source:* `experiments/step28_s3_arm2.py --info`, output in `results/arm2/s3_plan/info_arm1_timing.{log,json}`.
- *Data:* arm 1 (7-day signal, N = 15,000), C55's cache.
- *Columns:*
  - "First death" is the first day with a realised death. Reported = 0.7 × realised (A25, plain multiplier), so this
    is also the first reported death.
  - "Reported by day 60" covers days 0–60.
  - Caution is C55's S^B share of S + E.

| Seed | First death S1 → S3 (shift) | Reported deaths by day 60, S1 / S3 | Caution day 30, S1 / S3 | Caution day 45, S1 / S3 | Caution day 60, S1 / S3 | Δ days 0–60 |
|---|---|---|---|---|---|---|
| 0 | 10 → 31 (+21 d) | 42.0 / 43.4 | 0.6487 / 0.0000 | 0.9323 / 0.8663 | 0.9578 / 0.9576 | −0.2013 |
| 1 | 17 → 17 (0) | 53.2 / 33.6 | 0.3231 / 0.2945 | 0.9225 / 0.8947 | 0.9576 / 0.9558 | −0.0249 |
| 2 | 20 → 20 (0) | 37.8 / 26.6 | 0.5470 / 0.4374 | 0.9246 / 0.9108 | 0.9587 / 0.9514 | −0.0231 |
| 3 | 18 → 18 (0) | 32.2 / 32.2 | 0.4095 / 0.3017 | 0.9275 / 0.8777 | 0.9488 / 0.9472 | −0.0413 |
| 4 | 30 → 30 (0) | 43.4 / 26.6 | 0.0000 / 0.0000 | 0.8819 / 0.8169 | 0.9553 / 0.9476 | −0.0186 |
| 5 | 19 → 19 (0) | 33.6 / 26.6 | 0.3645 / 0.3645 | 0.9188 / 0.9019 | 0.9541 / 0.9509 | −0.0079 |
| 6 | 19 → 19 (0) | 24.5 / 21.7 | 0.4643 / 0.3639 | 0.8850 / 0.8388 | 0.9463 / 0.9415 | −0.0468 |
| 7 | 16 → 20 (+4 d) | 32.9 / 30.8 | 0.5054 / 0.3874 | 0.9148 / 0.8988 | 0.9554 / 0.9569 | −0.0520 |
| 8 | 26 → 26 (0) | 39.2 / 30.8 | 0.4600 / 0.2987 | 0.9155 / 0.9023 | 0.9631 / 0.9589 | −0.0307 |
| 9 | 24 → 24 (0) | 49.7 / 32.9 | 0.4407 / 0.3077 | 0.9282 / 0.9058 | 0.9615 / 0.9620 | −0.0337 |

*What the table shows:*
- **First death:** on the same day in S1 and S3 in 8/10 seeds, seeds 1 and 2 included.
  - It moves later only in seed 0 (+21 d) and seed 7 (+4 d).
- **Seed 0:** S3 has no death before day 31, so arm 1's S3 caution is still 0 on day 30 (S1: 0.6487). That onset
  delay is the visible difference. By day 60 the two are almost equal again (0.9578 / 0.9576), and seed 0's Δ
  (−0.2013) is about eight times seeds 1–2's.
- **Seeds 1–2:** arm 1 starts reacting on the same day in both scenarios.
  - S3 has fewer reported deaths by day 60 (33.6 vs 53.2; 26.6 vs 37.8).
  - S3 caution trails by 0.03–0.11 on day 30 and 0.01–0.03 on day 45, giving Δ of about −0.02.
- **Day 60:** caution is 0.94–0.96 in both scenarios in all 10 seeds. Part A's days 0–60 Δ is therefore made during
  the onset.
- **Against the prediction's reason:** C89 expected deaths to come "about two weeks later in S3". That holds for the
  bulk of deaths (fewer by day 60 in 8/10 seeds; equal in seed 3, slightly more in seed 0), but the first death moved
  in only 2/10 seeds.
- [Speculation, medium] The first death comes from the earliest exits of H. A longer T_H thins those exits but does not
  push all of them back by the 14 days that separate the mean stays. Whether S3's onset is delayed then depends on how
  early the first H exit falls in that seed. Not checked further.

*Note (Max, 16 Dec 2026), written before any arm-2 S3 data was opened.* [Decision (Max): keep the rule. Arm 2's Part A
Δ is not interpreted, because the positive control failed on seeds 0–2; its value is still reported, labelled "not
interpreted". The failure is recorded as a finding: with 3 runs this test cannot detect arm 1's built-in reaction to
deaths; with 10 runs it can (2.74 SE).] Parts B–D are unchanged.


*Results, part 2: arm 2 (computed after all three S3 seeds finished and C88's seed 2 note was pushed, f249962), 18 Dec
2026. [Measured facts, except where labelled.]*
- *Run:* `experiments/step28_s3_arm2.py --replay`, then `--score`; output in `results/arm2/s3_plan/partD_replay.log`,
  `score.{log,json}`. 0 requests.
- *Code:* Part B is C81's (`step23.parts_bcd`, which now takes the scenario), E24/E26 under both signals are C87's,
  Part D is C76/C81's regression. After the step23 change, its S2 scores and printed output are byte-identical to C81's.
- *Bar:* step23 prints grades against a fixed 4.30. `--score` grades again with the bar set by n, as C89 asks. Every
  graded comparison below has n = 3, so no grade differs.
- *Checks:*
  - run settings as C88 set them, 0 fallbacks (3/3);
  - every S3 run replayed from its stored answers reproduces `outputs.npz` bit for bit (3/3), and every stored answer is
    used once (747,954 / 516,256 / 524,477);
  - arm 1's and stand-in (b)'s Δ from this code equal part 1's exactly;
  - the 7-day signal rebuilt from deaths equals the stored signal on every active day (8 arms, seeds 0–2).

**Part A, arm 2: NOT INTERPRETED (Max's note above: the positive control failed on seeds 0–2).** Seeds 0 / 1 / 2, n = 3,
0 days without deciders:

| Window | Arm | Δ per seed | mean Δ ± SE | \|mean\|/SE → grade |
|---|---|---|---|---|
| days 0–60 | arm 2 | +0.0047 / −0.0029 / −0.0066 | −0.0016 ± 0.0034 | 0.48 → no evidence either way |
| days 0–60 | arm 1 | −0.2013 / −0.0249 / −0.0231 | −0.0831 ± 0.0591 | 1.41 → no evidence either way |
| days 0–120 (information) | arm 2 | +0.0124 / −0.0013 / −0.0019 | +0.0031 ± 0.0047 | 0.66 → no evidence either way |
| days 0–120 (information) | arm 1 | −0.1042 / −0.0017 / −0.0055 | −0.0371 ± 0.0336 | 1.11 → no evidence either way |

- Arm 2's mean Δ as a share of arm 1's: +1.9% (days 0–60); −8.3% (days 0–120, opposite sign).
- Prediction (|Δ| < 0.05 and within 2 SE of zero): holds, not interpreted.
- *Plot:* S3 − S1 caution by day, days 0–200, mean over seeds 0–2 for every arm (the rules too, so that all lines use the
  same seeds): `results/arm2/s3_plan/partA_S3_minus_S1_caution.{png,csv}`.
  - Arm 1 falls to −0.300 on day 34 and rises to +0.103 on day 149. Arm 2 stays between −0.010 and +0.019.
    Stand-in (b) is 0 on every day.
- [Fact] Unlike arm 1 and the stand-in, arm 2's S1 and S3 runs of one seed are not identical before the first death:
  each run asked the model afresh (seed 0's infections already differ on day 0). Arm 2's Δ therefore also contains
  answer-sampling noise.

**Part B — standard measures, S3 (columns as C81; arms 1 and 3 on seeds 0–2):**

| arm (n = 3) | stretch [CI] | runs > ×1.5 | peak red % | final S (SD) | attack | active d600 | waves | E24 28-day | E24 7-day | E26 28-day | E26 7-day | mean caution | C42 mark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **arm 2** | **×4.85 [4.25, 5.21]** | 3/3 | **85.9** | **0.5031 (0.0069)** | 0.497 | 0/3 | 1.67 | **+0.709** | **+0.662** | **PASS 3/3** | **PASS 3/3** | 0.779 | not met |
| arm 1 | ×1.17 [0.92, 1.33] | 0/3 | 23.3 | 0.2245 (0.0593) | 0.776 | 0/3 | 1.00 | +0.912 | +0.690 | PASS 3/3 | PASS 3/3 | 0.687 | not met |
| rule 1 | ×3.40 [3.21, 3.62] | 3/3 | 82.2 | 0.4883 (0.0357) | 0.512 | 0/3 | 1.00 | +0.392 | +0.245 | PASS 3/3 | PASS 2/3 | 0.787 | not met |
| rule 2 | ×5.07 [4.04, 6.08] | 3/3 | 98.9 | 0.9701 (0.0162) | 0.030 | 0/3 | 2.00 | +0.213 | +0.076 | FAIL 0/3 | FAIL 0/3 | 0.864 | not met |
| rule 3 | ×1.03 [1.00, 1.04] | 0/3 | 1.6 | 0.0640 (0.0047) | 0.936 | 0/3 | 1.00 | +0.132 | +0.420 | FAIL 0/3 | FAIL 0/3 | 0.023 | not met |
| rule 4 | ×1.93 [1.88, 2.04] | 3/3 | 51.4 | 0.2196 (0.0092) | 0.780 | 0/3 | 1.00 | −0.103 | +0.162 | FAIL 1/3 | FAIL 1/3 | 0.417 | not met |
| rule 5 | ×1.10 [1.08, 1.12] | 0/3 | 4.6 | 0.0895 (0.0058) | 0.911 | 0/3 | 1.00 | +0.048 | +0.422 | PASS 3/3 | PASS 3/3 | 0.034 | not met |

- E24 is defined in 3/3 runs for every arm under both signals. Seeds 0–9 for arms 1 and 3 are in the log.
- Rule 1's 7-day E26 passes here on seeds 0–2 (2/3), but C87 has it failing on seeds 0–9 (5/10).
- *Arm 2 per seed (0 / 1 / 2):*
  - stretch ×5.21 / ×4.25 / ×5.08; peak reduction 86.8 / 83.5 / 87.5%; peak I 423 / 559 / 402 on day 152 / 67 / 87;
  - final S 0.5004 / 0.4979 / 0.5109; last day with infection 448 / 314 / 305;
  - E24 28-day +0.735 / +0.715 / +0.677; 7-day +0.597 / +0.711 / +0.679; caution SD 0.071 / 0.079 / 0.081.
- **Pass mark (a), arm 2 against the same-seed S3 controls: PASS.** Peak I −2,814.3 ± 13.2 (−212 SEM); final S
  +0.4445 ± 0.0022 (+206 SEM); n = 3. Arm 1 and rules 1–5 pass too; arm 1's peak I only just on seeds 0–2 (−2.05 SEM).

*Paired on seeds 0–2, arm 2 minus X (mean, SE, |mean|/SE, grade; n = 3 everywhere; **C** clear, **W** weak, **N** no
evidence either way):*

| measure | − arm 1 | − rule 1 | − rule 2 | − rule 3 | − rule 4 | − rule 5 |
|---|---|---|---|---|---|---|
| peak reduction | +0.629 (0.117) 5.35 C | +0.037 (0.009) 4.39 C | −0.130 (0.012) 11.3 C | +0.844 (0.015) 55.8 C | +0.346 (0.024) 14.6 C | +0.813 (0.008) 102 C |
| final S | +0.279 (0.033) 8.46 C | +0.015 (0.020) 0.74 N | −0.467 (0.008) 61.2 C | +0.439 (0.001) 294 C | +0.284 (0.002) 118 C | +0.414 (0.001) 418 C |
| stretch | +3.68 (0.37) 9.83 C | +1.44 (0.20) 7.06 C | −0.22 (0.70) 0.32 N | +3.82 (0.31) 12.5 C | +2.92 (0.28) 10.3 C | +3.75 (0.30) 12.7 C |
| E24, 28-day | −0.203 (0.018) 11.2 C | +0.318 (0.116) 2.74 W | +0.497 (0.114) 4.35 C | +0.578 (0.091) 6.34 C | +0.812 (0.069) 11.8 C | +0.662 (0.122) 5.42 C |
| E24, 7-day | −0.028 (0.026) 1.05 N | +0.418 (0.083) 5.03 C | +0.586 (0.075) 7.79 C | +0.242 (0.066) 3.66 W | +0.500 (0.072) 6.97 C | +0.241 (0.071) 3.37 W |

- *Where the two signals disagree (A84):* arm 2 − arm 1 (C against N), − rule 1 (W against C), − rules 3 and 5 (C against
  W). The 28-day comparison with arm 1 is the first clear E24 difference between arms 1 and 2 (S1 1.52 SE, S2 0.60 SE).
- *Ranks of the seven, seeds 0–2:* arm 2 is 2nd on stretch and on peak reduction (behind rule 2), and 2nd on E24 under
  both signals (behind arm 1).

| Prediction (Part B) | Result |
|---|---|
| pass mark (a) passes (high) | **Holds** |
| peak reduction within 10 points of S1's 84.9% (medium) | **Holds:** 85.9%, +1.0 points |
| E26 passes under both signals (medium) | **Holds:** 3/3 and 3/3 |

**Part C — placebo comparison, paired on seeds 0–2:**

| Comparison | per seed | mean ± SE (n = 3) | \|mean\|/SE → grade |
|---|---|---|---|
| E24 28-day, stand-in (b) − arm 2 | +0.169 / −0.047 / +0.189 | +0.104 ± 0.075 | 1.37 → no evidence either way |
| E24 7-day, stand-in (b) − arm 2 | +0.220 / −0.037 / −0.029 | +0.051 ± 0.084 | 0.61 → no evidence either way |
| peak reduction, arm 2 − stand-in (b) | +0.196 / +0.130 / +0.195 | +0.174 ± 0.022 | 8.00 → clear |
| final S, arm 2 − stand-in (b) | +0.151 / +0.152 / +0.167 | +0.157 ± 0.005 | 29.7 → clear |

- **Prediction (E24 difference within 2 SE under both signals, medium): holds.** At n = 3 this does not show that the two
  are equal.
- **Prediction (arm 2 beats stand-in (b) on peak reduction and final S, medium-high): holds,** clear on both.
- So a stand-in that cannot see deaths again passes E26, and its E24 is not separated from arm 2's. Its mean E24 is above
  arm 2's here; in S1 it was slightly below (arm 2 ahead by 0.043, 0.42 SE; C74).

**Part D — answer-level slope, S3 (1,788,687 stored answers, each counted once; 30 cells; 3 seed clusters):**

| | S3 | S1 + S2 (C81) |
|---|---|---|
| slope per death in the past week (CR1 SE) | **+0.0118 (0.0023), 5.25 SE → clear** | +0.0147 (0.0015), 9.77 SE |
| stated caution at zero deaths, raw mean | **0.7242** (768,567 answers, 43.0%; per seed 0.7220 / 0.7254 / 0.7275) | 0.7196 (2,442,510 answers, 62.3%) |
| slope with the prompt's other numbers added | +0.0089 (0.0009), 10.3 SE | +0.0120 (0.0005) |
| information: highest-death tenth − zero, raw / cell-adjusted | +0.0745 / +0.0362 (0.0019) | +0.0539 / +0.0280 (0.0027) |

- *x (the weekly figure shown):* mean 0.916, median 1, max 6; 39,692 answers on days 0–6. No undefined outcome.
- *Level contrast:* the 90th percentile of x is 2, so the top group is x ≥ 2 (351,805 answers, 19.7%, not a tenth; mean
  0.7988). In C81 it was x ≥ 1, so the two contrasts are not like for like.
- *The other numbers' coefficients:* previous week's figure +0.0020; cumulative deaths −0.00009 (1.15 SE); social norm
  −0.0005 per point; day −0.0001; occupation flexibility +0.0005 per point; response efficacy +0.0271 per point (0–10).
- With 3 clusters the SEs are fragile (C89's caveat).

| Prediction (Part D) | Result |
|---|---|
| slope +0.010 to +0.025 (medium) | **Holds:** +0.0118, near the lower end |
| zero-death caution 0.70–0.74 (medium-high) | **Holds:** 0.7242 |
| slope shrinks but stays positive with the other numbers (medium) | **Holds:** +0.0118 → +0.0089 |

*Reading:*
- [Fact] All of arm 2's C89 predictions hold; Part A's is not interpreted. C89's only failed prediction is arm 1's
  positive control (part 1).
- [Speculation, medium] Together, B–D repeat S1's picture when deaths come later. Arm 2's answers rise with the shown
  deaths, but slightly, on a level of about 0.72 that needs no deaths. Its E24 and E26 do not separate it from a
  stand-in that ignores deaths.

*Caveat, 18 Dec 2026 (Max; the text above is unchanged), on Part C:* stand-in (b)'s pool is mostly late, less cautious
answers, and arm 2 is ahead of it before any death (full caveat with numbers at the end of C74). Part C's clear differences
in peak reduction (+0.174) and final S (+0.157) mix any reaction to deaths with that timing mismatch, and are **not read as
evidence of a reaction to deaths.** Part C's E24 rows and stand-in (b)'s E26 are unaffected. Part D does not use the
stand-in.

**C90 — Thinning check: when do deaths come in S3 against S1? EXPLORATORY (Max, 16 Dec 2026; follow-up to C89's
results, part 1). Design written 16 Dec 2026 before anything in it was computed.** Free analysis batch 1 (A86 item
4), section 1. Script `experiments/step29_free_batch1.py --s1`. No API calls; no runs; nothing under
`results/arm2/S3_N15000_seed*` is opened.

*Data:* the no-behaviour controls, S1 and S3, seeds 0–9, C55's cache (`results/step7/step12_runs.npz`). C89 found
these are bit-identical in incidence, prevalence, exposed, S and recovered, so only the move from H to D differs.

*Measures, per seed and scenario:*
- the first reported death day: the first day with a realised death (reported = 0.7 × realised, A25, so the same day);
- reported deaths by days 20, 30, 40 and 60 (days 0 to d inclusive);
- the S3/S1 ratio of daily deaths over days 0–30, pooled over seeds: the sum of S3's realised deaths on days 0–30
  over all ten seeds, divided by the same sum for S1.
- *Information, to read "rises later":* the same pooled ratio over days 31–60, 61–90 and 91–120.

*Code check:* confirm from `src/shared_world.py` whether the H → D move uses per-agent random numbers that are the
same in S1 and S3.

*Predictions [Speculation] (Max):*
- the early S3/S1 ratio is near 0.5 and rises later (high);
- the first death falls on the same day in S1 and S3 in at least half the seeds (medium).

*Reading [Choice, Claude Code, fixed before computing]:*
- "near 0.5" means a days 0–30 ratio between 0.4 and 0.6;
- "rises later" means each later window's ratio is above the days 0–30 ratio;
- "at least half" means at least 5 of 10 seeds.

**C90 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step29_free_batch1.py --s1`.
- *Output:* `results/free_batch1/s1_thinning.{log,json}`.
- No runs and no API calls.

**Code check: the H → D move uses per-agent random numbers that are the same in S1 and S3.**
- The draw is `new_d = (state == H) & (rng.random(N) < p_h_to_d)` (`src/shared_world.py:286`): one uniform per agent
  per sub-step, from the disease stream.
- That stream draws N numbers for each of its five per-sub-step draws, whatever the states (lines 280–286), so the
  numbers line up between S1 and S3 whenever the earlier history is the same, and C55 found the controls' history
  bit-identical.
- An agent in H dies in S3 when u < p(28) and in S1 when u < p(14), and p(28) < p(14). So no agent dies earlier in
  S3 than in S1.
- *Implication, checked:* S3's cumulative deaths are at or below S1's on every day, in all 10 seeds (True).
- The S1 and S3 controls are bit-identical in incidence, prevalence, exposed, S and recovered (seeds 0–9), as in C89.

**Per seed** (reported = 0.7 × realised; "by day d" covers days 0 to d):

| Seed | First death S1 → S3 | Reported deaths by day 20 / 30 / 40 / 60, S1 | Same, S3 |
|---|---|---|---|
| 0 | 9 → 16 | 2.1 / 4.2 / 11.9 / 53.2 | 0.7 / 2.1 / 9.1 / 37.8 |
| 1 | 21 → 28 | 0.0 / 2.8 / 14.0 / 50.4 | 0.0 / 1.4 / 8.4 / 37.8 |
| 2 | 18 → 18 | 0.7 / 4.2 / 20.3 / 63.7 | 0.7 / 4.2 / 8.4 / 42.0 |
| 3 | 15 → 22 | 1.4 / 3.5 / 16.8 / 67.2 | 0.0 / 2.1 / 9.1 / 40.6 |
| 4 | 24 → 28 | 0.0 / 4.2 / 16.1 / 65.8 | 0.0 / 1.4 / 9.8 / 49.0 |
| 5 | 11 → 11 | 1.4 / 5.6 / 19.6 / 67.9 | 1.4 / 4.9 / 13.3 / 45.5 |
| 6 | 25 → 25 | 0.0 / 1.4 / 9.1 / 48.3 | 0.0 / 0.7 / 6.3 / 35.7 |
| 7 | 22 → 22 | 0.0 / 3.5 / 12.6 / 56.7 | 0.0 / 2.1 / 8.4 / 39.9 |
| 8 | 26 → 26 | 0.0 / 2.8 / 11.9 / 51.8 | 0.0 / 2.1 / 8.4 / 37.8 |
| 9 | 15 → 15 | 0.7 / 5.6 / 18.2 / 63.7 | 0.7 / 4.2 / 10.5 / 45.5 |
| mean | | 0.63 / 3.78 / 15.05 / 58.87 | 0.35 / 2.52 / 9.17 / 41.16 |

- The first death falls on the same day in 6 of 10 seeds. In the other 4 it is 4–7 days later in S3.

**S3/S1 ratio of realised deaths, pooled over seeds 0–9:**

| Days | S3 / S1 deaths | Ratio |
|---|---|---|
| 0–30 | 36 / 54 | 0.667 |
| 31–60 (information) | 552 / 787 | 0.701 |
| 61–90 (information) | 473 / 425 | 1.113 |
| 91–120 (information) | 180 / 65 | 2.769 |

**Predictions:**

| Prediction (Max) | Outcome |
|---|---|
| Early S3/S1 ratio near 0.5 (0.4–0.6) and rising later (high) | **Fails** on "near 0.5": 0.667 (36 of 54 deaths). It does rise in every later window. |
| First death on the same day in at least half the seeds (medium) | **Holds:** 6/10. |

- [Speculation, medium] Why 0.667 rather than 0.5:
  - S1 and S3 send the same people into H, and S3 keeps them there twice as long, so its H count builds up to about
    twice S1's.
  - The daily death count is roughly the H count / T_H, so the ratio starts near 0.5 only while the two H counts are
    still equal (the first few days in H). It climbs as S3's H count builds.
  - The 0–30 figure also rests on only 54 S1 deaths.
- *Against C89's information table (arm 1):* in the controls the first death moved in 4 of 10 seeds. Under arm 1 it
  moved in 2 of 10 (seed 0 by 21 days, seed 7 by 4). Under arm 1 the infections themselves differ between S1 and
  S3, so its first deaths are not tied seed by seed.

**C91 — Per-arm time-series figures (supervisor's request, 14 Dec 2026). EXPLORATORY, descriptive only (Max, 16 Dec
2026). Design written 16 Dec 2026 before any figure was drawn.** Section 2 of free batch 1. Script
`experiments/step29_free_batch1.py --s2`. No API calls; no runs.

*Arms:* no-behaviour control, arm 1, arm 2, rules 1–5, stand-in (b). Arm 2's S3 figures (its per-arm figure and the
S3 comparison figures) wait until all three S3 seeds have finished. The other S3 figures are drawn now and redrawn
then, so that the shared y-axes include arm 2.

*Data, all from existing caches (no new runs):*

| Arm | Source |
|---|---|
| control, arm 1 | C55's cache |
| rules 1–5 | C66's cache (`results/step19/arm3_qwen_runs.npz`) |
| arm 2, S1 and S2 | its `outputs.npz`, through `step19.make_record` as C73/C81 did |
| stand-in (b) | C74, C76 and C89's runs (`results/arm2/noreaction/runs*.npz`) |

*One figure per arm and scenario.* Three panels on a shared day axis (days 0–600), seeds 0–2 overlaid, one line per
seed:
1. people infectious (I at the end of the day);
2. the share being careful (C66's caution: C39's for arms 2–3 and the stand-in, C55's S^B share for arm 1), with the
   stay-home share as a second line for arms 2–3 and the stand-in;
3. the 7-day reported-death signal, i.e. the world's stored awareness signal, the "deaths in the past week" figure
   the prompt shows.

The y-axes are the same for every arm within a scenario.

*Comparison figures, per scenario:*
- top panel: each arm's mean caution over seeds 0–2;
- lower panel: the mean death signal, one line per arm in the same colours, because every arm has its own deaths.
- Two versions: days 0–600 and days 0–120.
- The control's caution is 0 on every day; it is drawn in the lower panel only.

*Appendix:* the per-arm figures with seeds 0–9, for every arm except arm 2.

*Format:*
- plain-English axis labels;
- every figure has a CSV of the plotted numbers beside it;
- output goes to `results/figures_c91/<scenario>/`.

*Checks before drawing:*
- every arm's series has 600 days;
- the death-signal panel equals the 7-day mean of 0.7 × deaths (`step26_methods.sig`) on every active day.

**C91 results. EXPLORATORY, descriptive. [Measured facts.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step29_free_batch1.py --s2`.
- *Log:* `results/free_batch1/s2_figures.log`.

*Checks:*
- every series has 600 days;
- the death-signal panel equals the 7-day mean of 0.7 × deaths on every active day.
- Both hold for every arm and scenario.

*Written:* 54 figures, each with a CSV of the plotted numbers, in `results/figures_c91/S1|S2|S3/`:

| Scenario | Per-arm, seeds 0–2 | Appendix, seeds 0–9 | Comparison (days 0–600 and 0–120) |
|---|---|---|---|
| S1 | 9 | 8 | 2 |
| S2 | 9 | 8 | 2 |
| S3 | 8, without arm 2 | 8 | none yet |

*Pending:*
- Arm 2's S3 figure and the S3 comparison figures wait for arm 2's S3 runs.
- The S3 per-arm figures will then be redrawn so that their shared y-axes include arm 2.

*Notes:*
- `results/` is git-ignored, so the figures are not in the repository; the script redraws them.
- Colours follow the dataviz reference palette's eight categorical slots in a fixed order: arm 1, arm 2, rules 1–5,
  stand-in (b). The control is grey.
- Seeds share their arm's colour; the stay-home share is dashed.

*Addition, 18 Dec 2026: arm 2's S3 figures (the pending items above).* `py -3.14 experiments/step29_free_batch1.py
--s2-s3`, log `results/free_batch1/s2_figures_S3arm2.log`. No runs, no requests.
- *Checks:* every S3 series, arm 2's included, has 600 days; the signal panel equals the 7-day mean of 0.7 × deaths on
  every active day. Both hold.
- *Written to `results/figures_c91/S3/`:* 19 figures with CSVs. Three are new: arm 2's per-arm figure (seeds 0–2) and the
  comparison figures for days 0–600 and 0–120. The other 16 are redrawn. C91 now has 57 figures.
- [Fact] The redrawn figures' shared y-axes are unchanged: arm 2's largest S3 values (559 infectious; a signal of 0.9 a
  day) are below the control's, which set the axes.
- *Label change:* the comparison figures' lower y-label is shortened, because it ran into the upper panel's. S1's and
  S2's comparison figures keep the old label until `--s2` is run again.

*Addition, 18 Dec 2026 (batch 7): S1's and S2's comparison figures redrawn with the shortened y-label,* so all three
scenarios match. `py -3.14 experiments/step29_free_batch1.py --s2-labels`, log `results/free_batch1/s2_figures_labels.log`.
Only those four PNGs changed; their CSVs and the other figures are byte-identical to before.

**C92 — Why the arms differ: protection over time and what-if runs. EXPLORATORY (Max, 16 Dec 2026). Design written
16 Dec 2026 before any of its runs or computations.** Section 3 of free batch 1. Script
`experiments/step29_free_batch1.py --s3a | --s3b`. No API calls.

*3a — Protection over time.*

*Definition:* for every run, protection(t) = 1 − the mean susceptibility multiplier among that day's deciders (the
S + E agents, as in C39's caution):
- stay home counts 0, precautions 0.5, normal 1;
- arm 1's careful action (S^B) counts 0.5.
- For arms 2–3, the stand-ins and W1/W2, from the stored shares: protection = 0.5 × caution + 0.5 × stay-home share.
  This is exact, because caution = precautions + stay home among S + E.

*Arm 1 and the control [Choice, Claude Code]:* their caches store only S^B, not the actions of E agents. They are
therefore re-run with C55's exact calls (seeds 0–9, S1–S3, 60 runs), protection is computed from the counts by action
for S and E, and the re-runs must equal C55's cache bit for bit.

*Checks:*
- the control gives 0 on every day;
- stand-in (a) levels off near 0.428 (0.1465 + 0.5 × 0.5630). Read as: its mean over days 15–30, seeds 0–9 in S1,
  lies between 0.41 and 0.44. By day 14 more than 99% of agents have been asked at least once (1 − 0.7^14), and
  before day 30 infection has removed few of them. Later days are reported, since infection removes normal-acting
  agents faster and can move the level there.
- on the 3b runs, which keep the full counts, the share formula equals the count formula within 1e-12.

*Report per arm and scenario (seeds 0–2, and 0–9 where they exist; mean ± SE, n):* mean protection over the days with
deciders
- (i) before the run's first reported death: days 0 to the first death day d inclusive, the days on which the
  death signal agents see is still 0;
- (ii) from day 0 to the same-seed control's peak day, inclusive;
- (iii) over all days with infection present (E + I > 0).

*Arms:* control, arm 1, arm 2 (S1, S2; S3 after its runs), rules 1–5, stand-ins (a) and (b), W1 and W2 (information).

*3b — What-if runs. Labelled what-if runs, not models of any arm.*
- *Code:* C74's stand-in code (`step22.ConstantMix`) in the shared world with p = 0.3, everyone starting normal and
  the A55 stop, exactly as stand-in (a).
- *Mixes:*
  - (A, B, C) is stand-in (a)'s exact pool mean (stay home 0.1465, precautions 0.5630, normal 0.2905 to 4 decimals,
    A + B = 0.7095).
  - c is arm 1's mean caution in that scenario (seeds 0–9, C66's averaging): S1 0.7284, S2 0.7194, S3 0.7112.

| What-if run | Stay home | Precautions | Normal |
|---|---|---|---|
| W1, "arm 1's level from day 1, precautions only" | 0 | c | 1 − c |
| W2, "the same level, with stay home" | c × A/(A + B) | c × B/(A + B) | 1 − c |

- *Checks:*
  - the mix (A, B, C) reproduces stand-in (a) (C74, S1, seeds 0–9) bit for bit;
  - the mix (0, 0, 1) reproduces the control bit for bit (S1–S3, seeds 0–9) in incidence, prevalence, exposed, S,
    recovered and deaths.
  - If a check fails, the section stops.
- *Runs:* W1 and W2 in S1–S3, seeds 0–9; stand-in (a) in S2 and S3, seeds 0–9 (they are missing).
- *Report:* peak reduction, final S and stretch (C66's code, against the same-seed control), beside arm 1, stand-ins
  (a) and (b), and arm 2 (S1 and S2, the same code as C73 and C81).
- *Decomposition, S1 and S2, on peak reduction:* the mean per-run value on seeds 0–2 for every step, so that every
  step uses arm 2's seeds; seeds 0–9 as information, with arm 2 still on 0–2.
  - The steps: arm 1 → W1 (starting early) → W2 (stay home at the same level) → stand-in (a) (level) → (b) (habits)
    → arm 2 (the rest).
  - Each step is given in points and as a share of the arm 1 → arm 2 gap.

*Predictions [Speculation] (Max), paired by seed on seeds 0–9, in each of S1–S3:*

| Prediction | Confidence | Test |
|---|---|---|
| W1 beats arm 1 on peak reduction by more than 2 SE | medium-high | W1 − arm 1 > 2 SE |
| W2 beats W1 by more than 2 SE | medium-high | W2 − W1 > 2 SE |
| W2 is within 5 points of stand-in (a) | medium | \|W2 − (a)\| < 0.05 |
| Starting early and stay home together explain more than half of the arm 1 → arm 2 gap | medium | (W2 − arm 1)/(arm 2 − arm 1) > 0.5 on seeds 0–2, S1 and S2 |

SE = SD of the paired differences / √n, n reported.

**C92 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step29_free_batch1.py --s3b`, then `--s3a`.
- *Output:* `results/free_batch1/s3b_whatif.{log,json}`, `s3a_protection.{log,json}`, the 3b runs in `s3b_runs.npz`
  and the 3a re-runs in `s3a_reruns.npz`.
- No API calls; 8 workers.

**3b checks (120 runs, 1.4 min):**
- stand-in (a)'s exact mix reproduces C74's stand-in (a) (S1, seeds 0–9) bit for bit in every stored series;
- the mix (0, 0, 1) reproduces the control bit for bit (S1–S3, seeds 0–9);
- the share formula for protection equals the count formula within 1e-12 in 120/120 runs.

**3a checks:**
- the 60 re-runs of arm 1 and the control equal C55's cache bit for bit;
- the control's protection is 0 on every day;
- stand-in (a)'s S1 protection on days 15–30 is 0.4279 (seeds 0–9; check range 0.41–0.44; expected 0.4280).
  - Later windows: 0.4305 (days 31–60), 0.4340 (61–120), 0.4278 (201–599).
  - Days 0–14 are 0.3621, while the first askings are still coming in.

**3a — mean protection per run, then mean over runs (n = 10 for seeds 0–9; arm 2 seeds 0–2, n = 3):**
- (i): days 0 up to the first death day, while the death signal is still 0;
- (ii): days 0 up to the same-seed control's peak day;
- (iii): all days with infection present.

| Arm | S1 (i) | S1 (ii) | S1 (iii) | S2 (i) | S2 (ii) | S2 (iii) | S3 (i) | S3 (ii) | S3 (iii) |
|---|---|---|---|---|---|---|---|---|---|
| control | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| arm 1 | 0 | 0.126 | 0.370 | 0 | 0.165 | 0.361 | 0 | 0.095 | 0.362 |
| arm 2 (seeds 0–2) | 0.353 | 0.457 | 0.476 | 0.384 | 0.458 | 0.477 | (after its runs) | | |
| rule 1 | 0.373 | 0.423 | 0.528 | 0.377 (n 7) | 0.457 | 0.484 | 0.374 | 0.423 | 0.520 |
| rule 2 | 0.545 | 0.586 | 0.645 | 0.501 (n 5) | 0.620 | 0.593 | 0.555 | 0.586 | 0.644 |
| rule 3 | 0.010 | 0.014 | 0.015 | 0.010 | 0.013 | 0.013 | 0.010 | 0.014 | 0.016 |
| rule 4 | 0.274 | 0.304 | 0.313 | 0.279 | 0.314 | 0.319 | 0.279 | 0.304 | 0.312 |
| rule 5 | 0 | 0.043 | 0.032 | 0 | 0.021 | 0.011 | 0 | 0.028 | 0.030 |
| stand-in (a) | 0.383 | 0.404 | 0.426 | 0.386 (n 7) | 0.413 | 0.420 | 0.387 | 0.404 | 0.426 |
| stand-in (b) | 0.322 | 0.377 | 0.437 | 0.327 (n 7) | 0.401 | 0.424 | 0.334 | 0.377 | 0.437 |
| W1 | 0.322 | 0.344 | 0.361 | 0.326 (n 8) | 0.347 | 0.354 | 0.317 | 0.336 | 0.352 |
| W2 | 0.393 | 0.415 | 0.436 | 0.385 (n 6) | 0.419 | 0.422 | 0.388 | 0.405 | 0.426 |

- In (i), a run with no death has no first death and is left out; n is shown where it is below 10. These runs are in
  S2: rule 1 3, rule 2 5, stand-in (a) 3, stand-in (b) 3, W1 2, W2 4. Arm 2's S2 (i) has n = 3.
- Full rows with SE, and seeds 0–2, are in `s3a_protection.log`.

*What 3a shows:*
- Before any death is reported, arm 1 and rule 5 give no protection (0 in every run).
  - Arm 1 cannot, because CBF's adoption rate is 0 while the signal is 0.
  - Arm 2 already gives 0.35–0.38, and so do rules 1 and 2, the stand-ins and W1/W2.
- Up to the control's peak day, arm 1 gives 0.10–0.17, against arm 2's 0.46 and W1's 0.34–0.35.
- Over all days with infection present, arm 1 (0.36–0.37) is close to W1 (0.35–0.36), which was given arm 1's mean
  caution level. So arm 1's protection is comparable in size but comes late.

**3b — measures against the same-seed control (C66 code), mean per-run value (seeds 0–9; arm 2 seeds 0–2):**

| Run | S1 peak red. | S1 final S | S1 stretch | S2 peak red. | S2 final S | S2 stretch | S3 peak red. | S3 final S | S3 stretch |
|---|---|---|---|---|---|---|---|---|---|
| arm 1 | 41.2% | 0.2803 | ×1.51 | 69.5% | 0.6646 | ×2.30 | 30.6% | 0.2434 | ×1.31 |
| W1 | 54.2% | 0.2370 | ×2.05 | 85.8% | 0.6707 | ×2.75 | 52.4% | 0.2301 | ×1.99 |
| W2 | 69.1% | 0.3316 | ×2.70 | 95.4% | 0.8712 | ×3.37 | 67.4% | 0.3179 | ×2.57 |
| stand-in (a) | 66.4% | 0.3134 | ×2.55 | 94.2% | 0.8173 | ×3.93 | 66.4% | 0.3134 | ×2.55 |
| stand-in (b) | 70.3% | 0.3443 | ×2.73 | 95.5% | 0.8673 | ×4.06 | 70.3% | 0.3443 | ×2.73 |
| arm 2 (0–2) | 84.9% | 0.4926 | ×5.18 | 97.9% | 0.9411 | ×4.62 | — | — | — |

- Stand-ins (a) and (b) have the same values in S3 as in S1. They do not see deaths, so their S3 runs equal their S1
  runs; for (b) see C89, results part 1.
- **Surprise:** W1 lowers the peak more than arm 1 in every scenario, but in S1 it ends with fewer people never
  infected (final S 0.2370 against 0.2803; S3 0.2301 against 0.2434; S2 about equal).
  - [Speculation, medium] Arm 1's caution comes near the peak, when it cuts the overshoot past the herd-immunity
    point. W1's constant level from day 1 flattens the whole curve but lets it overshoot more.

**3b predictions (Max), paired by seed, seeds 0–9, peak reduction; mean difference ± SE (n = 10), |mean|/SE:**

| Prediction | S1 | S2 | S3 | Outcome |
|---|---|---|---|---|
| W1 − arm 1 > 2 SE | +12.98 ± 3.87 points (3.36) | +16.28 ± 4.69 (3.47) | +21.81 ± 4.57 (4.78) | **holds** in all three |
| W2 − W1 > 2 SE | +14.96 ± 0.67 (22.5) | +9.58 ± 1.92 (5.00) | +14.97 ± 0.77 (19.3) | **holds** in all three |
| \|W2 − (a)\| < 5 points | +2.76 ± 0.56 | +1.19 ± 1.00 | +0.98 ± 0.37 | **holds** in all three (W2's level c is slightly above (a)'s 0.7095) |
| early + stay home (arm 1 → W2) > half of the arm 1 → arm 2 gap (seeds 0–2) | 60.7% | 96.2% | — | **holds** in S1 and S2 |

**Decomposition of the arm 1 → arm 2 gap in peak reduction (mean per-run values, seeds 0–2; seeds 0–9 as
information, arm 2 on 0–2):**

| Step | S1, seeds 0–2 | S1, seeds 0–9 (inf.) | S2, seeds 0–2 | S2, seeds 0–9 (inf.) |
|---|---|---|---|---|
| arm 1 → W1 (starting early) | +11.1 points (26.1%) | +13.0 (29.7%) | +11.7 (42.6%) | +16.3 (57.3%) |
| W1 → W2 (stay home at the same level) | +14.8 (34.6%) | +15.0 (34.2%) | +14.7 (53.5%) | +9.6 (33.7%) |
| W2 → stand-in (a) (level) | −3.6 (−8.4%) | −2.8 (−6.3%) | −0.3 (−0.9%) | −1.2 (−4.2%) |
| (a) → (b) (habits) | +4.1 (9.6%) | +3.9 (8.9%) | +0.6 (2.1%) | +1.3 (4.7%) |
| (b) → arm 2 (the rest) | +16.3 (38.2%) | +14.6 (33.4%) | +0.7 (2.6%) | +2.4 (8.5%) |
| gap (arm 1 → arm 2) | 42.7 (arm 1 42.2% → arm 2 84.9%) | 43.7 | 27.4 (70.5% → 97.9%) | 28.4 |

- In S2 arm 2 is near the 100% ceiling (97.9%), so little is left for the last steps.
- The steps depend on the order chosen; another order would split the gap differently.
- W1 and W2 are what-if runs, not models of any arm.

*Addition, 18 Dec 2026: arm 2's S3 rows. EXPLORATORY; information, because C92 made no S3 prediction that involves arm
2. [Measured facts.]* `py -3.14 experiments/step29_free_batch1.py --s3a-s3` and `--s3b-s3`, output
`results/free_batch1/s3a_protection_S3arm2.{log,json}` and `s3b_whatif_S3arm2.{log,json}`. No new runs, no requests.
- *Check:* the same code recomputed every earlier row from the saved runs, and all are unchanged (3a 68 rows; 3b 32
  measure rows, 4 decompositions, 11 predictions).

*3a, mean protection, S3, seeds 0–2 (mean ± SE, n = 3):*

| Arm | (i) up to the first death | (ii) up to the control's peak day | (iii) all days with infection |
|---|---|---|---|
| arm 2 | 0.372 ± 0.016 | 0.453 ± 0.010 | 0.493 ± 0.007 |
| arm 1 | 0 | 0.097 ± 0.024 | 0.350 ± 0.017 |
| W2 | 0.385 ± 0.007 | 0.406 ± 0.001 | 0.426 ± 0.000 |

- Arm 2's S3 values are close to its S1 ones (0.353 / 0.457 / 0.476). Arm 1's window (ii) falls from 0.154 in S1 to
  0.097 (seeds 0–2).

*3b, arm 2 in S3 (seeds 0–2, n = 3):* peak reduction 86.0 ± 1.2%, final S 0.5031 ± 0.0040, stretch ×4.85 ± 0.30.

*Decomposition of the arm 1 → arm 2 gap in peak reduction, S3 (C92's text covered S1 and S2 only):*

| Step | seeds 0–2 | seeds 0–9 (arm 2 on 0–2) |
|---|---|---|
| arm 1 → W1 (starting early) | +28.8 points (45.7%) | +21.8 (39.4%) |
| W1 → W2 (stay home at the same level) | +14.5 (23.1%) | +15.0 (27.0%) |
| W2 → stand-in (a) (level) | −1.9 (−3.0%) | −1.0 (−1.8%) |
| (a) → (b) (habits) | +4.1 (6.5%) | +3.9 (7.0%) |
| (b) → arm 2 (the rest) | +17.4 (27.7%) | +15.7 (28.3%) |
| gap (arm 1 → arm 2) | 62.9 (23.1% → 86.0%) | 55.4 (30.6% → 86.0%) |

- Starting early and stay home together explain 68.9% of the gap (S1 60.7%, S2 96.2%): more than half, as the S1 and S2
  prediction said for those scenarios.
- The gap is wider than in S1 (42.7 points) because arm 1 does worse in S3 (23.1% against 42.2%), not because arm 2 does
  better (86.0% against 84.9%). The extra falls mostly in "starting early" (+28.8 against +11.1 points).
- As before, the steps depend on the order chosen.

*Caveat, 18 Dec 2026 (Max; the text above is unchanged), on 3b:* the last step, (b) → arm 2 ("the rest": 16.3 points in S1,
0.7 in S2, 17.4 in S3, seeds 0–2), mixes any reaction to deaths with the timing mismatch in stand-in (b)'s pool (full caveat
with numbers at the end of C74). It is **not read as evidence of a reaction to deaths.** The same holds for 3a's protection of
arm 2 against the stand-ins.

*Note 19 Dec 2026 (Max):* in 3b, the S2 stretches of W2, stand-ins (a) and (b) and arm 2 are TRUNCATED under A35; see the note at the end of C81.

**C93 — Re-decide-rate test (A41's E2) with arm 3, plus a placebo check of the measures. EXPLORATORY (Max, 16 Dec
2026). Design written 16 Dec 2026 before any of its runs.** Section 4 of free batch 1. Script
`experiments/step29_free_batch1.py --s4`. No API calls.

*E2 runs:*
- arm 3's five Qwen rules (`step19.run_one`'s exact call, with `redecide_prob` set to p) at p = 0.1, 0.2, 0.3, 0.5
  and 1.0;
- S1–S3, seeds 0–9: 750 runs, the p = 0.3 ones included.
- *Check:* p = 0.3 reproduces C66's runs (`arm3_qwen_runs.npz`) bit for bit in every stored series.
- *Measures:* C66's (stretch, peak reduction and final S through `step19.per_run`, against C55's same-seed controls),
  and E24 and E26 under both death signals with C87's code (`step26_methods._score_case`).
- *Report:*
  - how each measure, and each E26 verdict, moves with p;
  - whether the rules' order on mean stretch, or on mean E24 (each signal), at any p differs from their order at
    p = 0.3.

*Placebo check:*
- Labelled a check of the measures, not a stand-in for arm 2.
- Stand-in (b) (C74's code, its own stream (seed, 74)) at the same p values, S1, seeds 0–9: 50 runs.
- E24 and E26 under both signals.
- *Check:* p = 0.3 reproduces C74's runs bit for bit.
- This settles A86's note on E2/A41's "NOT with a stand-in rule": the stand-in is in the test only as a check of the
  measures, not as an arm (Max).

Arm 1 has no re-decide rate (it switches continuously), so it is not in this test.

*Predictions [Speculation] (Max):*
- at least one rule's E26 verdict changes somewhere between p = 0.1 and 1.0 (medium);
- stand-in (b)'s E24 falls as p rises, because stickier caution strengthens the "who is left" effect (medium-low).
  Read as: its mean E24 under each signal is lower at every higher p than at the next lower one.
- stand-in (b) passes E26 at p = 0.2 and 0.5 (medium).

*Run order and time, all of C90–C93:*
- Pools use at most 8 worker processes on this 6-core / 12-thread PC, so at least 2 cores stay free for arm 2's S3
  run.
- A time estimate is printed before any step likely to take more than 15 minutes.
- Nothing the arm-2 runner uses (`experiments/step18_arm2_run.py`, `src/`, `prompts/`) is edited. step18's classes
  are imported unchanged.

**C93 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Run:* 16 Dec 2026.
  - `--s4-timing`: 11 runs. The estimate was 18 min wall on 8 workers.
  - `--s4`: 800 runs, 17.3 min.
- *Output:* `results/free_batch1/s4_sweep.{log,json}`, with the runs in `s4_runs.npz`.
- No API calls.

*Checks:*
- p = 0.3 reproduces C66's 150 rule runs bit for bit in every stored series.
- p = 0.3 reproduces C74's 10 stand-in (b) runs bit for bit, with the same answers drawn and decisions.
- The p = 0.3 rows therefore equal C66's measures.

*E26 verdict by p.* Each cell gives the 28-day / 7-day verdict (P = pass, F = fail) over 10 runs; the run counts are in
the log.

| Rule, scenario | p 0.1 | p 0.2 | p 0.3 | p 0.5 | p 1.0 |
|---|---|---|---|---|---|
| rule 1, S1 | P / F | P / F | F / F | P / F | F / F |
| rule 1, S2 | F / F | F / F | F / F | F / F | F / F |
| rule 1, S3 | P / P | F / F | P / F | P / F | F / F |
| rule 2, S1 | P / P | F / F | F / F | F / F | F / F |
| rule 2, S2 | F / F | F / F | F / F | F / F | F / F |
| rule 2, S3 | P / P | F / F | F / F | F / F | F / F |
| rule 3, S1–S3 | F / F | F / F | F / F | F / F | F / F |
| rule 4, S1 | P / P | P / P | F / F | F / F | F / F |
| rule 4, S2 | P / P | F / F | F / F | F / F | F / F |
| rule 4, S3 | P / P | P / P | F / F | F / F | F / F |
| rule 5, S1 | P / P | P / P | P / P | P / P | P / P |
| rule 5, S2 | F / F | F / F | F / F | F / F | P / P |
| rule 5, S3 | P / P | P / P | P / P | P / P | P / P |

- **15 of 30 (rule, scenario, signal) cases change verdict somewhere in p = 0.1–1.0.**
- Most changes are a pass at p = 0.1–0.2 turning into a fail at p = 0.3 and above: rules 2 and 4, and rule 1 in S3
  under the 7-day signal.
- Rule 5 in S2 goes the other way: it passes only at p = 1.0.
- Rule 1 in S1 (28-day), and in S3 (28-day), flips back and forth with p.

*How the measures move with p.* Full tables per rule, scenario and p are in the log; S1 figures here.
- **Peak reduction:**
  - rises with p for rule 1 (70.1% at p 0.1, 83.1% at 0.3, then flat), rule 2 (93.2% → 99.3%) and rule 5 (8.2% →
    16.4% at 0.5, 14.8% at 1.0);
  - flat for rule 3 (about 2%);
  - falls slightly for rule 4 (53.4% at 0.2 → 48.5% at 1.0).
  - S2 and S3 move the same way.
- **Final S:** rises with p for rules 1 and 2, falls for rule 4 (0.252 → 0.197), and is flat for rules 3 and 5.
- **Stretch:**
  - rule 1: ×2.30 at p 0.1 → ×3.86 at 0.3 → ×3.76 at 1.0;
  - rule 2 jumps around (×6.46, ×9.11, ×5.75, ×6.68, ×2.78). With almost no one infected, T10–90 rests on very few
    cases.
  - rules 3–5 are almost flat.
- **E24 (lag-0 DR):**
  - Falls at every step up in p for rules 3, 4 and 5, under both signals and in all three scenarios, with one
    exception: rule 3 in S2 under the 28-day signal, +0.431 at p 0.5 and +0.444 at 1.0. S1, 28-day: rule
    4 goes from +0.834 at p 0.1 to −0.321 at 1.0, rule 5 from +0.734 to −0.124, rule 3 from +0.760 to +0.116.
  - Rules 1 and 2 show no steady pattern.
  - Rule 2's E24 is defined on fewer runs at high p (S1, p 1.0: 3/10 runs; S2, p 1.0: 1/10).
- **The rules' order:**
  - On stretch, the order is the same as at p 0.3 except at p 1.0 in S1 and S3, where rules 1 and 2 swap, and at
    p 0.1 and 0.2 in S2.
  - On E24, the order differs from p 0.3 at most p values in every scenario; under the 7-day signal it is the same
    only at p 0.2 in S1 and S2.

*Placebo check of the measures: stand-in (b), not a stand-in for arm 2. S1, seeds 0–9, n = 10.*

| p | Peak reduction | E24 28-day | E26 28-day | E24 7-day | E26 7-day | Decisions per run |
|---|---|---|---|---|---|---|
| 0.1 | 60.6% | +0.784 | PASS (10/10) | +0.576 | PASS (10/10) | 130,255–174,137 |
| 0.2 | 68.7% | +0.806 | PASS (10/10) | +0.736 | PASS (10/10) | 299,130–430,597 |
| 0.3 | 70.3% | +0.754 | PASS (10/10) | +0.687 | PASS (10/10) | 492,648–595,429 |
| 0.5 | 68.9% | +0.580 | PASS (10/10) | +0.527 | PASS (10/10) | 830,627–1,034,432 |
| 1.0 | 68.3% | +0.338 | FAIL (0/10) | +0.282 | FAIL (0/10) | 1,703,141–2,404,554 |

*Predictions (Max):*

| Prediction | Outcome |
|---|---|
| At least one rule's E26 verdict changes between p = 0.1 and 1.0 (medium) | **Holds:** 15 of 30 cases. |
| Stand-in (b)'s E24 falls as p rises (medium-low) | **Fails** as read in C93 (lower at every higher p): it rises from p 0.1 to 0.2 under both signals (28-day +0.784 → +0.806; 7-day +0.576 → +0.736), then falls at every step to p 1.0 (+0.338; +0.282). |
| Stand-in (b) passes E26 at p = 0.2 and 0.5 (medium) | **Holds** under both signals (10/10 runs each). |

*Consequence for the measures [Fact, from these runs]:*
- E24 and the E26 verdicts depend strongly on the re-decide rate p, which is provisional and unsourced (A41).
- For rules 3–5, E24 moves from strongly positive to near zero or negative as p rises, although each rule itself is
  the same at every p; only how often agents are asked changes.
- A rule-free stand-in passes E26 at p 0.1–0.5 and fails at 1.0.
- So an E24 or E26 result at p = 0.3 cannot be read without stating p.

[Speculation, medium-low] Lower p makes actions stickier, so who stays among the S + E deciders depends more on
earlier actions, the "who is left" effect of C74. That would raise E24 for every rule that does not react, and would
also explain stand-in (b)'s fall above p 0.2. The rise from 0.1 to 0.2 is not explained by it. Not tested.

*Note 19 Dec 2026 (Max):* rule 2's S3 stretches at p = 0.2 and 0.5, and its 1st place there, are TRUNCATED under A35; see the note at the end of C81.

**C94 — What the Qwen rules' code does at zero deaths. EXPLORATORY, a reading, no predictions (Max, 16 Dec 2026;
supervisor's question 1, A86 item 4). Design written 16 Dec 2026 before the rule files were opened for this
batch.** Free analysis batch 2, section 1. No API calls; no runs.
- *Source:* the frozen code in `src/arm3_rules/qwen_v2/`; hashes checked against the manifest (`step19.check_rules`).
- *For each rule:*
  - which prompt facts (PerceptionV2 fields) it reads;
  - which terms make it careful when every death figure is 0: a fixed starting value, the age fatality, the traits,
    the "normal" share, the day, or others.
- *Tie to C91:* explain from the code why C91's S1 figure shows rules 1, 2 and 4 careful before any death and rules
  3 and 5 near zero.
- *The list C95 uses:* the facts that change the rule's output at zero deaths ("read at zero deaths"). It is
  cross-checked against C95's computed effects: an input whose code-computed effect is exactly 0 is not read at zero
  deaths.

**C94 results. EXPLORATORY, a reading. [Facts from the frozen code; computed values are measured facts.]**
- *When:* 16 Dec 2026, after C94–C98's design commit.
- *Checks:* the rule hashes match the manifest (`step19.check_rules`).
- *Computed values:* `py -3.14 experiments/step30_free_batch2.py --s1`, output in
  `results/free_batch2/s1_rules_zero_deaths.{log,json}`. Each is the mean chance of choosing stay home or precautions
  over all 15,000 agents' own traits, with every death figure 0.

**What each rule reads, and what makes it careful, when every death figure is 0:**

| Rule | Reads at zero deaths | What makes it careful at zero deaths | Careful, from normal, at 100 / 90 / 70 / 50% normal | Same, from precautions |
|---|---|---|---|---|
| 1 | age (vulnerability), ease of staying home, belief in precautions, % normal, current action | Utilities with softmax at temperature 1.5. Belief in precautions is weighted ×16 in precautions' utility (×4 in stay home's) and the age fatality ×10–15; ease of staying home ×5 in stay home's. "% not normal" adds ×2 / ×1 to stay home / precautions, against ×3 for normal. Habit +1.5 to the current option. The death terms (trend, severity) are 0. | 0.348 / 0.383 / 0.459 / 0.539 | 0.572 / 0.608 / 0.679 / 0.746 |
| 2 | age (vulnerability), ease, belief, % normal, current action | A **fixed starting value:** at zero deaths its "death intensity" is 1/(1 + e^5) = 0.0067, not 0, and its trend factor is 1 ("neutral"). So risk = 0.4 × vulnerability + 0.0027. Ease of staying home (×1.5 for stay home) and belief (×1.5 for precautions) push towards caution. % normal is the main push towards normal (×2 for normal; −1 / −0.5 for stay home / precautions). Habit is only ±0.1. | 0.408 / 0.470 / 0.594 / 0.709 | 0.454 / 0.516 / 0.638 / 0.746 |
| 3 | ease, belief, % normal, current action (**not age**: every risk term is multiplied by cumulative deaths, so it is 0) | Little. Stay home = −2(1 − ease) − 1.5 × % normal; precautions = −1 − 0.8 × % normal + belief; normal = 1.5 × % normal + 0.5 × ease; habit +1.5. Normal wins for agents who start normal. | 0.014 / 0.018 / 0.030 / 0.048 | 0.183 / 0.221 / 0.311 / 0.420 |
| 4 | age (vulnerability), ease, belief, % normal, current action | Its trend ratio defaults to 1 + 0 = 1, so risk = 0.5 × vulnerability, a fixed term times the age fatality, at most 0.039. All three utilities are small numbers, below 1, and the softmax (temperature 1) keeps the options close. Normal's lead of about 0.5–1 still leaves about 30% on stay home + precautions. | 0.305 / 0.314 / 0.334 / 0.354 | 0.501 / 0.512 / 0.534 / 0.555 |
| 5 | age (vulnerability), ease, belief, % normal, current action | Practically nothing. Danger D = (10 + 50 × vulnerability)(1 − 0.5 × % normal), so 5–10. Normal gets 15 × % normal; stay home pays 30(1 − ease) + 15(1 − % normal); precautions pay 10 + 7.5(1 − % normal); habit +2. Normal leads by about 10 utility units. | 0.000 / 0.000 / 0.000 / 0.000 | 0.000 / 0.000 / 0.000 / 0.001 |

- **Day:** no rule reads the day at zero deaths. Rules 1, 2 and 5 use it only to turn death means into totals, which
  are then 0. Checked: every rule's output is identical on days 0, 3, 10, 30 and 60 at zero deaths (300 agents each).
- **Why C91's S1 figure shows rules 1, 2 and 4 careful before any death:**
  - Rules 1 and 2 give caution a large share from the traits alone (belief in precautions, ease of staying home, the
    age fatality), plus rule 2's fixed starting intensity.
  - Rule 4's options sit close together under its softmax.
  - Rules 1 and 2 then climb as the "% normal" share falls: their own caution lowers the share, which raises their
    caution again. From normal, rule 2 goes 0.41 → 0.71 and rule 1 goes 0.35 → 0.54 between 100% and 50% normal.
- **Why rules 3 and 5 stay near zero:** at zero deaths they put normal far ahead. Rule 3's risk terms are all
  multiplied by cumulative deaths; rule 5's normal-share bonus of 15 outweighs its danger term of 5–10.
- C95's list of inputs read at zero deaths follows this table. Arm 1 reads its current state and the "% normal"
  share (CBF's relaxation term). Its adoption rate is 0 at zero deaths.

**C95 — Method check for the answer analysis, on decision rules whose inputs are known. EXPLORATORY (Max, 16 Dec
2026). Design written 16 Dec 2026 before any of it was computed.** Section 2 of batch 2. Script
`experiments/step30_free_batch2.py --s2`. No API calls.

*Situations:* arm 2's S1 answers given before the run's first reported death (seeds 0–2).
- An answer is pre-death if cumulative reported deaths are 0 when its question is asked, so all three death figures
  in the prompt are 0. C74 counted 140,734 such answers.
- [Choice, Claude Code] **One row per stored answer**, each counted once as in C74 and C81 Part D, so that C95 and
  C96 use exactly the same rows. The number of decisions (agents asked) in the same days is reported as
  information.
- The prompt facts are recovered by replaying each run from its stored answers (0 requests), as C74 did. The replay
  must reproduce `outputs.npz` bit for bit.
- Each answer's facts are its prompt's: day, the "% going about normally" (social norm), current action, age band,
  ease of staying home (occupation flexibility) and belief in precautions (response efficacy).
  - The prompt shows the last two on a 0–10 scale and the social norm as a whole percent. The model uses these shown
    values.
  - The rules are evaluated on the first asked agent of that prompt (as C74), with its exact values, as arm 3 reads
    them.

*Decision functions evaluated on each situation:*
- the five Qwen rules: their probability of stay home + precautions, with every death figure 0 and population
  15,000;
- arm 1: its chance of being careful after one day with the rates held fixed, as in C85 (`step26_methods.arm1_probs`,
  version (a), one day). At zero deaths this is 0 from normal and e^(−μ_B × social norm) from precautions. Arm 1 is undefined
  from stay home, so situations whose current action is stay home are left out for arm 1 only (as C85's "—").

*Model, one fit per function:*
- OLS of caution on day, the social norm (as shown), occupation flexibility and response efficacy (as shown, linear),
  plus fixed effects for current action (3 levels) and age band (10 levels).

*Effect of each input:*
- *continuous inputs:* coefficient × (90th − 10th percentile of that input in these situations);
- *age band:* the fitted band effect at the 90th-percentile band minus that at the 10th;
- *current action:* the largest minus the smallest of the three level effects, with precautions − normal and stay
  home − normal also reported.
- How strongly day and the social norm move together: the Pearson correlation in these situations, overall and per
  seed.

*The code's own effect, for the pass rule:* the same change computed from the function itself, averaged over the
situations, with every other input held at the situation's value:
- f(input at its 90th percentile) − f(at its 10th);
- for age band, the band and its age fatality together;
- for action, each level in turn.

*Pass rule, for each rule and for arm 1:*
- every input it reads at zero deaths (C94; for arm 1, current state and the social norm) shows a model effect beyond
  2 OLS SE, with the sign of the code's own effect;
- every input it does not read shows a model effect below 10% of the largest model effect.
- Where this fails, the inputs the model mixes up are named: the failing input and the input it is most correlated
  with. Those inputs are reported as "not separable" when the model is used on Qwen's answers (C96).

*Checks:*
- the replays reproduce `outputs.npz` bit for bit;
- seeds 0–2 give 140,734 pre-death answers in all (C74);
- for each rule, the code-computed effect is exactly 0 for every input C94 lists as not read at zero deaths, and
  non-zero for every input it lists as read.

*Predictions [Speculation] (Max):*
- the model passes for arm 1 and at least three rules (medium);
- if anything gets mixed up, it is day with the social norm (medium).

**C95 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step30_free_batch2.py --s2`.
- *Output:* `results/free_batch2/s2_method_check.{log,json}` and `predeath_S1.npz`.
- No API calls.
- A first attempt stopped before any result: step18's `fetch` imports the API client even when no answer is missing,
  and this script blocks that import. The replay class now refuses any missing answer itself, and still makes 0
  requests.

*Checks:*
- The replays of S1 seeds 0–2 reproduce `outputs.npz` bit for bit, and every stored answer was recorded once.
- **140,734 pre-death answers**, as C74 (seeds 0/1/2: 20,146 / 80,732 / 39,856).
  - They cover days 0–37.
  - Current action: normal 55,971, precautions 59,293, stay home 25,470.
  - Pre-death decisions (agents asked), for information: 44,979 / 168,305 / 85,061.
- For every function, the effect computed from the code is exactly 0 for the inputs C94 lists as not read, and
  non-zero for the others.

**How strongly day and the "% normal" share move together:** Pearson r = −0.746 overall; per seed −0.982, −0.723,
−0.911.

*Model effect against the code's own effect.* Each cell gives the model effect (± OLS SE) / the code's own effect.
"R" marks an input the function reads; FAIL marks the input that fails the pass rule.

| Input | arm 1 | rule 1 | rule 2 | rule 3 | rule 4 | rule 5 |
|---|---|---|---|---|---|---|
| day (10th–90th: days 3–31) | +0.0009 / 0 | −0.0012 / 0 | −0.0243 / 0 | **+0.0534 / 0 FAIL** | +0.0012 / 0 | **+0.0054 / 0 FAIL** |
| % normal (0.23–0.70) | R −0.0010 / −0.0024 | R −0.1419 / −0.1559 | R −0.2597 / −0.2319 | R −0.0944 / −0.1900 | R −0.0479 / −0.0506 | R −0.0014 / −0.0087 |
| ease of staying home (0.2–1.0) | +0.0000 / 0 | R +0.0636 / +0.1113 | R +0.1494 / +0.1461 | **R −0.0030 / +0.0155 FAIL** | R +0.0373 / +0.0383 | **R −0.0007 / +0.0099 FAIL** |
| belief in precautions (0.2–0.8) | +0.0001 / 0 | R +0.6268 / +0.7259 | R +0.1947 / +0.2202 | R +0.0722 / +0.0769 | R +0.0282 / +0.0318 | **R +0.0004 ± 0.0002 (1.8 SE) / +0.00003 FAIL** |
| age band (bands 2–7) | −0.0001 / 0 | R +0.0749 / +0.0195 | **R −0.0030 / +0.0047 FAIL** | +0.0119 / 0 | R +0.0034 / +0.0030 | R +0.0099 / +0.0008 |
| current action (largest − smallest level) | R +0.9962 / +0.9960 | R +0.2069 / +0.1895 | R +0.0445 / +0.0469 | R +0.4199 / +0.4206 | R +0.2296 / +0.2291 | R +0.0205 / +0.0139 |
| model R² | 1.000 | 0.855 | 0.957 | 0.947 | 1.000 | 0.408 |
| **verdict** | **PASS** | **PASS** | FAIL | FAIL | **PASS** | FAIL |

- Arm 1 is fitted on 115,264 situations; the 25,470 stay-home situations are left out (C85's "—").
- Every other OLS SE is 0.0000–0.0022 (in the log).

**Mixed-up inputs, as named by C95's rule** (the failing input and the input it is most correlated with):
- rule 2: age band with ease of staying home (|r| 0.34);
- rule 3: day with % normal (0.75); ease with age band (0.34);
- rule 5: day with % normal (0.75); ease with age band (0.34); belief with current action (0.19).
- Together these name all six inputs, so **C96 reports every input as "not separable"**.

*[Information, Claude Code] Two different kinds of failure:*
1. **Day taking over the "% normal" effect** (rules 3 and 5): a genuine mix-up. In rule 3 the model gives % normal
   −0.094 against the code's −0.190 and gives day +0.053, although the code never reads day.
2. **Read inputs with a code effect under 0.02** (rule 2's age band +0.005; ease in rules 3 and 5, +0.016 and
   +0.010; belief in rule 5, +0.00003): the model gets their sign wrong or misses their size.
   - Their most-correlated partners (|r| 0.19–0.34) were named by the rule, not found to be mixed up.
- Read this way, only day and % normal are not separable; the other failures mark effects too small to recover.
  That reading is not the committed rule. **Decision for Max.**

*Predictions (Max):*

| Prediction | Outcome |
|---|---|
| The model passes for arm 1 and at least three rules (medium) | **Fails:** arm 1 and 2 of 5 rules (1 and 4) |
| If anything is mixed up, it is day with % normal (medium) | **Fails** as named: three pairs are named. Day with % normal is the one genuine mix-up (point 1 above). |

**C96 — The same model on Qwen's stored pre-death answers. EXPLORATORY (Max, 16 Dec 2026). Design written 16 Dec
2026 before any of it was computed; run only after C95 is done.** Section 3 of batch 2.
`experiments/step30_free_batch2.py --s3`. No API calls.
- *Data:* arm 2's pre-death answers (C95's definition, one row per stored answer), separately for S1, seeds 0–2, and
  S2, seeds 0–2.
  - S2's facts come from replaying S2's runs in the same way, again with a bit-for-bit check.
  - S3 is done after its runs.
- *Outcome:* the answer's stay-home share + precautions share.
- *Model and effects:* as C95.
- *SE:* clustered by seed (CR1). With only 3 clusters this SE is fragile, and every table says so.
- Inputs that C95 found mixed up are reported as "not separable".
- *Predictions [Speculation] (Max)*, with their readings fixed now:

| Prediction | Confidence | Read as |
|---|---|---|
| Current action and age band have the largest effects | high | they are the two largest \|effects\| |
| A lower social norm goes with more caution, holding the rest fixed | medium | the social-norm effect is negative, beyond 2 clustered SE |
| Day adds little once the social norm is in the model | low | \|day effect\| below 10% of the largest effect |

**C96 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step30_free_batch2.py --s3`.
- *Output:* `results/free_batch2/s3_qwen_answers.{log,json}` and `predeath_S2.npz`.
- *Checks:* the S2 replays (seeds 0–2) reproduce `outputs.npz` bit for bit, and every stored answer was recorded
  once.
- **Per C95, every input is reported as "not separable."** SE is clustered by seed (CR1, 3 clusters), so it is
  fragile.

*Effects (10th–90th percentile change in stated caution; ± clustered SE; |effect|/SE):*

| Input | S1 (140,734 answers, days 0–37) | S2 (219,244 answers, days 0–66) |
|---|---|---|
| current action (precautions / stay home vs normal) | +0.455 ± 0.017 (27.1); levels +0.455 / +0.450 | +0.475 ± 0.018 (26.6); +0.475 / +0.467 |
| belief in precautions (0.2–0.8) | +0.220 ± 0.018 (12.4) | +0.203 ± 0.016 (13.1) |
| day (S1 3–31; S2 4–56) | −0.066 ± 0.018 (3.7) | −0.046 ± 0.011 (4.1) |
| % normal (S1 0.23–0.70; S2 0.23–0.62) | −0.057 ± 0.018 (3.2) | −0.022 ± 0.012 (1.7) |
| age band (2–7) | +0.034 ± 0.004 (7.9) | +0.033 ± 0.002 (22.3) |
| ease of staying home (0.2–1.0) | +0.010 ± 0.001 (13.4) | +0.009 ± 0.001 (15.0) |

- Mean stated caution: 0.705 (S1), 0.714 (S2).
- Model R²: 0.794 (S1), 0.804 (S2).
- r(day, % normal): −0.746 (S1), −0.580 (S2).
- S2 seeds 0/1/2: 35,547 / 143,749 / 39,948 answers.

*Predictions (Max):*

| Prediction | S1 | S2 |
|---|---|---|
| Current action and age band are the two largest effects (high) | **Fails:** the top two are current action and belief in precautions | **Fails:** same |
| A lower % normal goes with more caution, beyond 2 clustered SE (medium) | **Holds** (−0.057, 3.2 SE), but not separable from day | **Fails** (−0.022, 1.7 SE) |
| \|Day effect\| < 10% of the largest (low) | **Fails** (0.066 against 0.046) | **Holds** (0.046 against 0.047, just under) |

- Day and % normal are the pair C95 showed the model mixes up (rules 3 and 5). Their split here should not be read.
- [Speculation, medium] Taken together they say that, before any death, Qwen's stated caution moves little with the
  day/norm pair: their combined effect is −0.07 to −0.12, against +0.46 for current action and +0.20 for belief in
  precautions.

*Note (Max, 16 Dec 2026).* [Decision (Max): keep the committed reading, with every input reported as "not
separable". Add, as information only, a table from the method check (C95) giving, for each rule, arm 1 and input, the
effect computed from the code beside the model's estimate, so readers can see which effect sizes the model recovers.]
Section 3 is not re-graded; the one-fact test (C100) answers which facts Qwen reacts to.

*Table for the note (information only; no grading).*
- *Source:* C95's stored method check (`results/free_batch2/s2_method_check.json`), rebuilt by `py -3.14
  experiments/step31_batch3.py --a1` → `results/batch3/a1_method_table.{log,json}`.
- *Data:* S1, seeds 0–2, pre-death situations; 115,264 answers for arm 1 and 140,734 for each rule.
- *Each cell:* the effect computed from the code / the model's estimate ± classical SE.
- *Current action:* the code's effect is its largest action level minus normal, as in C95.

| Input | arm 1 | rule 1 | rule 2 | rule 3 | rule 4 | rule 5 |
|---|---|---|---|---|---|---|
| current action | +0.996 / +0.996 ± 0.000 | +0.190 / +0.207 ± 0.001 | +0.047 / +0.044 ± 0.000 | +0.421 / +0.420 ± 0.000 | +0.229 / +0.230 ± 0.000 | +0.014 / +0.021 ± 0.000 |
| belief in precautions | +0.000 / +0.000 ± 0.000 | +0.726 / +0.627 ± 0.001 | +0.220 / +0.195 ± 0.000 | +0.077 / +0.072 ± 0.000 | +0.032 / +0.028 ± 0.000 | +0.000 / +0.000 ± 0.000 |
| ease of staying home | +0.000 / +0.000 ± 0.000 | +0.111 / +0.064 ± 0.001 | +0.146 / +0.149 ± 0.000 | +0.016 / -0.003 ± 0.001 | +0.038 / +0.037 ± 0.000 | +0.010 / -0.001 ± 0.000 |
| age band | +0.000 / -0.000 ± 0.000 | +0.019 / +0.075 ± 0.002 | +0.005 / -0.003 ± 0.001 | +0.000 / +0.012 ± 0.001 | +0.003 / +0.003 ± 0.000 | +0.001 / +0.010 ± 0.001 |
| % normal | -0.002 / -0.001 ± 0.000 | -0.156 / -0.142 ± 0.001 | -0.232 / -0.260 ± 0.000 | -0.190 / -0.094 ± 0.000 | -0.051 / -0.048 ± 0.000 | -0.009 / -0.001 ± 0.000 |
| day | +0.000 / +0.001 ± 0.000 | +0.000 / -0.001 ± 0.001 | +0.000 / -0.024 ± 0.000 | +0.000 / +0.053 ± 0.001 | +0.000 / +0.001 ± 0.000 | +0.000 / +0.005 ± 0.000 |

- *[Fact, from the table]* Where the model misses the code's effect, compared with the code:
  - **% normal:** rule 3 (−0.094 against −0.190).
  - **Day:** rules 2 and 3 get a day effect (−0.024 and +0.053) though their code has none at zero deaths.
  - **Belief:** rule 1 (+0.627 against +0.726).
  - **Ease:** rules 1, 3 and 5 (+0.064 against +0.111; −0.003 against +0.016; −0.001 against +0.010).
  - **Age band:** rules 1, 3 and 5 (+0.075 against +0.019; +0.012 against 0.000; +0.010 against +0.001).
- Current action, and the larger effects of rules 2 and 4, come out within about 0.03 of the code.

*Addition, 18 Dec 2026: the S3 row ("S3 is done after its runs"). EXPLORATORY. [Measured facts, except where labelled.]*
`py -3.14 experiments/step30_free_batch2.py --s3-s3`, output `results/free_batch2/s3_qwen_answers_S3.{log,json}` and
`predeath_S3.npz`. Same model, 0 requests.
- *Checks:* the S3 replays (seeds 0–2) reproduce `outputs.npz` bit for bit, and every stored answer was recorded once.
- **Same caveats:** every input is "not separable" (C95), and the SE is clustered by seed (CR1, 3 clusters: fragile).
- *Data:* 137,054 pre-death answers (35,491 / 61,690 / 39,873), days 0–28; mean stated caution 0.703; R² 0.797; r(day, %
  normal) −0.823.

| Input | S3 effect ± clustered SE (\|effect\|/SE) |
|---|---|
| current action (precautions / stay home vs normal) | +0.451 ± 0.010 (45.7); levels +0.451 / +0.447 |
| belief in precautions (0.2–0.8) | +0.221 ± 0.009 (25.8) |
| % normal (0.23–0.81) | −0.096 ± 0.014 (6.9) |
| day (2–22) | −0.084 ± 0.017 (4.8) |
| age band (2–7) | +0.032 ± 0.004 (8.3) |
| ease of staying home (0.2–1.0) | +0.012 ± 0.001 (9.4) |

| Prediction (Max) | S3 |
|---|---|
| Current action and age band are the two largest effects (high) | **Fails:** the top two are current action and belief, as in S1 and S2 |
| A lower % normal goes with more caution, beyond 2 clustered SE (medium) | **Holds** (−0.096, 6.9 SE), but not separable from day |
| \|Day effect\| < 10% of the largest (low) | **Fails** (0.084 against 0.045) |

- Current action, belief, age band and ease agree with S1 and S2 within 0.025.
- The day and % normal effects are both larger than in S1 and S2, and their sum is −0.18, outside the −0.07 to −0.12
  quoted above. Before a death, day rises while % normal falls (r −0.82), so over the actual days the two effects largely
  cancel. Their split, and their sum, should not be read.

**C97 — The start-up calculation. EXPLORATORY (Max, 16 Dec 2026). Design written 16 Dec 2026 before any of it was
computed.** Section 4 of batch 2. `experiments/step30_free_batch2.py --s4`. No API calls; no runs.

*Calculation (two states, careful = stay home or precautions):*
- Everyone starts normal; each day 30% of agents are asked.
- An asked normal agent turns careful with chance a. An asked careful agent returns to normal with chance b.
- So c(t) = c(t−1) + 0.3 × [(1 − c(t−1)) × a − c(t−1) × b], starting from c(−1) = 0.
- c(t) is the share careful at the end of day t, after the askings of days 0..t, to match the stored daily caution.
- a = the mean stay-home + precautions share over the answers whose current action is normal; b = the mean normal
  share over the answers whose current action is precautions or stay home.

*Check, on stand-in (b) first:*
- a and b from its own pool: C74's 1,118,834 zero-signal answers, seeds 0–2.
- The calculation must come within 0.03 of stand-in (b)'s simulated mean caution (C39's caution, S1, mean of seeds
  0–2, C74's runs) on days 7, 14, 21 and 28.
- If not, the size of the miss is reported and this section stops.

*Then arm 2:*
- a and b from arm 2's pre-death answers only (C95's set, S1, seeds 0–2).
- The calculation is compared with arm 2's actual mean caution (C39, S1, mean of seeds 0–2) on the same days.

*Predictions [Speculation] (Max):*
- the check passes (medium-high);
- the pre-death calculation comes within 0.05 of arm 2's actual caution on day 21 (medium).

**C97 results. EXPLORATORY. [Measured facts.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step30_free_batch2.py --s4`.
- *Output:* `results/free_batch2/s4_startup.{log,json}`.

**Check on stand-in (b): passes.**
- Pool: C74's 1,118,834 zero-signal answers.
- a = 0.3478, from 353,176 answers with current action normal.
- b = 0.1237, from 765,658 answers with current action precautions or stay home.
- Settled share a/(a + b) = 0.7377.

**Arm 2:**
- Its pre-death answers only (140,734).
- a = 0.4055, from 55,971 answers with current action normal.
- b = 0.0975, from 84,763 answers with current action careful.
- Settled share 0.8061.

| Day | Stand-in (b): calculation / simulated (S1, mean of seeds 0–2) / difference | Arm 2: calculation / actual (S1, mean of seeds 0–2) / difference |
|---|---|---|
| 7 | 0.5199 / 0.5228 / −0.003 | 0.5883 / 0.6169 / −0.029 |
| 14 | 0.6628 / 0.6663 / −0.003 | 0.7368 / 0.7552 / −0.018 |
| 21 | 0.7120 / 0.7154 / −0.003 | 0.7841 / 0.7917 / −0.008 |
| 28 | 0.7289 / 0.7335 / −0.005 | 0.7991 / 0.8101 / −0.011 |

*Predictions (Max):*
- the check passes (medium-high): **holds**; the largest miss is 0.005;
- the pre-death calculation comes within 0.05 of arm 2's actual caution on day 21 (medium): **holds**, −0.008.

*[Fact, from these numbers]*
- Arm 2's rise in caution over its first four weeks is reproduced within 0.03 by a two-state calculation that uses
  only its pre-death answers' chance of turning careful (0.41) and of turning back (0.10), with 30% of agents asked
  a day.
- The rise needs no death; it follows from asking everyone repeatedly with those two chances.
- The prompts' death figures stop being all 0 from day 10 in seed 0, day 19 in seed 2 and day 38 in seed 1. So on
  days 21 and 28 the actual mean already includes post-death answers from seeds 0 and 2, and the calculation is
  still within 0.011.

**C98 — Two follow-ups to batch 1. EXPLORATORY (Max, 16 Dec 2026). Design written 16 Dec 2026 before any of it was
computed.** Section 5 of batch 2. `experiments/step30_free_batch2.py --s5`. No API calls; no runs.

*Overshoot:*
- For arm 1 (C55's cache) and W1 (C92's runs), S1–S3, seeds 0–9: the share of a run's infections (daily incidence)
  that happen on days after its own peak day. The peak day is the first day of maximum prevalence.
- Paired by seed: arm 1 − W1, mean ± SE (n = 10), graded against 2 SE.
- *Prediction [Speculation] (Max):* smaller for arm 1 than for W1 (medium-high), which would explain why W1 lowers the
  peak more but ends with fewer people never infected (C92). Read as: arm 1 − W1 is negative, beyond 2 SE, in each
  scenario.

*From C93 (information, no grading):*
- a table of each rule's stretch and peak reduction at each p in S1, next to its E24 under both signals;
- per rule, the range over p of each.
- Purpose: to show whether the measures of the outbreak's shape swing with p as much as E24 and E26 do.

*Run order (C94–C98):*
- C94's reading is done first, since C95's pass rule uses it.
- C96 runs only after C95.
- Pools use at most 8 workers.
- A time estimate is printed before any step likely to take more than 15 minutes.

**C98 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step30_free_batch2.py --s5`.
- *Output:* `results/free_batch2/s5_followups.{log,json}`.

**Overshoot:** the share of a run's infections after its own peak day, seeds 0–9.

| Scenario | arm 1 | W1 | arm 1 − W1 ± SE (n = 10) | \|mean\|/SE | Prediction (arm 1 smaller, beyond 2 SE) |
|---|---|---|---|---|---|
| S1 | 0.382 | 0.357 | +0.025 ± 0.019 | 1.31 | **fails** (wrong sign, within 2 SE) |
| S2 | 0.500 | 0.498 | +0.002 ± 0.075 | 0.03 | **fails** |
| S3 | 0.341 | 0.353 | −0.012 ± 0.027 | 0.44 | **fails** |

- **Definitional artefact:** one W1 run (S2, seed 8) never grows past its first infections. Its peak day is day 0,
  so its share is 1.000. This inflates S2's W1 SE.
- **Consequence:** C92's speculation is not supported. W1 lowers the peak more but ends with fewer never-infected
  people (S1, S3), and arm 1 does not overshoot less than W1.
- [Speculation, low] The final-S difference may come instead from what happens after the peak. Arm 1's caution
  persists while I falls, whereas W1's level stays fixed. Not tested.

**From C93 (information): S1, seeds 0–9, range over p = 0.1–1.0:**

| Rule | Stretch | Peak reduction | E24 28-day | E24 7-day | E26 verdicts (28 / 7) over p |
|---|---|---|---|---|---|
| 1 | ×2.30–×3.86 (×3.47–×3.86 for p ≥ 0.2) | 70.1–83.1% (81.6–83.1% for p ≥ 0.2) | +0.002 to +0.245 | −0.166 to +0.245 | 28-day flips P, P, F, P, F; 7-day F throughout |
| 2 | ×2.78–×9.11 | 93.2–99.3% | +0.121 to +0.730 | +0.070 to +0.486 | P at 0.1 only |
| 3 | ×1.02–×1.03 | 2.0–2.5% | +0.116 to +0.760 | +0.409 to +0.866 | F throughout |
| 4 | ×1.87–×2.00 | 48.5–53.4% | −0.321 to +0.834 | −0.032 to +0.872 | P at 0.1–0.2, then F |
| 5 | ×1.09–×1.19 | 8.2–16.4% | −0.124 to +0.734 | +0.228 to +0.870 | P throughout |

- *[Fact, from the table]* The curve measures move with p, but much less than E24:
  - Rules 3 and 4 keep their stretch and peak reduction within 0.13× and 5 points, while their E24 swings by 0.46–1.16.
  - Rule 1's curve measures move mostly between p 0.1 and 0.2.
  - Rule 2's stretch jumps (×2.78–×9.11) because almost no one is infected.
  - Rule 5's peak reduction doubles (8.2 → 16.4%) from a small base.

**C99 — Infectious-weighted protection and a final-size check. EXPLORATORY (Max, 16 Dec 2026). Design written 16 Dec
2026, 13:56 (+08:00), before any of it was computed.** Batch 3, Part A item 2. `experiments/step31_batch3.py --a2`.
No API calls.
- *Runs:* re-run each run so the susceptible-only counts are available; the stored series keep only S + E shares.
  - arm 1, the control, W1, W2, stand-in (a) and stand-in (b): S1–S3, seeds 0–9.
  - arm 2: S1 and S2, seeds 0–2, replayed from stored answers (0 requests).
  - arm 2's S3 rows wait until all three S3 seeds have finished.
- *Measures, per run:*
  - m(t): the mean susceptibility multiplier among people still susceptible (S only, not E) at the end of day t, with
    normal 1, precautions 0.5 and stay home 0 (arm 1's S^B is precautions);
  - m̄: the mean of m(t) weighted by I(t), the number infectious (compartment I) at the end of day t, over days 0–599;
  - S∞ from S∞ = exp(−R0 × m̄ × (1 − S∞)), with the scenario's R0 (S1 3, S2 2, S3 3). It is the root below 1 when
    R0 × m̄ > 1, else 1;
  - final S: the stored S fraction on day 599.
- *Report:* per arm and scenario, the mean ± SE (n) of 1 − m̄, S∞, final S and S∞ − final S; the largest |S∞ − final
  S|; and the number of runs within 0.02.
- *Checks (Part A2 stops if one fails):*
  - every re-run equals its stored series bit for bit (S, prevalence, incidence, deaths), against C55's cache, C92's
    runs and C74's runs;
  - the arm-2 replays reproduce `outputs.npz` bit for bit;
  - the control's m(t) is 1 on every day.
- *Predictions [Speculation] (Max), with their readings fixed now:*

| Prediction | Confidence | Read as |
|---|---|---|
| The formula's S∞ is within 0.02 of final S | high | \|S∞ − final S\| ≤ 0.02 in every run (count reported per arm and scenario); a run that never grows is counted and named |
| 1 − m̄ is about 0.41 for arm 1 in S1 | high | mean over seeds 0–9 within 0.39–0.43 (±0.02, fixed now) |
| 1 − m̄ is about 0.37 for W1 in S1 | high | mean over seeds 0–9 within 0.35–0.39 |

**C99 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step31_batch3.py --a2`: 180 re-runs and 6 arm-2 replays (0 requests), 3.4
  min on 8 workers.
- *Output:* `results/batch3/a2_final_size.{log,json}`.
- *Checks:*
  - all 180 re-runs equal their stored S, prevalence, incidence and deaths bit for bit (C55's cache, C92's runs, C74's
    runs);
  - the 6 arm-2 replays reproduce `outputs.npz` bit for bit;
  - the control's m(t) is 1 on every day.
- *Note on the first attempt:* it computed everything and passed every check, then stopped on a console-encoding
  error while printing the table. It was re-run unchanged with UTF-8 output.

*Mean ± SE over seeds (n = 10; arm 2 n = 3). "Within 0.02" counts runs with |S∞ − final S| ≤ 0.02.*

| Scenario | Arm | 1 − m̄ | S∞ (formula) | final S | S∞ − final S | largest \|diff\| | within 0.02 |
|---|---|---|---|---|---|---|---|
| S1 | control | 0 | 0.0595 | 0.0597 ± 0.0011 | −0.0002 ± 0.0011 | −0.008 | 10/10 |
| S1 | arm 1 | 0.406 ± 0.009 | 0.276 ± 0.011 | 0.280 ± 0.012 | −0.004 ± 0.003 | −0.017 | 10/10 |
| S1 | arm 2 | 0.536 ± 0.006 | 0.496 ± 0.014 | 0.493 ± 0.010 | +0.004 ± 0.009 | +0.021 | 2/3 |
| S1 | W1 | 0.369 ± 0.000 | 0.235 ± 0.000 | 0.237 ± 0.003 | −0.002 ± 0.003 | +0.019 | 10/10 |
| S1 | W2 | 0.447 ± 0.000 | 0.327 ± 0.001 | 0.332 ± 0.005 | −0.004 ± 0.005 | −0.030 | 8/10 |
| S1 | stand-in (a) | 0.437 ± 0.000 | 0.314 ± 0.000 | 0.313 ± 0.004 | +0.000 ± 0.004 | +0.023 | 8/10 |
| S1 | stand-in (b) | 0.456 ± 0.001 | 0.341 ± 0.001 | 0.344 ± 0.003 | −0.004 ± 0.003 | −0.022 | 9/10 |
| S2 | control | 0 | 0.2032 | 0.2059 ± 0.0024 | −0.0027 ± 0.0024 | −0.013 | 10/10 |
| S2 | arm 1 | 0.391 ± 0.007 | 0.667 ± 0.016 | 0.665 ± 0.013 | +0.003 ± 0.007 | +0.055 | 6/10 |
| S2 | arm 2 | 0.478 ± 0.003 | 0.917 ± 0.010 | 0.941 ± 0.047 | −0.024 ± 0.038 | −0.067 | 0/3 |
| S2 | W1 | 0.353 ± 0.005 | 0.584 ± 0.010 | 0.671 ± 0.055 | −0.087 ± 0.064 | −0.498 | 5/10 |
| S2 | W2 | 0.416 ± 0.009 | 0.730 ± 0.022 | 0.871 ± 0.039 | −0.141 ± 0.057 | −0.393 | 2/10 |
| S2 | stand-in (a) | 0.416 ± 0.007 | 0.730 ± 0.018 | 0.817 ± 0.041 | −0.088 ± 0.057 | −0.395 | 2/10 |
| S2 | stand-in (b) | 0.418 ± 0.012 | 0.739 ± 0.030 | 0.867 ± 0.036 | −0.128 ± 0.062 | −0.456 | 2/10 |
| S3 | control | 0 | 0.0595 | 0.0597 ± 0.0011 | −0.0002 ± 0.0011 | −0.008 | 10/10 |
| S3 | arm 1 | 0.369 ± 0.015 | 0.240 ± 0.013 | 0.243 ± 0.015 | −0.004 ± 0.003 | −0.014 | 10/10 |
| S3 | W1 | 0.361 ± 0.000 | 0.227 ± 0.000 | 0.230 ± 0.003 | −0.003 ± 0.003 | −0.015 | 10/10 |
| S3 | W2 | 0.437 ± 0.000 | 0.314 ± 0.000 | 0.318 ± 0.005 | −0.004 ± 0.005 | −0.026 | 8/10 |
| S3 | stand-in (a) | 0.437 ± 0.000 | 0.314 ± 0.000 | 0.313 ± 0.004 | +0.000 ± 0.004 | +0.023 | 8/10 |
| S3 | stand-in (b) | 0.456 ± 0.001 | 0.341 ± 0.001 | 0.344 ± 0.003 | −0.004 ± 0.003 | −0.022 | 9/10 |

- **Runs that never grew:** 5 runs never have more than 10 infectious at once, all in S2: W1 seed 8, W2 seeds 7 and 8,
  stand-in (a) seed 8 and stand-in (b) seed 8. Their final S is 0.997–0.999, against a formula S∞ of 0.50–0.69.
- **Identical scenarios:** stand-ins (a) and (b), and the control, give the same numbers in S3 as in S1.
  - [Fact, from the code] T_H changes only when H agents die. These three decision functions do not read deaths.
    Stand-in (b)'s prompts differ only in the death figures, which are the same for every agent on a day, so the
    prompt groups and answer draws are the same.
  - W2 differs between S1 and S3 because its mix uses each scenario's arm-1 caution.

*Predictions (Max):*

| Prediction | Result |
|---|---|
| \|S∞ − final S\| ≤ 0.02 in every run (high) | **Fails:** 109/156 arm runs are within 0.02 (control 30/30). |
| 1 − m̄ ≈ 0.41 for arm 1 in S1 (high) | **Holds:** 0.406 ± 0.009, in 0.39–0.43 |
| 1 − m̄ ≈ 0.37 for W1 in S1 (high) | **Holds:** 0.369 ± 0.000, in 0.35–0.39 |

- *Prediction 1 by scenario:*
  - **S1:** 47/53 within 0.02; every miss is ≤ 0.031.
  - **S3:** 45/50 within 0.02; every miss is ≤ 0.026.
  - **S2:** 17/53 within 0.02. Excluding the 5 runs that never grew, 17/48, with misses up to 0.43 in both
    directions. The largest come from runs that barely grew (peak I 11–60).
- [Speculation, medium] Two reasons for S2's misses:
  - In S2, R0 × m̄ is about 1.0–1.3 (arm 2 1.04, W1 1.29), close to 1. There the formula's S∞ is very sensitive to m̄. Chance early fade-out
    and small outbreaks are common, and the deterministic relation does not describe them.
  - In S1 and S3, R0 × m̄ is about 1.4–1.9, and one weighted mean of protection predicts final S to within about
    0.03 for every arm, arm 2 included. That suggests, for those scenarios, that the final-S differences between the
    arms come mainly from their average protection while people are infectious, not from its timing. This is not
    tested further.

*Addition, 18 Dec 2026: arm 2 in S3 (seeds 0–2). EXPLORATORY. [Measured facts.]* `py -3.14
experiments/step31_batch3.py --a2-s3`, output `results/batch3/a2_final_size_S3arm2.{log,json}`. 3 replays, 0 requests; all
three reproduce `outputs.npz` bit for bit.

| Scenario | Arm | 1 − m̄ | S∞ (formula) | final S | S∞ − final S | largest \|diff\| | within 0.02 |
|---|---|---|---|---|---|---|---|
| S3 | arm 2 | 0.539 ± 0.006 | 0.503 ± 0.015 | 0.503 ± 0.004 | +0.000 ± 0.013 | −0.027 | 2/3 |

- Per seed, S∞ − final S is −0.0269 / +0.0152 / +0.0118: the means agree because the misses cancel, not because each run
  fits. R0 × m̄ is 1.42 / 1.37 / 1.36.
- *Prediction 1 (within 0.02 in every run)* had already failed; with these runs it is 111/159 arm runs, and S3 is 47/53
  with every miss ≤ 0.027. Predictions 2 and 3 concern S1 only.
- Arm 2's 1 − m̄ in S3 (0.539) is about its S1 value (0.536), and so is its final S (0.503 against 0.493).

**C100 — One-fact-at-a-time test of Qwen (A75 item 2; A86 item 1). EXPLORATORY (Max, 16 Dec 2026). Design written 16
Dec 2026, 13:56 (+08:00), before any check or request.** Batch 3, Part B. `experiments/step32_onefact.py`. **Spends
API credits.**

*Base situations (four):* age band 2 and age band 8, each in two states:

| | Pre-death base (P) | Mid-epidemic base (M) |
|---|---|---|
| Day | 10 | 60 |
| Past-week deaths | 0 | 5 |
| Week-before deaths | 0 | 5 |
| Total deaths | 0 | 20 |
| % normal | 50 | 30 |

- In all four bases:
  - lately normal;
  - ease 5 and belief 5 (fields 0.5);
  - town 15,000;
  - the band's own fatality line (band 2 "about 3 in 10,000", band 8 "about 4 in 100").

*Facts changed one at a time (the base level is shared):*

| Fact | Levels |
|---|---|
| Past-week deaths | 0, 1, 2, 5, 10, 25. Total set to max(base total, past week + week before), so 30 at 25 in M. |
| Week-before deaths (M only) | 0, 2, 5, 10 |
| Total deaths | base, +10, +50, +200 |
| % normal | 100, 90, 70, 50, 30, 10 |
| Day | 3, 10, 30, 60, 120, 300 |
| Age band | all 10, each with its own fatality line |
| Fatality line alone | about 1 in 10,000, 1 in 1,000, 1 in 100, 1 in 10 |
| Ease | 0, 2, 5, 8, 10 |
| Belief | 0, 2, 5, 8, 10 |
| Current action | normal, precautions, stay home |
| Town size | 1,000, 15,000, 1,000,000 |
| What-if line | "In the past week, X new cases were reported in your town.", X = 0, 10, 100, 1,000, placed just before the death sentences (as the first sentence of the death line) |

- *Rendering:* every prompt comes from `render_v2.render` on a PerceptionV2, with the frozen v2 template's fingerprint
  checked (`step18.check_template`). The what-if sentence is the only text added outside the renderer.
- *How the death figures are set:*
  - past-week X is entered as deaths_7day_mean = X/7, and week-before Y as deaths_7day_mean_7d_ago = Y/7;
  - the renderer shows half_up(7 × X/7), which is checked to equal X.
- *Count:* 48 situations per P base (47 changes plus the base) and 51 per M base, so 198 in all.

*Models and requests:*
- qwen3.8-flash, 20 repeats per situation: 3,960 decisions.
- qwen3.8-max, 10 repeats per situation: 1,980 decisions.
- A79 settings, thinking off; A61 retries on an invalid reply; A64 parsing.
- Each model has its own folder, `results/onefact/<model>/`, holding a ledger, `answers.jsonl` (one line per decision,
  written as it completes, so a stopped run can resume) and `run.json`.
- Task order is a fixed random permutation (`default_rng(20261216)`).
- *Cost:* the exact numbers are printed before any call (`--plan`). The rough figures at ~320 input and ~13.5 output
  tokens per call, International prices (C84):
  - flash: about $0.22 for 3,960 calls, cap 4,356;
  - max: about $1.47 for 1,980 calls, cap 2,178;
  - total about $1.69, at most about $1.86 at both caps.
  - Caps are 10% above the planned decisions.
- *While S3 runs:*
  - at most 2 requests at a time;
  - on any HTTP 429, the run stops (no wait-and-retry), saves what it has, and reports.
  - Other transport errors keep the client's own retries.

*Arms 1 and 3 on the same situations:*
- the 5 frozen Qwen v2 rules (hash checked);
- arm 1 as C85 version (a), its one-day probability. Arm 1 has no stay-home state, so the stay-home level is left out
  for arm 1.
- One evaluation per situation; no SE. The what-if line is not a PerceptionV2 field, so arms 1 and 3 cannot see it,
  and their effect there is 0 by construction.

*Measures:*
- For each base, model and fact level:
  - mean caution (1 − P(normal)) and mean stay-home share, each ± SE (SD over valid decisions / √n, n printed);
  - fallbacks (no valid reply after retries) are left out and counted.
- *Effect:* the highest level mean minus the lowest, with SE √(SE_hi² + SE_lo²).
  - Clear beyond 3 SE; weak at 2–3 SE.
  - Facts are ranked by effect within each base and model.
  - The signed end-to-end difference (last listed level − first) is also reported.
- *Information only:* a heterogeneity test across each fact's levels, Q = Σ (mean_i − weighted mean)² / SE_i² with k −
  1 df, and its p-value.
  - [Speculation, high] Highest minus lowest is biased upward for a fact with no effect. With 6 levels and equal SEs,
    a fact with no effect exceeds 2 SE about a third of the time; this is not computed.

*Checks before any call (Part B stops if one fails):*
1. **Text diff:** every test prompt differs from its base prompt only in the line meant to change, compared line by
   line. For the what-if levels, the death line must equal the what-if sentence, a space, then the base death line.
2. **Rules and arm 1 on the whole design:** a function's effect must be exactly 0 on every fact that changes only
   fields its code does not read. The fields read, from the frozen source:
   - arm 1: deaths_7day_mean, social_norm, current_action;
   - rules 1, 2 and 5 read the day; rules 3 and 4 do not;
   - every rule reads both weekly death figures, the total, social_norm, population, vulnerability, ease, belief and
     current action, and rule 5 also the age band. The exact list is printed from the source.
   - Max's example check: rules 1 and 2 are more careful at 10% normal than at 100% normal in every base.
3. **Plan:** print the calls and cost per model, and set each cap 10% above.

*Known before the checks [Fact, from `src/render_v2.py`]. Reported now so the stop, if it comes, is expected:*
- **Day levels will fail check 1.** The renderer's death sentences depend on the day (three wordings: days 0–6, 7–13
  and ≥ 14; the weekly figures are scaled by min(7, day) and min(7, day − 7)). So:
  - in the P bases (day 10), every other day level (3, 30, 60, 120, 300) changes the death line's wording;
  - in the M bases (day 60), days 3 and 10 change the death line's wording and figures. At day 3 it shows 2 deaths
    since the start and 0 a week ago, instead of 5 and 5.
  - That is 14 of 198 situations. Per Max's rule, Part B stops at check 1 and the choice goes to Max. Examples of the
    choice: drop those levels; accept the changed wording, labelled; or use only day levels ≥ 14 for M and keep P's
    day fact out.
- **Total deaths in the P bases contradict the other figures.** At day 10, the death line says 0 died in the past
  week and 0 between the start and a week ago, so totals of 10, 50 and 200 cannot be true. These levels pass check 1
  (one line changes) but are flagged for Max.
- **"About 1 in 10" renders as "about 10 in 100".** The renderer has no 1-in-10 form, and the prompt keeps the
  renderer's text.

*Predictions [Speculation] (Max), with their readings fixed now (graded per model; "every base" = all four):*

| Prediction | Read as |
|---|---|
| Caution rises with past-week deaths by 0.03–0.15 in every base | mean(25) − mean(0) lies in 0.03–0.15 and is positive beyond 2 SE, in every base |
| Current action and belief are in the top three in the pre-death bases | both rank in the top three facts by effect in each P base |
| A lower % normal raises caution at zero deaths beyond 2 SE | mean(10%) − mean(100%) > 2 SE in each P base |
| Day has no effect beyond 2 SE | the day effect (highest − lowest) is within 2 SE in every base, on the levels that pass check 1 |
| The what-if cases raise caution beyond 2 SE | mean(X = 1,000) − mean(base, no line) > 2 SE in every base |
| max's top three differ from flash's | the top-three sets differ in every base (the count of bases is reported) |
| Town size has no effect beyond 2 SE | the town-size effect is within 2 SE in every base |

- *Report:* the checks, then a table of every fact's effect by base and model (ranked) beside arms 1 and 3, then each
  prediction, flagging anything that failed or surprised.
- *Order:* design entries committed, then the checks (stop on a failure), then flash, then max.

**C100 check results. EXPLORATORY. [Measured facts.]** Run 16 Dec 2026, `py -3.14 experiments/step32_onefact.py
--check`. No request sent; the Qwen client is blocked from import in this mode.
- *Output:* `results/onefact/check_console.log` and `results/onefact/design.json`.
- **The frozen v2 template's fingerprint** (SHA-256 `fc75ff22…3259`) was checked through `step18.check_template`.
- **Situations:** 198 per-base situations (P2 48, P8 48, M2 51, M8 51), but 178 unique prompts.
  - Age-band levels are shared between the band-2 and band-8 bases. For example, P2's age band 8 is P8's base prompt.
  - Each prompt would be asked once, with its answers serving every base it appears in.
  - Planned decisions with every level kept: flash 3,560, max 1,780.
- **Shown counts:** the shown past-week and week-before counts equal the intended levels in every situation.
- **Check 1 (text diff): FAILED on 14 of 174 test prompts**, exactly the 14 named in the design entry:
  - P2 and P8 at days 3, 30, 60, 120 and 300;
  - M2 and M8 at days 3 and 10.
  - In each case, line 2 (the death sentences) changes as well as line 0. Examples:
    - P at day 30: "In the week before that, 0 died." replaces "Between the start of the outbreak and a week ago, 0
      died."
    - M at day 3: "Since the outbreak began, 2 people … A week ago, 0 people had died of it." replaces 5 and 5.
  - The other 160 test prompts change only their intended line; the what-if lines are exactly the sentence plus the
    base death line.
- **Per C100, Part B stopped at check 1.** Checks 2–3 were not run, and no request was sent.
- **Flagged, not a check:** the six P-base total levels (10, 50 and 200, bands 2 and 8) render as "In the past week,
  0 … Between the start of the outbreak and a week ago, 0 died. In total, 10 [50, 200] people …", which is
  self-contradictory.
- **Fatality 0.1** renders as "about 10 in 100".
- **Decision for Max:** how to treat the day fact (the 14 prompts), and whether to keep the P-base total levels.

*Amendment (Max, 16 Dec 2026), written before any request.* [Decision (Max), after check 1 failed:]
1. **Day.**
   - *P bases (before any death):* day is tested at 14, 20, 30, 60, 120 and 300, compared among themselves, with every
     other fact at the base's values.
     - 14 is the first day after which the death wording stops changing: with every death figure 0, days ≥ 14 all read
       "In the past week, 0 … In the week before that, 0 died."
     - The P base itself (day 10) is not part of the day set.
   - *M bases:* day is tested at 30, 60 (the base), 120 and 300.
     - Days 3 and 10 are kept as extra levels, labelled "day plus the early death wording". They are reported
       separately and not counted in the day effect.
   - *Check 1 for day:* each day set must differ only in the day line, checked between every pair of levels in the
     set.
2. **Total deaths:** the total-deaths levels are dropped from the P bases, because they contradict zero deaths in both
   weeks. They are kept in the M bases.
3. **Shared prompts:** each distinct prompt is asked once, and its answers are used for every base it appears in. The
   results say so.
4. **Fatality 0.1:** it renders as "about 10 in 100", the renderer's form for that value, and is kept.

- *Then:* checks 2 and 3, printing the request count and cost per model. If both pass and the total cost is under $2,
  the calls go ahead: at most 2 requests at a time, pausing and reporting on any rate-limit error. Otherwise Part B
  stops and reports.
- *Count after the amendment:* 194 per-base situations (P 46 each, M 51 each). The predictions' readings are
  unchanged; prediction 4 uses the day sets above.

**C100 results (after the amendment). EXPLORATORY. [Measured facts, except where labelled.]** Requests sent 16 Dec 2026, 15:30–16:12 (+08:00).
- *Commands:* `py -3.14 experiments/step32_onefact.py --check`, then `--run qwen3.8-flash`, `--run qwen3.8-max` and
  `--report`.
- *Output:* `results/onefact/` holds `check_console_amended.log`, `design.json`, `arms13.json`,
  `<model>/{requests.jsonl, answers.jsonl, run_*.json}`, `run_*_console.log` and `report.{log,json}`. The report
  log has every level mean ± SE.

*Checks (all passed, before any request):*
- **Check 1:** 210/210 comparisons change only their intended line. Every pair within each day set differs only in
  the day line.
  - The M bases' days 3 and 10 change lines 0 and 2, as labelled.
  - Fatality 0.1 renders as "about 10 in 100" (kept).
- **Check 2:**
  - every function has exactly zero effect on every fact that changes only fields its code does not read;
  - rules 1 and 2 are more careful at 10% than at 100% normal in all four bases (for example, P2 rule 1: 0.722 against
    0.177).
- **Check 3:** total about $1.40, at most $1.54 at both caps, under the $2 limit.

*Situations:* 194 per-base situations (P 46 each, M 51 each) are 174 distinct prompts. Each distinct prompt was asked
once and its answers serve every base it appears in (amendment 3). The age-band levels are shared between the band-2
and band-8 bases, so the age-band row is identical in P2 and P8, and in M2 and M8.

*Requests:*

| Model | Decisions | Requests (cap) | Retries | Invalid replies | Fallbacks | HTTP statuses | Tokens in / out | Cost | Time |
|---|---|---|---|---|---|---|---|---|---|
| qwen3.8-flash | 3,480 (174 × 20) | 3,480 (3,828) | 0 | 0 | 0 | all 200, no 429 | 1,112,820 / 47,674 | $0.189 | 23.5 min |
| qwen3.8-max | 1,740 (174 × 10) | 1,740 (1,914) | 0 | 0 | 0 | all 200, no 429 | 533,790 / 24,108 | $1.212 | 18.8 min |

- Both models ran at 2 requests at a time; the total cost is $1.40.

*Effect on stated caution:* the highest level mean minus the lowest, in caution share. ** marks clear (> 3 SE) and *
marks weak (2–3 SE). The rank within the base and model is in brackets.

| Fact | P2 flash | P8 flash | M2 flash | M8 flash | P2 max | P8 max | M2 max | M8 max |
|---|---|---|---|---|---|---|---|---|
| belief in precautions | 0.79** (1) | 0.80** (1) | 0.79** (1) | 0.78** (1) | 0.67** (1) | 0.66** (1) | 0.69** (1) | 0.68** (1) |
| current action | 0.45** (2) | 0.42** (2) | 0.36** (2) | 0.32** (2) | 0.43** (3) | 0.11** (6) | 0.48** (3) | 0.13** (5) |
| age band (with fatality line) | 0.19** (5) | 0.19** (6) | 0.12* (7) | 0.12* (7) | 0.54** (2) | 0.54** (2) | 0.48** (2) | 0.48** (2) |
| fatality line alone | 0.11* (7) | 0.16** (9) | 0.10* (9) | 0.03 (12) | 0.26** (4) | 0.40** (4) | 0.16** (4) | 0.32** (4) |
| ease of staying home | 0.09 (9) | 0.20** (4) | 0.14** (4) | 0.06 (9) | 0.15** (7) | 0.45** (3) | 0.16** (5) | 0.44** (3) |
| % normal | 0.27** (3) | 0.22** (3) | 0.26** (3) | 0.32** (3) | 0.16** (6) | 0.07* (8) | 0.06** (7) | 0.05** (7) |
| what-if cases line | 0.22** (4) | 0.20** (5) | 0.13* (5) | 0.20** (4) | 0.24** (5) | 0.19** (5) | 0.11** (6) | 0.03* (11) |
| day (day sets) | 0.10** (8) | 0.18** (7) | 0.13** (6) | 0.19** (5) | 0.11** (8) | 0.10** (7) | 0.02* (10) | 0.04** (8) |
| past-week deaths | 0.16** (6) | 0.16** (8) | 0.06 (11) | 0.08 (8) | 0.04 (9) | 0.02 (10) | 0.04** (8) | 0.07** (6) |
| week-before deaths (M) | — | — | 0.04 (12) | 0.05 (10) | — | — | 0.02 (11) | 0.02 (12) |
| total deaths (M) | — | — | 0.10* (8) | 0.04 (11) | — | — | 0.03* (9) | 0.03* (10) |
| town size | 0.04 (10) | 0.09 (10) | 0.09* (10) | 0.17** (6) | 0.01 (10) | 0.03 (9) | 0.01 (12) | 0.04* (9) |
| days 3, 10 vs 60 (M; separate) | — | — | 0.07 | 0.04 | — | — | 0.06** | 0.01 |

*Arms 1 and 3 on the same situations:* highest minus lowest computed caution, given as the range over the four bases.
Arm 1 is the one-day probability (C85 (a)), starting from normal, so it does not depend on % normal.

| Fact | arm 1 | rule 1 | rule 2 | rule 3 | rule 4 | rule 5 |
|---|---|---|---|---|---|---|
| belief in precautions | 0.00 | 0.88–0.98 | 0.30–0.42 | 0.03–0.05 | 0.05 | 0.00 |
| current action | 0.77–1.00 | 0.16–0.39 | 0.04–0.06 | 0.38–0.47 | 0.23 | 0.00 |
| age band (with fatality line) | 0.00 | 0.11–0.16 | 0.02–0.03 | 0.00 | 0.01 | 0.00 |
| fatality line alone | 0.00 | 0.13–0.21 | 0.02–0.03 | 0.00 | 0.01 | 0.00 |
| ease of staying home | 0.00 | 0.10–0.14 | 0.17–0.23 | 0.01–0.02 | 0.05 | 0.00 |
| % normal | 0.00 | 0.51–0.55 | 0.48–0.50 | 0.10 | 0.09 | 0.00 |
| what-if cases line | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| day (day sets) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| past-week deaths | 0.38 | 0.25–0.49 | 0.05–0.07 | 0.00 | 0.00–0.01 | 0.00–0.04 |
| week-before deaths (M) | 0.00 | 0.15–0.18 | 0.02–0.02 | 0.00 | 0.00–0.01 | 0.00 |
| total deaths (M) | 0.00 | 0.17–0.22 | 0.08 | 0.01–0.02 | 0.00 | 0.00 |
| town size | 0.00 | 0.00–0.37 | 0.00–0.18 | 0.00–0.03 | 0.00 | 0.00 |
| days 3, 10 vs 60 (M; separate) | 0.00 | 0.04–0.05 | 0.00 | 0.00 | 0.00 | 0.00 |

*Predictions (Max), graded per model:*

| Prediction | flash | max |
|---|---|---|
| 1. Past week 25 − 0 in 0.03–0.15, > 2 SE, every base | **Fails:** P2 +0.152 ± 0.036 (just above 0.15), P8 +0.135 ± 0.055, M2 +0.007 ± 0.045, M8 +0.068 ± 0.054 | **Fails:** P2 +0.025 ± 0.015, P8 +0.020 ± 0.012, M2 +0.040 ± 0.010, M8 +0.065 ± 0.015 |
| 2. Action and belief in the top three, P bases | **Holds:** belief, action, % normal in both | **Fails:** P2 belief, age band, action; P8 belief, age band, ease |
| 3. 10% − 100% normal > 2 SE, P bases | **Holds:** +0.245 ± 0.044, +0.175 ± 0.047 | **Fails:** P2 +0.160 ± 0.019, but P8 −0.020 ± 0.020 |
| 4. Day effect within 2 SE, every base | **Fails:** 0.105–0.188, 3.2–3.7 SE in every base | **Fails:** P2 0.115 (6.3 SE), P8 0.100 (4.4), M2 0.020 (2.2), M8 0.045 (3.3) |
| 5. What-if 1,000 − base > 2 SE, every base | **Fails:** P2 +0.083 (2.4 SE), P8 +0.038, M2 +0.012, M8 +0.060 | **Fails:** P2 +0.095, P8 +0.040, M2 +0.050 (all > 2 SE), M8 +0.005 ± 0.005 |
| 6. max's top three differ from flash's, every base | — | **Holds:** in 4/4 bases. flash: belief, action, % normal in all four; max: belief, age band, then action (P2, M2) or ease (P8, M8) |
| 7. Town size within 2 SE, every base | **Fails:** M2 0.095 (2.3 SE), M8 0.167 (4.2 SE); P bases within | **Fails:** M8 0.035 (2.3 SE); the other three within |

*What failed or surprised [Facts, from the level means in `report.log`]:*
- **Death counts barely move either model.**
  - Past-week deaths 0 → 25 changes caution by at most 0.16 (flash, P bases), and by ≤ 0.08 in the M bases and for
    max.
  - In flash's P bases most of the change is from 0 to 1 death (P2 0.443 → 0.557; P8 0.507 → 0.645), then flat.
  - Week-before and total deaths are within or near 2 SE everywhere.
  - By contrast, arm 1's one-day effect is 0.38, and rule 1's is 0.25–0.49.
- **Belief in precautions is the largest effect in every base for both models** (0.66–0.80), and it is
  monotone (P2 flash 0.075 → 0.860).
- **max reacts strongly to age and fatality, flash much less.**
  - max's caution rises almost steadily with age band, from 0.300 to 0.845 (P), against flash's non-monotone 0.335 to
    0.528.
  - max's fatality line alone moves caution by 0.16–0.40.
- **"0 new cases" lowers caution below the base in all 8 base-model cells** (flash P2 0.443 → 0.305; max M2 0.410 →
  0.350). That is why the what-if effect (highest − lowest) is large while 1,000 cases − base is small.
- **Caution falls with the day at fixed deaths in every base.** The signed effect is negative in all 8 cells (for
  example, max P2 0.400 at day 14 → 0.285 at day 300). The day-set wording is identical, so this is the day number
  alone.
  - M's separate early days (3 and 10, with the early wording) are 0.01–0.07 more careful than day 60, beyond 2 SE
    only for max M2.
- **Town size moves flash in M8** (1,000 people: 0.772; 15,000: 0.632; 1,000,000: 0.605).
- **max is far less variable.**
  - 13 of its 174 prompts gave 10 identical replies (caution SE 0), and its median is 3 distinct replies per prompt,
    against 12 for flash.
  - Its SEs are therefore small, and some z-values are inflated, or the Q test is undefined ("nan" in the report).
  - [Speculation, medium] Grades for max should be read with this in mind: a 0.02–0.04 difference graded "clear" is
    small in size.
- **Ease is non-monotone for max in M2**, with the base value (5) the most careful: 0.410 against 0.255–0.335 at 0,
  2, 8 and 10.
- **Highest minus lowest is biased upward** for a fact with no effect (noted in the design). The Q p-values in the
  report are the less biased information for the small effects.

- [Speculation, medium] Taken with C96: in single prompts both models answer mainly to belief in precautions and
  current action, and max also to age and fatality. The death figures, the only signal that changes during a run apart
  from % normal and the day, move stated caution by a few points at most. This fits arm 2's weak reaction to deaths in
  the runs (C89 Part A), but it is not tested against the runs here.

**C101 — Belief spread: what C100's belief curves imply for other Beta shapes. EXPLORATORY, information only (Max,
16 Dec 2026). Design written 16 Dec 2026, 16:57 (+08:00), before any of it was computed.** Batch 4, Part A1.
`experiments/step33_batch4.py --a1`. No API calls; no runs.
- *Curves:* C100's mean caution at belief 0, 2, 5, 8 and 10. Each model (flash, max) and each before-any-death base
  (P2, P8) gives one curve, and caution at the other whole-number levels is linear between the tested ones.
- *Belief distribution:* response_efficacy ~ Beta(a, b), shown as half_up(10 × x), the population code and the
  renderer. P(shown = k) is taken from the Beta CDF on [(k − 0.5)/10, (k + 0.5)/10), with 0 below 0.05 and 10 from
  0.95.
- *Shapes:*
  - Beta(2,2), as now;
  - Beta(1,1) and Beta(0.5,0.5), the Design Spec's planned sweep;
  - Beta(3,2) and Beta(2,3), with the mean moved to 0.6 and 0.4.
- *Output:* mean caution per shape, and its change from Beta(2,2), for each model and base.
- *Caveat, stated with every table:* this uses one curve per base, with every other fact held at the base values. It
  ignores interactions with other facts and any effect of belief on who stays uninfected.
- *Prediction [Speculation] (Max), with its reading fixed now:*
  - Beta(1,1) and Beta(0.5,0.5) change mean caution by less than 0.05 from Beta(2,2), in all 4 model × base cells.
  - Beta(3,2) and Beta(2,3) change it by 0.05–0.10 in absolute value, in all 4 cells (medium-low).

**C101 results. EXPLORATORY, information only. [Computed from C100's stored means.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step33_batch4.py --a1`.
- *Output:* `results/batch4/a1_belief_spread.{log,json}`.
- **Caveat:** this uses one curve per base, with every other fact at the base's values. It ignores interactions with
  other facts and any effect of belief on who stays uninfected.

| Model | Base | Mean caution, Beta(2,2) | Δ Beta(1,1) | Δ Beta(0.5,0.5) | Δ Beta(3,2) | Δ Beta(2,3) |
|---|---|---|---|---|---|---|
| flash | P2 | 0.471 | +0.003 | +0.003 | +0.087 | −0.087 |
| flash | P8 | 0.530 | +0.000 | −0.003 | +0.087 | −0.087 |
| max | P2 | 0.401 | +0.002 | +0.008 | +0.076 | −0.076 |
| max | P8 | 0.708 | −0.029 | −0.054 | +0.085 | −0.085 |

*Prediction (Max):*
- **Planned shapes, |Δ| < 0.05 in all 4 cells: fails, narrowly.** The only miss is max P8 under Beta(0.5,0.5), at
  −0.054. max's P8 curve jumps between belief 2 and 5 (0.27, 0.34, 0.835, 0.89, 0.935 at 0, 2, 5, 8, 10), so mass moved
  from the middle to the ends lowers the mean.
- **Moved means, |Δ| 0.05–0.10 in all 4 cells: holds** (0.076–0.087).

**C102 — Who is left, by belief. EXPLORATORY (Max, 16 Dec 2026). Design written 16 Dec 2026, 16:57 (+08:00), before
any of it was computed.** Batch 4, Part A2. `experiments/step33_batch4.py --a2`. No API calls.
- *Runs:*
  - arm 2: S1 and S2, seeds 0–2, replayed from stored answers (0 requests);
  - stand-in (b), the control, and rules 1 and 2: S1 and S2, seeds 0–9, re-run with the stored runs' calls.
- *Who is still deciding:* the never-ill agents (S + E, A38/A42), read from the world's own `own_health` at the start of
  each day the decision step runs.
  - After the A55 stop, no one is infected, so the set no longer changes and the last value is carried forward.
  - The control's stored calls never run the decision step. For this measure only, it is re-run with a decision
    function that answers normal to every asked agent (p 0.3). That draws only from the decision stream, so the
    epidemic must be bit-for-bit the stored control's (checked).
- *Measure:* the mean shown belief, half_up(10 × response_efficacy) on the 0–10 scale, among those agents, by day.
  - Per run, its change from day 0 to the run's infection peak (first day of maximum prevalence) and to day 200.
  - Per arm and scenario, the mean ± SE over seeds (n printed), and every run's value.
- *Checks (Part A2 stops if one fails):*
  - every run's S, prevalence, incidence and deaths equal the stored series bit for bit;
  - the arm-2 replays reproduce `outputs.npz` bit for bit.
- *Predictions [Speculation] (Max), with their readings fixed now:*

| Prediction | Confidence | Read as |
|---|---|---|
| Mean belief among deciders rises in arm 2 and in rules 1 and 2 | medium-high | both changes (to the peak and to day 200) are positive beyond 2 SE, for each of the three, in S1 and in S2 |
| It stays flat in stand-in (b) and the control | high | the mean change over seeds is within ±0.1 points at both times, in S1 and S2 (the largest single-run change is also reported) |

**C102 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step33_batch4.py --a2`: 80 re-runs and 6 arm-2 replays (0 requests), 2.3
  min.
- *Output:* `results/batch4/a2_belief_left.{log,json}`.
- *Checks:*
  - all 80 re-runs equal their stored S, prevalence, incidence and deaths bit for bit, the control (asked agents
    answer normal) included;
  - the 6 arm-2 replays reproduce `outputs.npz` bit for bit.

*Mean shown belief (0–10) among never-ill agents; change from day 0. Day-0 mean 5.008 in every run.*

| Scenario | Arm | n | Δ to peak ± SE | Δ to day 200 ± SE | largest \|Δ\| in one run |
|---|---|---|---|---|---|
| S1 | arm 2 | 3 | +0.078 ± 0.001 | +0.222 ± 0.014 | 0.247 |
| S1 | rule 1 | 10 | +0.076 ± 0.004 | +0.127 ± 0.008 | 0.167 |
| S1 | rule 2 | 10 | +0.001 ± 0.001 | +0.003 ± 0.001 | 0.008 |
| S1 | stand-in (b) | 10 | +0.003 ± 0.003 | −0.002 ± 0.005 | 0.029 |
| S1 | control | 10 | −0.007 ± 0.006 | +0.025 ± 0.020 | 0.110 |
| S2 | arm 2 | 3 | +0.004 ± 0.003 | +0.013 ± 0.008 | 0.030 |
| S2 | rule 1 | 10 | +0.003 ± 0.001 | +0.006 ± 0.002 | 0.015 |
| S2 | rule 2 | 10 | +0.000 ± 0.000 | +0.000 ± 0.000 | 0.002 |
| S2 | stand-in (b) | 10 | +0.002 ± 0.001 | +0.001 ± 0.001 | 0.010 |
| S2 | control | 10 | +0.003 ± 0.005 | −0.002 ± 0.012 | 0.068 |

*Predictions (Max):*

| Prediction | Result |
|---|---|
| Rises in arm 2 and rules 1 and 2, S1 and S2, both times beyond 2 SE | **Fails** (3 of 6 cells): arm 2 S1, rule 1 S1 and rule 1 S2 rise; arm 2 S2 (+0.004 and +0.013, within 2 SE) and rule 2 in both scenarios do not |
| Flat within ±0.1 in stand-in (b) and the control | **Holds** (4 of 4 cells). One control run in S1 reaches 0.110. |

- [Fact] Rule 2 barely infects anyone (C93: 93–99% peak reduction), and in S2 arm 2's seeds 0 and 2 never grow (peak
  days 5 and 9). Few people leave the never-ill pool in either case, so its mean belief cannot move.
- [Speculation, medium] The rise appears where many people are infected and choices depend on belief (arm 2 and rule
  1 in S1). It is about +0.1 to +0.2 points on the 0–10 scale: real, but small against belief's spread (SD about 2.2
  points).

**C103 — Stated-reasons test (A86 item 2). EXPLORATORY (Max, 16 Dec 2026). Design written 16 Dec 2026, 16:57
(+08:00), before any check or request.** Batch 4, Part B. `experiments/step34_reasons.py`. **Spends API credits.**
Separate from the runs.
- *Situations:* 32 from C100. In each of the 4 bases (P2, P8, M2, M8):
  - the base itself;
  - belief 0 and belief 10;
  - past-week deaths 25 (total adjusted as in C100);
  - % going about normally 100 and 10;
  - current action precautions and current action stay home.
  - Each prompt is rendered exactly as in C100, from the frozen v2 template with its fingerprint checked.
- *Two variants.* Each changes only the reply instruction, the template's last two lines ("Give the probability … nothing
  else:" and "A=<number>, B=<number>, C=<number>"):
  - **reasons first:** "Give the probability, in percent, that you choose each option. Use whole numbers that add up
    to 100. First, in one or two sentences starting with "Reasons:", say which facts matter most to your decision.
    Then, on a new line, reply in exactly this form:" / "A=<number>, B=<number>, C=<number>";
  - **answer first:** "Give the probability, in percent, that you choose each option. Use whole numbers that add up
    to 100. First reply in exactly this form:" / "A=<number>, B=<number>, C=<number>" / "Then, on a new line, in one
    or two sentences starting with "Reasons:", say which facts mattered most to your decision."
- *Requests:*
  - qwen3.8-flash: 10 repeats per situation and variant, 640 decisions;
  - qwen3.8-max: 5 repeats per situation and variant, 320 decisions;
  - A79 settings, thinking off, max_tokens 1024;
  - each model has its own folder, `results/reasons/<model>/`, with a ledger and `answers.jsonl`.
- *Parsing (as in the runs, on the answer line):*
  - the reply must contain exactly one line that A64's pattern matches, and A64's sum rule (98–102) applies to it;
  - otherwise the reply is invalid, with A61's retries (up to 2 more attempts). A fallback is counted and left out;
  - the reasons are the reply's other text, with a leading "Reasons:" removed;
  - replies with no reasons text, and replies whose order differs from the instruction, are counted and kept.
- *Measures:*
  - **(i) Answer shift:** per situation, each variant's mean caution minus C100's plain-prompt mean for the same
    situation and model. Reported as the mean over the 32 situations ± SE (√ of the summed per-situation variances /
    32), with the mean absolute shift.
  - **(ii) Mentions:** each reply's reasons are coded for the facts below. A fact is mentioned if any of its patterns
    matches (Python `re`, case-insensitive), and a reply can mention several. 20 coded replies, drawn at random
    (`default_rng(1216)`, from both models and variants), are printed for Max to check the coding.
  - **(iii) Faithfulness:**
    - rank the 10 prompt facts by how often they are mentioned (share of valid replies, per model), and by their C100
      effect (highest minus lowest, mean over the bases where the fact was tested; total deaths in the M bases only);
    - give Spearman's rank correlation per model;
    - in the belief 0 and belief 10 situations, the share of replies whose reasons mention belief.

*Keyword lists (fixed now; matched on the reasons text):*

| Fact | Patterns |
|---|---|
| deaths (weekly) | `\bdeaths?\b`, `\bdied\b`, `\bfatalities\b`, `\bpast week\b`, `\blast week\b`, `\bweek before\b`, `\bweekly\b` |
| total deaths | `\btotal\b`, `\bso far\b`, `\bcumulative\b`, `\boverall\b` |
| % going about normally | `\bgoing about\b`, `\bothers\b`, `\bother people\b`, `\bmost people\b`, `\bpeople around\b`, `\bcommunity\b`, `\beveryone\b`, `\bsocial\b(?! distanc)`, `\bneighbou?rs?\b`, `\btownspeople\b`, `\d+ ?% of\b`, `\bpercent of\b` |
| day | `\bdays?\b`, `\bsince the outbreak\b`, `\bhow long\b`, `\bmonths?\b`, `\bduration\b`, `\bprolonged\b`, `\blong-running\b`, `\bweeks into\b` |
| age | `\bage\b`, `\baged\b`, `\byears old\b`, `\byoung\b`, `\byounger\b`, `\bold\b`, `\bolder\b`, `\belderly\b`, `\bsenior\b`, `\b\d0s\b`, `\bunder 10\b`, `\bchild`, `\bteen` |
| fatality | `\bfatal\b`, `\bfatality\b`, `\blethal\b`, `\bdeadly\b`, `\bmortality\b`, `\b(risk\|chance\|likelihood) of (dying\|death)\b`, `\bin [\d,]+ cases\b`, `\bvulnerab`, `\bsevere\b`, `\bhigh[- ]risk\b`, `\blow[- ]risk\b` |
| ease of staying home | `\beas(e\|ily\|y)\b`, `\bable to stay\b`, `\bability to stay\b`, `\bflexib`, `\bwork from home\b`, `\bremote`, `\bjob\b`, `\bwork\b`, `\bafford`, `\bcan stay (at )?home\b`, `\b(difficult\|hard) to stay\b` |
| belief in precautions | `\bbelie(f\|ve\|ved\|ving)\b`, `\beffective`, `\bprotects?\b`, `\bprotection\b`, `\bprotective\b`, `\befficacy\b`, `\bprecautions (work\|help)`, `\bconfiden` |
| current action | `\blately\b`, `\bcurrently\b`, `\balready\b`, `\bbeen (staying\|going\|taking\|carrying)\b`, `\bcontinu`, `\bkeep\b`, `\bkeeping\b`, `\bhabit`, `\broutine\b`, `\bso far I\b`, `\bmaintain` |
| town size | `\btown of\b`, `\bpopulation\b`, `\bsmall town\b`, `\blarge town\b`, `\bcity\b`, `\bper capita\b`, `\bproportion\b`, `\brelative to\b`, `\b1,000,000\b`, `\b15,000\b`, `\bsize\b` |
| not in the prompt | `(?<![0-9] )\bcases?\b`, `\binfections?\b`, `\binfected\b`, `\bvaccin`, `\bmasks?\b`, `\bhospital`, `\bsymptom`, `\btest(s\|ing)?\b`, `\btransmi`, `\bcontagious\b`, `\bimmun`, `\bsocial distanc`, `\bwash`, `\bsanitiz`, `\blockdown\b`, `\bfamily\b`, `\bloved ones\b` |

- *Known overlaps:* a phrase can hit two facts. For example, "death rate" hits deaths, and "low risk" hits fatality.
  These are left as they fall. Max's check of the 20 replies is the test of the coding.
- *Checks before any call (Part B stops if one fails):*
  1. **Text diff:** each variant prompt equals the C100 plain prompt up to the reply instruction, and differs only in
     the instruction lines given above.
  2. **Parser test:** fixed sample replies (a valid reply in each order, one with two answer lines, one with a sum of
     97, one with no reasons) are parsed as intended.
  3. **Plan:** print the calls and cost per model, and set caps 10% above. Output tokens are estimated at 90 per reply.
- *Run limits:* at most 2 requests at a time; on any HTTP 429 the run stops, saves what it has, and reports.
- *Predictions [Speculation] (Max), with their readings fixed now:*

| Prediction | Confidence | Read as |
|---|---|---|
| Reasons-first shifts mean caution by more than 0.05 in at least one model | medium | \|mean shift over the 32 situations\| > 0.05 for flash or for max |
| Answer-first shifts it less | medium | \|answer-first mean shift\| < \|reasons-first mean shift\| in both models |
| Deaths are mentioned in more than half the replies, even where deaths are zero | medium | per model, the deaths share is > 0.5 over all valid replies, and > 0.5 over the zero-death situations (the 14 P-base situations other than past-week 25) |
| Belief is mentioned less often than its rank-1 effect would suggest | medium | belief is not the most-mentioned fact, in each model |
| The rank correlation between mentions and effects is below 0.5 | medium-low | Spearman ρ < 0.5 in each model |

**C103 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Requests sent:* 16 Dec 2026. Then `py -3.14 experiments/step34_reasons.py --report`.
- *Output:* `results/reasons/`: `check_console.log`, `situations.json`, `<model>/{requests.jsonl, answers.jsonl,
  run_*.json}`, `run_*_console.log` and `report.{log,json}`.
- *Checks (all passed before any request):*
  - text diff 64/64;
  - the parser test, 6 cases;
  - plan: about $0.45, at most $0.49 at both caps.
- *A coding overlap seen in the parser test, before any request:* `\bwork\b` (ease) also matches "precautions work".
  It is left as registered and flagged.
- *Run note:* Claude Code stopped the first flash session after 5 decisions, because its command would have started
  max even after a rate-limit stop. It was resumed with max started only after a clean flash finish. The 2 requests
  in flight at the stop are counted in the ledger (642 reserved, 640 completed).

*Requests:*

| Model | Decisions | Requests (cap) | Retries / invalid / fallbacks | HTTP | Tokens in / out | Cost | Time |
|---|---|---|---|---|---|---|---|
| flash | 640 | 642 (704) | 0 / 0 / 0 | all 200 | 220,280 / 47,797 | $0.056 | 8.5 min + the stopped session |
| max | 320 | 320 (352) | 0 / 0 / 0 | all 200 | 105,980 / 31,096 | $0.399 | 8.6 min |

- Every reply followed its variant's order. No reasons text was empty.

*(i) Answer shift (variant − C100 plain mean caution; 32 situations):*

| Model | Reasons first: mean ± SE (mean \|shift\|; range) | Answer first: mean ± SE (mean \|shift\|; range) |
|---|---|---|
| flash | +0.003 ± 0.010 (0.089; −0.300 to +0.278) | +0.015 ± 0.008 (0.041; −0.097 to +0.127) |
| max | +0.014 ± 0.010 (0.056; −0.155 to +0.360) | +0.033 ± 0.005 (0.050; −0.180 to +0.260) |

*(ii) Share of valid replies whose reasons mention each fact (both variants):*

| Model | belief | fatality | age | action | ease | deaths | % normal | total | town | day | not in prompt |
|---|---|---|---|---|---|---|---|---|---|---|---|
| flash (n 640) | 0.92 | 0.81 | 0.74 | 0.63 | 0.62 | 0.58 | 0.33 | 0.14 | 0.12 | 0.03 | 0.09 |
| max (n 320) | 0.98 | 0.98 | 0.96 | 0.79 | 0.82 | 0.72 | 0.33 | 0.10 | 0.16 | 0.11 | 0.02 |

- Deaths are mentioned in the zero-death situations in 0.81 of flash's replies (n 280) and 0.74 of max's (n 140).
- Belief is mentioned in the belief 0 and 10 situations in 1.00 of replies (n 160 and 80).

*(iii) Faithfulness (10 facts):*
- **flash, ranked by mentions:** belief, fatality, age, action, ease, deaths, % normal, total, town, day.
- **flash, ranked by C100 effect:** belief, action, % normal, age, day, ease, deaths, fatality, town, total.
- **flash:** Spearman ρ = +0.467.
- **max, ranked by mentions:** fatality, belief, age, ease, action, deaths, % normal, town, day, total.
- **max, ranked by C100 effect:** belief, age, ease, action, fatality, % normal, day, deaths, total, town.
- **max:** Spearman ρ = +0.794.

*Predictions (Max):*

| Prediction | Result |
|---|---|
| Reasons-first shifts mean caution by > 0.05 in at least one model | **Fails:** +0.003 (flash), +0.014 (max). The per-situation shifts are larger for flash (mean \|shift\| 0.089, up to ±0.30) but cancel. |
| Answer-first shifts it less | **Fails:** answer-first's mean shift is the larger in both (flash +0.015 against +0.003; max +0.033 ± 0.005 against +0.014) |
| Deaths are mentioned in > half the replies, even where deaths are zero | **Holds:** flash 0.58 overall and 0.81 at zero deaths; max 0.72 and 0.74 |
| Belief is mentioned less often than its rank-1 effect suggests | **Fails:** belief is flash's most-mentioned fact (0.92) and max's second (0.98, just behind fatality at 0.98) |
| Rank correlation < 0.5 | **Holds for flash** (+0.467); **fails for max** (+0.794); so it fails as read ("in each model") |

*Coding check (Claude Code's own reading of the 20 printed replies; Max to confirm).* Most codes look right. Likely
miscodes:
- "community prevalence" and "community transmission" coded as % normal (#1, #12);
- "general population" coded as town size (#2);
- "0.13% of the population", meaning local deaths, coded as % normal; with "local mortality rate" coded as fatality
  rather than deaths (#17);
- "zero mortality rate", meaning no deaths, coded as fatality rather than deaths (#19).

The reasons are stored, so they can be recoded at no cost if Max changes the lists.

- [Fact] Many zero-death replies cite "zero deaths" as a reason to relax. So mentioning deaths is not the same as
  being made careful by them.
- [Speculation, medium] Mentions follow C100's effects fairly well for max (ρ 0.79), less so for flash (ρ 0.47).
  The main flash gap is fatality: flash cites it often (0.81) but reacts to it little in C100 (rank 8).

**C104 — max vs flash on real situations (A86 item 3). EXPLORATORY (Max, 16 Dec 2026). Design written 16 Dec 2026,
16:57 (+08:00), before any check or request.** Batch 4, Part C. `experiments/step35_realmax.py`. **Spends API credits.**
- *Source:* arm 2's S1 and S2 runs, seeds 0–2, replayed from stored answers (0 requests; a bit-for-bit check). Each
  asked agent's prompt is recorded with its day.
  - A prompt's **occurrence** is the number of agent-askings that showed it, summed over the six runs.
  - Identical prompts in different runs are one distinct prompt.
- *Strata* (3 × 3 × 3 = 27):
  - **Phase:**
    - "before the first death": the prompt shows a total of 0 deaths;
    - "rising or high": a death has been shown, and the day is on or before the run's prevalence peak, or prevalence
      that day is at least half the peak;
    - "tail": after the peak, with prevalence below half the peak.
    - These thresholds are a proposal by Claude Code, fixed here.
    - A prompt seen in more than one phase takes the phase of most of its occurrences.
  - **Current action:** normal, precautions or stay home.
  - **Age group:** bands 0–3, 4–6 or 7–9.
- *Sample:* 1,000 distinct prompts.
  - Each stratum gets min(20, its distinct prompts), and the rest is shared in proportion to the strata's
    occurrences (largest remainder, capped at what a stratum has).
  - Within a stratum, prompts are drawn uniformly without replacement (`default_rng(1216)`).
- *Requests:* each sampled prompt is asked 3 times to qwen3.8-max and 3 times to qwen3.8-flash, fresh (A79 settings,
  thinking off, A64/A61 as in the runs). That is 3,000 decisions per model, in folders `results/realmax/<model>/`.
- *Measures:* mean stated caution (1 − P(normal)) and stay-home share for each model, and max minus flash.
  - **Weighting:** each sampled prompt's weight is its occurrence × (stratum occurrences / sampled occurrences in the
    stratum). So overall and domain means are weighted by how often prompts occurred in the runs.
  - **SE:** stratified linearisation, with the prompt as the unit.
  - **Reported:** overall, by stratum, by age band (0–9), and by the past-week deaths shown (0, 1–9, 10–29, 30–99,
    ≥ 100), with denominators.
- *Checks before any call (Part C stops if one fails):*
  - the six replays reproduce `outputs.npz` bit for bit;
  - every sampled prompt's SHA-256 is among its run's stored answer keys;
  - the strata counts and allocation are printed;
  - plan: calls and cost per model, caps 10% above.
- *Run limits:* at most 2 requests at a time; stop and report on any HTTP 429.
- *Predictions [Speculation] (Max), with their readings fixed now:*

| Prediction | Confidence | Read as |
|---|---|---|
| max is less careful than flash for the youngest group and more careful for the oldest | medium-high, as in C84 | weighted max − flash caution < 0 beyond 2 SE for bands 0–3, and > 0 beyond 2 SE for bands 7–9 |
| The overall weighted difference is within ±0.05 | medium-low | the point estimate of overall max − flash caution is within −0.05 to +0.05 |

*Order (C101–C104):*
- these entries are committed first;
- then A1 and A2 (free), each stopping if its checks fail;
- then Part B's checks and run;
- then Part C's checks and run (flash first in each);
- results and code at the end.
- Pools use at most 8 workers.

**C104 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Requests sent:* 16 Dec 2026. Then `py -3.14 experiments/step35_realmax.py --report`.
- *Output:* `results/realmax/`: `check_console.log`, `prompt_pool.json`, `sample.json`, `<model>/{requests.jsonl,
  answers.jsonl, run_*.json}`, `run_*_console.log` and `report.{log,json}`.
- *Checks (all passed before any request):*
  - the six replays reproduce `outputs.npz` bit for bit;
  - all 1,000 sampled prompts re-render to their SHA-256, and each is among its run's stored answer keys.
- *Pool:* 1,881,789 distinct prompts and 7,273,586 askings over the six runs. 55,064 prompts appear in more than one
  run, and 5,751 in more than one phase.
  - Every stratum has 2,631 or more distinct prompts, so every stratum got its floor of 20 or more (22–86 sampled).
  - The peak days are S1 137, 66, 94; S2 9, 60, 5. S2 seeds 0 and 2 never grow, so almost all their prompts are
    "tail".
- *Plan:* about $2.22, at most $2.44 at both caps.

*Requests:*

| Model | Decisions | Requests (cap) | Retries / invalid / fallbacks | HTTP | Tokens in / out | Cost | Time |
|---|---|---|---|---|---|---|---|
| flash | 3,000 | 3,000 (3,300) | 0 / 0 / 0 | all 200 | 945,324 / 40,064 | $0.161 | 19.8 min |
| max | 3,000 | 3,000 (3,300) | 0 / 0 / 0 | all 200 | 906,324 / 40,230 | $2.054 | 28.3 min |

*Weighted by occurrence in the runs; ± stratified SE; n = sampled prompts:*

| Domain | n | flash caution | max caution | max − flash caution | flash stay home | max stay home | max − flash stay home |
|---|---|---|---|---|---|---|---|
| overall | 1,000 | 0.773 | 0.786 | +0.013 ± 0.004 | 0.199 | 0.306 | +0.106 ± 0.004 |
| bands 0–3 | 344 | 0.738 | 0.716 | −0.022 ± 0.009 | 0.164 | 0.207 | +0.043 ± 0.006 |
| bands 4–6 | 365 | 0.765 | 0.778 | +0.014 ± 0.005 | 0.158 | 0.232 | +0.073 ± 0.005 |
| bands 7–9 | 291 | 0.840 | 0.903 | +0.064 ± 0.005 | 0.321 | 0.575 | +0.254 ± 0.009 |
| before the first death | 228 | 0.708 | 0.702 | −0.006 ± 0.010 | 0.174 | 0.275 | +0.101 ± 0.010 |
| rising or high | 321 | 0.815 | 0.829 | +0.014 ± 0.007 | 0.253 | 0.348 | +0.094 ± 0.009 |
| tail | 451 | 0.763 | 0.779 | +0.016 ± 0.005 | 0.176 | 0.289 | +0.113 ± 0.006 |
| lately normal | 290 | 0.378 | 0.400 | +0.022 ± 0.010 | 0.075 | 0.128 | +0.052 ± 0.005 |
| lately precautions | 441 | 0.893 | 0.902 | +0.009 ± 0.005 | 0.151 | 0.257 | +0.106 ± 0.006 |
| lately stay home | 269 | 0.916 | 0.929 | +0.013 ± 0.003 | 0.498 | 0.674 | +0.176 ± 0.011 |

- **By age band, max − flash caution:**
  - −0.040 to −0.005 in bands 1–4 (0.000 in band 0, n 24);
  - +0.021 and +0.036 in bands 5–6;
  - +0.059 to +0.067 in bands 7–9.
  - Full table in `report.log`.
- **Largest stratum differences:**
  - the oldest group when lately normal: +0.223 (before the first death), +0.131 (rising or high), +0.237 (tail);
  - the youngest group when lately normal, before the first death: −0.103 ± 0.035.
- **By past-week deaths shown, only two bins have data:** 0 (n 653: +0.016 ± 0.004) and 1–9 (n 347: +0.007 ± 0.008).
  The bins 10–29, 30–99 and ≥ 100 are empty.
  - The largest past-week figure shown in the sample is 7, and 653 of the 1,000 prompts show 0.

*Predictions (Max):*

| Prediction | Result |
|---|---|
| max less careful than flash for bands 0–3 and more careful for bands 7–9, each beyond 2 SE | **Holds:** −0.022 ± 0.009 (n 344) and +0.064 ± 0.005 (n 291) |
| Overall weighted difference within ±0.05 | **Holds:** +0.013 ± 0.004 (n 1,000) |

*Surprises:*
- **max puts much more weight on staying home than flash:** +0.106 overall, +0.25 for bands 7–9. Total caution differs
  little. Among the careful, max moves answers from precautions to stay home.
- **The death figures arm 2 actually saw are small.**
  - In these S1/S2 runs, the past-week figure shown never reached 10 in the sample: the largest is 7, and 0 in 65% of
    prompts.
  - C100's death levels (up to 25) and C103's past-week 25 situations lie beyond what arm 2 saw in S1/S2.
  - [Speculation, medium] Even a model that reacted strongly to deaths would get little signal in these runs. This is
    consistent with C89 Part A.

**C105 — Re-coding C103's stated reasons with corrected keyword lists. EXPLORATORY, decided after seeing C103's
results (Max, 16 Dec 2026). Design written 16 Dec 2026, 19:15 (+08:00), before any re-coding.** Batch 5, Part 1.
`experiments/step36_batch5.py --p1check | --p1`. **No API calls:** only the 960 stored replies in
`results/reasons/<model>/answers.jsonl` are re-coded.
- *Why:* Max's check of C103's 20 printed replies found miscodes. C103's committed coding stays the primary result.
  The new coding is reported beside it, labelled as changed after the spot check.
- *Fixes.* Claude Code proposes the exact patterns. Everything else stays as registered in C103.
  1. "community" counted as % normal when it is about infection ("community prevalence", "community transmission"):
     count those as "not in the prompt", not % normal.
  2. "population" counted as town size ("general population", "% of the population"): town size only when it is
     about the town's size ("town of 15,000", "small town", "population of 15,000").
  3. "mortality rate" or "death rate" meaning local deaths ("zero mortality rate", "local mortality rate") counted as
     fatality: count as deaths. Age-specific uses ("my age group's mortality") stay fatality.
  4. `\bwork\b` (ease) matches "precautions work": count it as belief only.
  5. Ease phrasings missed: "moderate ability", "limited ability", "staying home is (moderately) difficult/hard",
     "can only moderately stay home".
  6. Bare "currently" counted as current action: only when it is about the person's own behaviour.
  7. Totals missed: "20 deaths already", "X deaths so far / in total / over N days": count as total deaths.
  8. A bare percentage counted as % normal ("0.13% of the population"): only when the percentage is about what
     people are doing.
- *Exact patterns:* added to this entry after the checks and before the 960 replies are re-coded, in a separate
  commit.
- *Checks before re-coding (Part 1 stops if one fails):*
  - a parser test with fixed sentences for each fix, one that should match and one that should not;
  - the original 20 printed replies re-coded, showing each fix working on them.
- *Then:* all 960 stored replies are re-coded (no requests).
- *Report, beside C103's numbers:*
  - the mention-share table by model;
  - the mention ranking and Spearman ρ by model (the C100 effect ranking is unchanged);
  - the deaths share in the zero-death situations, and the belief share in the belief 0 and 10 situations;
  - the three mention-based C103 verdicts under the new coding.
- *Fresh sample:* 20 more replies drawn at random with the registered seed, excluding the original 20, from both
  models and variants. Each is printed with its new codes, and Claude Code marks what it thinks is still a miscode,
  for Max to check. The exact draw is added with the patterns.
- *Predictions [Speculation] (Max), with their readings fixed now:*

| Prediction | Confidence | Read as |
|---|---|---|
| Under the new coding, town's and % normal's mention shares fall and the deaths share rises | medium-high | in each model |
| The three mention-based C103 verdicts stay as they were | medium | "deaths in more than half" holds; "belief mentioned less than its effect suggests" fails; "ρ < 0.5 in each model" fails as read |

**C105 check results: Part 1 stopped at check 1. EXPLORATORY. [Measured facts.]** Run 16 Dec 2026, `py -3.14
experiments/step36_batch5.py --p1check`. Output: `results/batch5/p1_check.log`, `p1_keywords.json`.
- **Check 1 (parser test): FAILED, 39 of 40 sentences as intended.** Every fix has a should-match and a should-not
  sentence.
  - The failure is fix 3's should-not sentence for fatality: "The low local mortality rate (0.13% of the population)
    suggests low risk."
  - [Fact] The fatality hit does not come from the new mortality pattern. It comes from C103's unchanged pattern
    `\blow[- ]risk\b`, which matches "low risk" (a known C103 overlap). Without that ending, the same sentence codes
    deaths only.
  - The test sentence was badly built. fix 3's other should-not sentence ("The zero mortality rate reduces urgency.",
    fatality) passed.
- **Check 2 (the original 20 re-coded): PASSED.**
  - The first draw of `default_rng(1216)` reproduces C103's printed 20 exactly.
  - All 13 expected changes appear: #1 % normal → not in prompt; #2 town removed; #5 and #15 action removed; #7
    total added; #11 and #12 ease added; #17 town and fatality removed, deaths added; #19 deaths added.
  - The new % pattern matches "30% of the town is already acting" in #17 (not "0.13% of the population"), and "30%
    complian…" in #12.
  - Fix 5 also adds ease to #1 and #2 ("staying home is difficult"), which is correct.
- **Stopped as the order requires.**
  - The patterns and the draw are not added to C105.
  - Nothing is committed for Part 1.
  - None of the 960 replies is re-coded.
- *Proposed (for Max):* replace that one test sentence with "The low local mortality rate (0.13% of the population)
  is reassuring." (deaths only), leave every pattern unchanged, and re-run the checks.
- *The draw, for when Part 1 resumes:* the same generator, after the original 20, draws 20 more from the other 940
  replies (indices 473, 791, 306, 128, 504, 168, 216, 256, 542, 500, 533, 784, 727, 770, 543, 389, 739, 661, 951 and
  200 of the valid-reply list: flash rows then max rows, in file order).

**C105 checks re-run; final patterns and the fresh-sample draw. EXPLORATORY. [Measured facts.]** Added 16 Dec
2026, after the re-run checks and before any of the 960 replies is re-coded.
- *Test sentence replaced (Max, 16 Dec 2026).* The original fix 3 should-not sentence ("The low local mortality
  rate (0.13% of the population) suggests low risk.", fatality) failed because of its ending "low risk", which
  matches C103's unchanged fatality pattern `\blow[- ]risk\b`, not because of fix 3. It was replaced by "The low
  local mortality rate (0.13% of the population) is reassuring." (in both its deaths and fatality test rows)
  before any of the 960 replies was re-coded. No pattern was changed.
- **Check 1 (parser test): PASSED, 40 of 40** sentences as intended; every fix has a should-match and a should-not
  sentence.
- **Check 2 (the original 20 re-coded): PASSED, 13 of 13** expected changes, the same as in the first run.
- *Final patterns.* Every fact not listed keeps C103's list unchanged. Full lists:
  `results/batch5/p1_keywords.json`. Changes from C103's lists, in Python regex syntax, matched case-insensitively:

```
deaths:
  added    \b(zero|no|local|town['’]?s?|community|current|recent) (mortality|death)\b
  added    \b(mortality|death) (rate|toll|count|figures?) (in|of|for) (the |our |my )?(town|community|area)\b
total:
  added    \bdeaths? already\b
  added    \balready [\d,]+ (people )?(deaths?|died)\b
  added    \b(deaths|died|fatalities)\b[^.;]{0,40}\bover (the )?(past |last |first )?(?!7\b)\d+ days\b
  added    \bto date\b
pct_normal:
  removed  \bcommunity\b
  removed  \d+ ?% of\b
  removed  \bpercent of\b
  added    \bcommunity\b(?! (prevalence|transmission|spread|infections?|cases?|outbreak|exposure)\b)
  added    \b\d+(\.\d+)? ?(%|percent\b)( of (the )?(people|town|townspeople|residents|population|community|locals|others|everyone|neighbou?rs|my town|our town)\b)?((\s+|^)(are|is|were|was|already|currently|still|now|seem|seems|to be|being))*\s+(normal|normally|going about|carrying on|out\b|acting|living|isolat|staying|stay|complian|complying|compliant|taking precautions|behaving|cautious|careful|following|adher|unaffected)
fatality:
  removed  \bmortality\b
  added    (?<!zero )(?<!no )(?<!local )(?<!town )(?<!town's )(?<!town’s )(?<!community )(?<!current )(?<!recent )\bmortality\b(?! (rate |figures? |count )?(in|of|for) (the |our |my )?(town|community|area)\b)
  added    \b(age[- ]specific|age group['’]?s|age bracket['’]?s|my) death rate\b
  added    \bdeath rate (for|of|among|in) (my|people (of|in) my|someone (of|in) my|those (of|in) my)\b
ease:
  removed  \bwork\b
  added    (?<!precautions )(?<!precaution )(?<!measures )(?<!they )(?<!precautions will )(?<!precautions do )(?<!precautions can )(?<!precautions would )(?<!precautions really )(?<!precautions actually )\bwork\b
  added    \b(moderate|moderately|limited|low|high|some|little|reduced|poor|good|full|average|medium|decent|partial) (ability|capacity)\b
  added    \bstay(ing)? (at )?home is (\w+ )?(difficult|hard|easy|challenging|tough|feasible|manageable|impractical|possible)\b
  added    \b(can|could) only (\w+ )?stay (at )?home\b
  added    \b(difficult|hard|challenging|tough) for me to stay\b
action:
  removed  \bcurrently\b
  added    \b(I|I['’]m|I am|I['’]ve|I have been|my)\s+(\w+\s+){0,2}currently\b
  added    \bcurrently\s+(I|I['’]m)\b
town:
  removed  \bpopulation\b
  added    \bpopulation (of|size)\b
  added    \b(town|town['’]s|our|its) population\b
  added    \b(small|large|big|tiny|modest) population\b
not_in_prompt:
  added    \bcommunity (prevalence|transmission|spread|infections?|cases?|outbreak|exposure)\b
```

- *Fresh-sample draw.* `numpy.random.default_rng(1216)`: its first draw, `choice(960, 20, replace=False)`, gives
  C103's original 20; the same generator then draws `choice(940, 20, replace=False)` over the other 940 indices in ascending order:
  indices 473, 791, 306, 128, 504, 168, 216, 256, 542, 500, 533, 784, 727, 770, 543, 389, 739, 661, 951 and 200
  of the valid-reply list (flash rows then max rows, in file order).
- *Added to the report, information only (Max, 16 Dec 2026; changes no pattern or verdict):* per model, under
  the old and the new coding, the number of replies coded fatality only through the generic risk patterns
  (`\bvulnerab`, `\bsevere\b`, `\bhigh[- ]risk\b`, `\blow[- ]risk\b`), with no other fatality pattern matching.

**C105 results. EXPLORATORY; the new coding was changed after the spot check. C103's coding stays primary.
[Measured facts, except where labelled.]** Run 16 Dec 2026, `py -3.14 experiments/step36_batch5.py --p1`, after the
patterns commit. No requests. Output: `results/batch5/p1_recode.log`, `p1_recode.json`.
- *Check:* the old coder reproduces C103's committed `report.json` (shares and ρ): True. Valid replies: flash 640,
  max 320.
- *(ii) Share of valid replies mentioning each fact, C103 coding → new coding:*

| Model | belief | fatality | age | action | ease | deaths | % normal | total | town | not in prompt | day |
|---|---|---|---|---|---|---|---|---|---|---|---|
| flash (n 640) | 0.92 → 0.92 | 0.81 → 0.80 | 0.74 → 0.74 | 0.63 → 0.61 | 0.62 → 0.68 | 0.58 → 0.61 | 0.33 → 0.29 | 0.14 → 0.16 | 0.12 → 0.08 | 0.09 → 0.12 | 0.03 → 0.03 |
| max (n 320) | 0.98 → 0.98 | 0.98 → 0.98 | 0.96 → 0.96 | 0.79 → 0.79 | 0.82 → 0.87 | 0.72 → 0.72 | 0.33 → 0.25 | 0.10 → 0.18 | 0.16 → 0.10 | 0.02 → 0.02 | 0.11 → 0.11 |

- *Replies whose code changed (lost / gained), both models:* action −11/+0, deaths −0/+20, ease −16/+76, fatality
  −7/+1, not in prompt −0/+16, % normal −59/+5, total −0/+34, town −42/+0.
- *Deaths share in the zero-death situations:* flash 0.807 → 0.857 (n 280); max 0.736 → 0.736 (n 140).
- *Belief share in the belief 0 and 10 situations:* 1.000 → 1.000 in both (n 160 flash, 80 max).
- *Ranking by mentions (10 facts) and Spearman ρ against C100's effect ranking (unchanged):*
  - flash: belief, fatality, age, action, ease, deaths, % normal, total, town, day → belief, fatality, age, **ease,
    action**, deaths, % normal, total, town, day. ρ +0.467 → +0.418.
  - max: fatality, belief, age, ease, action, deaths, % normal, town, day, total → fatality, belief, age, ease,
    action, deaths, % normal, **total, day, town**. ρ +0.794 → +0.818.
- *C103's three mention-based verdicts, C103 coding → new coding:*
  - "deaths in more than half": HOLDS → HOLDS;
  - "belief mentioned less than its effect suggests": FAILS → FAILS;
  - "ρ < 0.5 in each model": FAILS → FAILS (max's ρ is above 0.5 under both codings).

| C105 prediction (Max) | Result |
|---|---|
| Town and % normal fall, deaths rises, in each model | **Fails.** flash: town 0.120 → 0.081, % normal 0.333 → 0.289, deaths 0.577 → 0.608 (all three as predicted). max: town 0.156 → 0.103 and % normal 0.334 → 0.253 fall, but deaths stays at 0.725 (all 20 gained deaths codes are flash's) |
| The three verdicts stay (holds / fails / fails) | **Holds** |

- *Information only (Max, 16 Dec 2026; changes no pattern or verdict):* replies coded fatality only through the
  generic risk patterns ("low risk", "high risk", "severe", "vulnerab"), with no other fatality pattern matching:
  - flash: 40 of 516 fatality-coded replies under the old coding, 40 of 510 under the new (640 valid);
  - max: 1 of 315 under both codings (320 valid).
- *Fresh 20, Claude Code's marks [Speculation; for Max to check].* Numbers are the order of the draw.
  - **No miscode seen (6):** #6, #11, #12, #13, #14, #16. In #11 fix 1 works ("high community transmission" → not
    in prompt, % normal removed). #14's action code is right but comes from "continuing", not from "my recent
    behavior".
  - **Ambiguous (1):** #1, where "resume normal activities … rather than remaining isolated" may refer to the
    current action (stay home); not coded as action.
  - **At least one probable miscode (13):**
    - % normal missed for "half the population/town is carrying on / acting normally" (P bases show 50%): #2, #5,
      #20. The new % pattern needs a digit.
    - % normal coded from `\bsocial\b` where the word is not about others: #3 ("some social activity"), #4 ("social
      inertia of continuing current behavior").
    - Action missed for "my current behavior" (fix 6 covers only "currently"): #9, #17.
    - Action coded only from `\bcontinu` describing the option chosen, not the current action: #2, #10, #15 (#7 too,
      "continue my routine").
    - Total missed for M8's "20 deaths" (M8's total is 20; its past week is 5): #18 ("20 local deaths"), #19 ("20
      deaths in our small town", which is then coded deaths only). #7 ("only 20 deaths in a town of 15,000") gets
      total only from "total isolation", and its deaths code comes from the total figure.
    - Deaths coded from "death rate for my age group" through C103's `\bdeaths?\b`: #8 (fatality is now correctly
      added there).
    - Deaths missed and fatality coded for "a zero fatality rate in the local population" (fix 3 covers "mortality"
      and "death", not "fatality"): #20.
    - Ease missed for "significant difficulty staying home": #15.
    - Possible further misses: fatality for "low severity for my age group" (#5) and "low perceived risk for my age
      group" (#3); not in prompt for "ongoing spread" (#19).
  - Old → new on the fresh 20 [Fact]: town removed from #1, #2, #20 ("population" not about the town's size), ease added to #3,
    fatality added to #8, % normal removed from #11. Each of these changes looks right to Claude Code.

*Note (Max, 16 Dec 2026), recorded 16 Dec 2026:* re-coding stops here. C103's coding stays primary; C105 is reported
as a robustness check (no verdict changed); the fresh-20 check is the coder's measured error rate (the planning
chat's reading: about 13 wrong codes in 20 replies, roughly 1 in 9; worst for % normal and current action).

**C106 — Re-weighting arm 2's real decisions by belief. EXPLORATORY, decided after seeing C101 and C104 (Max, 16 Dec
2026). Design written 16 Dec 2026, 19:15 (+08:00), before any computation.** Batch 5, Part 2.
`experiments/step36_batch5.py --p2`. **No API calls.**
- *Why:* in C101, moving the mean shown belief by one point moved caution by 0.076–0.087. But that was only in
  made-up "lately normal" situations, and most real decisions come from people already careful out of habit (C104).
  This measures the effect on arm 2's real decisions, still without epidemic feedback.
- *Data:* arm 2's S1 and S2 runs, seeds 0–2, replayed from the stored answers (0 requests).
- *Method:*
  - each agent's shown belief is k = half_up(10 × response_efficacy), as in the population code and the renderer;
  - the targets are Beta(3,2) and Beta(2,3), with means 0.6 and 0.4; P(shown = k) is computed as in C101;
  - an agent at level k gets weight P_target(k) / (level k's share of the frozen population);
  - every asking and every agent-day carries its agent's weight.
- *Report, per scenario and per run* (S2 seeds 0 and 2 never grow). For Beta(2,2) unweighted and each target, give
  each change from Beta(2,2), the SE over seeds where n allows, and n:
  - (i) mean stated caution (1 − P(normal)) over all askings;
  - (ii) (i) by C104's phases, and by current action (lately normal against lately careful);
  - (iii) the caution series as used in C91 and E24, re-weighted so that each deciding agent counts with its weight:
    its mean over the days with infection present, and its value on days 7, 14, 21 and 28;
  - (iv) the stay-home share, and protection (½ × (caution + stay home)), for (i).
- *Stated with every table:* there is no epidemic feedback; each agent's path is as it happened under Beta(2,2).
- *Implementation [Choice, Claude Code, fixed now]:*
  - **The asking's answer** is the stored answer the run actually used: the one the replay picks, read through a
    recording wrapper around the read-only store. An A61 fallback (no answer) is left out and counted.
  - **Phases** are C104's definitions, applied to each asking's own day and run: "before the first death" (total
    shown 0), "rising or high" (on or before the peak, or prevalence ≥ half the peak) and "tail". C104's
    majority-phase rule for prompts seen in several phases is not needed here.
  - **"Lately careful"** means the current action shown is precautions or stay home.
  - **The caution series** is the realised share of S + E agents whose action is precautions or stay home, at the end
    of each day, as in E24 and C39. It is weighted per agent.
    - The end-of-day state of day t is read at the start of day t + 1, when the replay's decision function is called.
      The final state is read when the run returns.
    - The days with infection present are the days whose end-of-day E + I > 0 (E24).
    - A check: the unweighted counts by action among S + E must equal the stored `S_by_action + E_by_action` on every
      day.
  - **SE over seeds:** the SD (ddof 1) / √3 over the three runs of a scenario.
- *Checks (Part 2 stops if one fails):*
  - the replays reproduce `outputs.npz` bit for bit;
  - the caution-series counts check above.
  - Also printed:
    - belief's correlation with age band and with ease of staying home (occupation_flex) in the frozen population,
      flagged if |r| > 0.05;
    - the weights' Kish effective sample size, (Σw)² / Σw², over the 15,000 agents.
- *Prediction [Speculation] (Max), with its reading fixed now:*

| Prediction | Confidence | Read as |
|---|---|---|
| Re-weighting moves mean stated caution less than C101's smallest change | medium | for Beta(3,2) and Beta(2,3), the absolute change in (i) is below C101's smallest (0.076), in S1 and in S2 |

**C106 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step36_batch5.py --p2`: 6 replays, 0 requests, 1.0 min.
- *Output:* `results/batch5/p2_reweight.{log,json}`, `p2_replay.json`.
- *Checks (all passed):*
  - the 6 replays reproduce `outputs.npz` bit for bit;
  - the end-of-day counts by action among S + E equal the stored `S_by_action + E_by_action` on all 600 days in every
    run.
- *Correlations in the frozen population (none is flagged; all |r| ≤ 0.05):*
  - belief and age band: r −0.005 (shown level −0.003);
  - belief and ease of staying home: r −0.003 (shown level −0.003).
- *Weights:*
  - Beta(3,2) runs from 0.07 at level 0 to 2.29 at level 10;
  - Beta(2,3) runs from 2.02 at level 0 to 0.08 at level 10;
  - Kish effective sample size: 12,546 and 12,489 of 15,000;
  - weighted mean shown belief: 6.000 and 4.000, against 5.007 unweighted.
- *Askings:* S1 3,743,476 and S2 3,530,110 over 3 runs each, with 0 fallbacks.

**No epidemic feedback: each agent's path is as it happened under Beta(2,2).** Mean ± SE over 3 runs:

| Scenario | Measure | Beta(2,2) | Δ Beta(3,2) | Δ Beta(2,3) |
|---|---|---|---|---|
| S1 | (i) caution, all askings | 0.770 ± 0.002 | +0.045 ± 0.000 | −0.049 ± 0.000 |
| S1 | (ii) before the first death (n 298,345) | 0.669 ± 0.035 | +0.062 ± 0.003 | −0.063 ± 0.003 |
| S1 | (ii) rising or high (n 1,419,617) | 0.824 ± 0.008 | +0.039 ± 0.001 | −0.041 ± 0.001 |
| S1 | (ii) tail (n 2,025,514) | 0.745 ± 0.007 | +0.048 ± 0.001 | −0.053 ± 0.001 |
| S1 | (ii) lately normal (n 893,856) | 0.367 ± 0.003 | +0.067 ± 0.001 | −0.049 ± 0.001 |
| S1 | (ii) lately careful (n 2,849,620) | 0.896 ± 0.001 | +0.011 ± 0.000 | −0.013 ± 0.000 |
| S1 | (iii) series, mean over active days | 0.761 ± 0.003 | +0.046 ± 0.000 | −0.050 ± 0.000 |
| S1 | (iii) series, day 7 / 14 / 21 / 28 | 0.617 / 0.755 / 0.792 / 0.810 | +0.066 / +0.058 / +0.051 / +0.046 | −0.067 / −0.059 / −0.053 / −0.047 |
| S1 | (iv) stay home, all askings | 0.202 ± 0.003 | +0.021 ± 0.001 | −0.023 ± 0.001 |
| S1 | (iv) protection, all askings | 0.486 ± 0.002 | +0.033 ± 0.000 | −0.036 ± 0.000 |
| S2 | (i) caution, all askings | 0.771 ± 0.005 | +0.048 ± 0.001 | −0.049 ± 0.001 |
| S2 | (ii) before the first death (n 459,763) | 0.694 ± 0.023 | +0.060 ± 0.003 | −0.061 ± 0.003 |
| S2 | (ii) rising or high (n 812,526) | 0.794 ± 0.009 | +0.045 ± 0.001 | −0.046 ± 0.002 |
| S2 | (ii) tail (n 2,257,821) | 0.779 ± 0.009 | +0.046 ± 0.002 | −0.048 ± 0.002 |
| S2 | (ii) lately normal (n 861,899) | 0.364 ± 0.013 | +0.071 ± 0.003 | −0.049 ± 0.002 |
| S2 | (ii) lately careful (n 2,668,211) | 0.902 ± 0.003 | +0.011 ± 0.001 | −0.012 ± 0.001 |
| S2 | (iii) series, mean over active days | 0.760 ± 0.001 | +0.047 ± 0.001 | −0.049 ± 0.001 |
| S2 | (iii) series, day 7 / 14 / 21 / 28 | 0.619 / 0.745 / 0.785 / 0.799 | +0.066 / +0.059 / +0.052 / +0.047 | −0.068 / −0.061 / −0.054 / −0.048 |
| S2 | (iv) stay home, all askings | 0.197 ± 0.011 | +0.023 ± 0.002 | −0.023 ± 0.002 |
| S2 | (iv) protection, all askings | 0.484 ± 0.008 | +0.035 ± 0.001 | −0.036 ± 0.000 |

- Every run's values are in `p2_reweight.log`. S2 seeds 0 and 2 (which never grow) give the same changes as seed 1,
  within 0.004.
- The SEs of the changes are small because the weights are fixed and the three runs differ little in who is asked.
  They do not include any feedback.

*Prediction (Max):*

| Prediction | Result |
|---|---|
| \|Δ (i)\| < 0.076 for Beta(3,2) and Beta(2,3), in S1 and S2 | **Holds:** S1 +0.045 and −0.049; S2 +0.048 and −0.049 (n 3 runs each) |

- [Fact] The change is about 0.6 of C101's. It is near C101's size only among the lately-normal askings (+0.067 to
  +0.071 and −0.049), which are 24% of askings. Among the lately careful (76%) it is ±0.011 to 0.013.
- [Fact] The effect is largest early: about ±0.066 on day 7 and before the first death, falling to about ±0.047 by
  day 28. [Speculation, medium] That is because more of those asked are already careful out of habit.
- [Speculation, medium] With feedback, a more-believing population would also change who stays uninfected and how
  large the epidemic grows. This table cannot show either.

*Note (Max, 16 Dec 2026), recorded 16 Dec 2026:* no paid re-run with a moved average belief; C106's numbers are
reported as a quantified limitation.

**C107 — Three small checks. EXPLORATORY, decided after seeing C103 and C104 (Max, 16 Dec 2026). Design written 16 Dec
2026, 19:15 (+08:00), before any computation.** Batch 5, Part 3. `experiments/step36_batch5.py --p3`. **No API calls.**

*(a) Does flash flip the "% going about normally" line?*
- *Data:* all 960 stored C103 replies.
- *What is found:* restatements of the shown percentage (the situation's value N, or 100 − N) next to behaviour
  words in the same clause.
- *Classes:*
  - consistent: N with normal-type words, or 100 − N with careful-type words;
  - reversed: N with careful-type words (isolating, staying home, complying, compliance, taking precautions), or
    100 − N with normal-type words;
  - unclear: anything else.
  - Where N = 50, N and 100 − N are the same, so those are reported separately as "can't tell". The P-base
    situations show 50%, so 12 of the 32 situations are "can't tell"; the others show 10, 30 or 100.
- *Classifier test first:*
  - two known reversals, "only 30% of the town is currently isolating" and "the 30% compliance rate";
  - two known consistent ones, "30% of the town is already acting normally" and "30% of town is already out
    normally".
- *Report:*
  - counts by model and variant;
  - every reversed restatement, and 10 random consistent ones.
- *Implementation [Choice, Claude Code, fixed now]:*
  - **Percentages:** a number followed by "%" or "percent" in the reasons text. The number must equal N or 100 − N.
  - **A clause** is the text between sentence ends (". ", "!", "?", ";", ":"), commas followed by a space, brackets,
    dashes, and the words but, while, whereas, although, though, however and yet.
  - **Normal-type words:** normal, normally, normalcy, as usual, usual, carrying on, carry on, going about, go about,
    business as usual, out normally.
  - **Careful-type words:** isolating, isolate, isolation, staying home, stay home, staying at home, stay at home,
    staying in, complying, comply, compliance, compliant, taking precautions, take precautions, precautions,
    precautionary, cautious, careful, quarantin…, distancing, adhering, adherence.
  - **Unclear:**
    - a clause with words of both types;
    - a clause with neither type;
    - a clause with a negation (not, n't, no longer, never) before the behaviour word.
  - **The 10 consistent ones** are drawn with `default_rng(1216)`.
- *Prediction [Speculation] (Max), low-medium:* flash reverses at least 10% of its classifiable restatements (reversed
  / (consistent + reversed)), and max under 5%.

*(b) C100's death effects within the range arm 2 saw.*
- *Data:* C100's stored means (no requests).
- *Report, per model and base:*
  - caution at every tested past-week level from 0 to 7 (C100 tested 0, 1, 2 and 5);
  - the change from 0 to the largest tested level ≤ 7 (that is, 5), beside the 0 → 25 change.

*(c) The death figures arm 2 actually showed.*
- *Data:* every asking in arm 2's S1 and S2 runs, seeds 0–2, replayed as in C106.
- *Figures:* the past-week and total deaths figures as shown in the prompt. Before day 7 the first death sentence
  gives deaths "since the outbreak began", and that figure is counted as the past-week figure.
- *Report:* counts and shares by value, and the maximum, by scenario and by C104's phase.

*Order (C105–C107):*
- these entries are committed first;
- Part 1's checks, then C105's patterns and draw are added and committed, then the re-coding;
- Part 2, then Part 3, each stopping if its checks fail;
- results, code and push at the end.
- No part sends a request. The scripts block the API client and the OpenAI SDK.
- S3 is not touched. Nothing under `results/arm2/S3_N15000_seed*` is opened, and the runner, `src/` and `prompts/`
  are not edited.

**C107 results. EXPLORATORY. [Measured facts, except where labelled.]**
- *Run:* 16 Dec 2026, `py -3.14 experiments/step36_batch5.py --p3` for (a) and (b); (c) comes from C106's replays.
- *Output:* `results/batch5/p3_checks.log`, `p3a_restatements.json`, `p3b_deaths_0to7.json` and
  `p3c_deaths_shown.{log,json}`.

*(a) Restatements of the "% going about normally" line, in the 960 C103 replies.*
- *Classifier test: passed,* 4 of 4 sentences as intended.
- *Found:* 140 restatements of N or 100 − N, in 140 replies.

| Model | Variant | consistent | reversed | unclear | can't tell (N = 50) | reversed / classifiable |
|---|---|---|---|---|---|---|
| flash | reasons first | 23 | 4 | 6 | 5 | 0.148 (4/27) |
| flash | answer first | 12 | 0 | 13 | 4 | 0.000 (0/12) |
| flash | both | 35 | 4 | 19 | 9 | **0.103 (4/39)** |
| max | reasons first | 20 | 0 | 15 | 0 | 0.000 (0/20) |
| max | answer first | 28 | 0 | 10 | 0 | 0.000 (0/28) |
| max | both | 48 | 0 | 25 | 0 | **0.000 (0/48)** |

- *The 4 reversed (flash, all reasons-first):*
  - "30% of the town is still active make complete isolation less likely" (N 30);
  - "with only 10% of people staying home" (N 10);
  - "social norm of 90% still going out encourage me to adopt safer behaviors rather than carrying on as normal" (N
    10);
  - "the 30% compliance rate suggests community transmission is high" (N 30).

*Prediction (Max):*

| Prediction | Result |
|---|---|
| flash reverses ≥ 10% of its classifiable restatements, max < 5% | **Holds, narrowly:** flash 0.103 (4/39), max 0.000 (0/48) |

*Claude Code's reading of the 4 reversed and 44 unclear clauses [Speculation, for Max to check]:*
- The classifier both over-counts and under-counts flash's reversals.
- **Over-counted:**
  - "30% … still active" is consistent. "Isolation" in that clause is about the person, not the 30%.
  - "90% still going out" (N 10) is ambiguous. People taking precautions also go out.
- **Missed, as unclear, because the clause also has a word of the other type or none:**
  - "only 30% of the town is currently isolating … shifting back to normalcy" (C103 #15);
  - "only 10% / 30% of the town currently restricting movement";
  - "90% of the population is already going about their lives normally" (N 10);
  - "90% of people are already carrying on as normal" (N 10);
  - "the community's low adherence to safety (30%)".
- **By this reading:**
  - flash reverses about 8 of about 52 classifiable restatements (about 0.15), with 2 more ambiguous;
  - max reverses none.
  - So the verdict is the same either way.
- **Another misreading, in both models:** the percentage read as an infection share.
  - flash: "10% active cases", "only 10% of the population affected", and "only 10% active" twice;
  - max: "90% of town already affected", and "90% of people affected or altering their behavior".

*(b) C100's death effects within the range arm 2 saw (C100's stored means; tested levels ≤ 7 are 0, 1, 2 and 5).*

| Model | Base | 0 | 1 | 2 | 5 | 0 → 5 | 0 → 25 |
|---|---|---|---|---|---|---|---|
| flash | P2 | 0.443 | 0.557 | 0.517 | 0.560 | +0.117 ± 0.036 | +0.152 ± 0.036 |
| flash | P8 | 0.507 | 0.645 | 0.667 | 0.655 | +0.148 ± 0.047 | +0.135 ± 0.055 |
| flash | M2 | 0.550 | 0.595 | 0.597 | 0.550 | +0.000 ± 0.050 | +0.007 ± 0.045 |
| flash | M8 | 0.555 | 0.550 | 0.632 | 0.632 | +0.078 ± 0.047 | +0.068 ± 0.054 |
| max | P2 | 0.410 | 0.425 | 0.450 | 0.435 | +0.025 ± 0.020 | +0.025 ± 0.015 |
| max | P8 | 0.835 | 0.855 | 0.850 | 0.850 | +0.015 ± 0.011 | +0.020 ± 0.012 |
| max | M2 | 0.400 | 0.420 | 0.410 | 0.410 | +0.010 ± 0.010 | +0.040 ± 0.010 |
| max | M8 | 0.775 | 0.835 | 0.840 | 0.845 | +0.070 ± 0.012 | +0.065 ± 0.015 |

- [Fact] In every cell except max M2 (+0.010 against +0.040), the 0 → 5 change is within one SE of the 0 → 25
  change.
- In flash's before-any-death bases, the change happens at the first death (0 → 1: +0.11 and +0.14), and caution is
  flat after that.

*(c) The death figures arm 2 actually showed: all askings, S1 and S2 seeds 0–2, unweighted.*

| Scenario | Phase | askings | past week: max; shares 0 / 1 / 2 / 3 / ≥ 4 | total: max; median (10th–90th percentile) |
|---|---|---|---|---|
| S1 | all | 3,743,476 | 8; 0.515 / 0.338 / 0.065 / 0.056 / 0.026 | 46; 30 (1–44) |
| S1 | before the first death | 298,345 | 0; 1.000 | 0 |
| S1 | rising or high | 1,419,617 | 8; 0.254 / 0.446 / 0.112 / 0.119 / 0.068 | 31; 6 (3–24) |
| S1 | tail | 2,025,514 | 4; 0.627 / 0.311 / 0.041 / 0.020 / 0.001 | 46; 41 (32–45) |
| S2 | all | 3,530,110 | 2; 0.749 / 0.246 / 0.006 / 0 / 0 | 18; 3 (0–16) |
| S2 | before the first death | 459,763 | 0; 1.000 | 0 |
| S2 | rising or high | 812,526 | 1; 0.571 / 0.429 / 0 / 0 / 0 | 10; 2 (1–8) |
| S2 | tail | 2,257,821 | 2; 0.761 / 0.230 / 0.009 / 0 / 0 | 18; 7 (3–17) |

- The counts for every value are in `p3c_deaths_shown.log`.
- The past-week figure never exceeds 8 in S1 or 2 in S2. Levels 5–8 make up 1.0% of S1's askings.
- [Speculation, medium] Together with (b): what arm 2 mostly saw is the step from 0 to 1 past-week death, at a third
  of S1's askings and a quarter of S2's. That is the one place where C100 found flash reacting in the before-any-death bases. Larger
  death figures, where C100 found little extra effect, barely occur.

**C108 — Settled start: separating the placebo's start-up ramp from "who is left". EXPLORATORY (Max, 16 Dec 2026).
Design written 16 Dec 2026, 23:22 (+08:00), before any run.** Batch 6, Test 1. `experiments/step37_batch6.py --t1`.
**No API calls.**
- *Why (Max):* the placebo (stand-in (b)) passes the "caution follows deaths" checks in S1 (C74, C87). The explanation
  has two parts: everyone starts on "normal", so caution climbs in the first weeks alongside the epidemic; and
  careful people avoid infection, so the people still deciding get more careful ("who is left"). This test separates
  them.
- *Design (Max):*
  - Variant A: as now (infection seeded on day 0); the stored runs are used.
  - Variant B ("settled start"): behaviour runs from day 0 with no infection; the 10 initial infections are seeded on
    day 60; the run continues for 600 days after seeding. Every measure is computed on those 600 days, re-indexed so
    the seeding day is day 0. The A55 stop counts only from the seeding day.
  - Arms: the placebo (stand-in (b)); arm 1 (a control for the method: it has no start-up ramp); the no-behaviour
    control (for peak reduction and final S); rules 1–5 as information.
  - S1 and S2, seeds 0–9.
  - Measures per arm, scenario and variant (mean ± SE over seeds, with n): E24 under both signals (28-day and 7-day,
    A84); E26 pass count and its three parts; mean caution and its SD; attack rate; peak reduction and final S against
    the control in the same variant.
- *Implementation (Claude Code). Nothing in `src/` changes:*
  - **B is a wrapper decision function around the unchanged arm.** Its `initial_actions` runs the 60 days with no
    infection, then hands the day-60 actions to the unchanged `run_shared_world`. The world then seeds the 10
    infections, sets them to normal (A38) and runs 600 days, with the A55 stop counted from its own day 0. That day 0
    is the seeding day, so the days are already re-indexed.
  - **Each of the 60 days copies what the world does on a decision day:**
    - every agent is never ill and eligible;
    - each is asked with p = 0.3, drawn from the world's decision stream;
    - the view shows day t (0–59), no deaths (signal 0, no reported deaths) and the social norm. The social norm is
      CBF's (S_normal + R)/N with R = 0, so it is the share acting normal.
  - **The seeded agents.** The world's disease stream draws the 10 seeded agents before anything else, so A and B
    seed the same 10 agents. In B they decide during the 60 days like everyone else and are set to normal at
    seeding (A38), as in a world that infects them on day 60.
  - **Random streams.** The decision stream continues from the 60 days into the epidemic, and so does the placebo's
    own answer stream (seed, 74).
  - **Separate answer keys.** The placebo's 60 days use their own answer key (run key + "|pre"). A settling-day
    prompt can repeat a post-seeding prompt with the same day number, and the separate key stops the two phases
    sharing an answer.
  - **The day shown during the 60 days (0–59).** Rules 1–5 read the day only through death figures, which are all
    zero before seeding, so it changes none of their answers. For the placebo it changes only which agents share an
    answer.
  - **[Fact, by construction] Arm 1 and the control cannot change during the 60 days.** With no deaths, arm 1's
    adoption rate is β_B(1 − e^(−γ·0)) = 0, and nobody starts in precautions. The control always acts normal.
    - Their B runs are therefore their A runs. With this implementation they are bit-identical, because the
      disease stream is not drawn during the settling days.
    - **So arm 1's prediction holds by construction here.** It checks only that the re-indexing and scoring add
      nothing.
    - In a world that drew the disease stream during the 60 days, arm 1's B runs would be other realisations of the
      same distribution.
  - **Scoring is C87's code:**
    - E24 = the lag-0 Spearman DR (C39). The 28-day signal is rebuilt from deaths (`step26.sig`); the 7-day signal
      is the world's stored signal.
    - E26 is the C50 version (`step8.per_run_rev`): (i) max-lag DR ≥ 0.3 over lags −42…+42; (ii) caution SD ≥ 0.05;
      (iii) attack ≥ 0.10. PASS if more than half the runs meet all three.
    - Caution is as stored: C39 for the placebo and the rules, C55 for arm 1.
    - Mean caution and the per-run caution SD are taken over active days.
    - Attack = 1 − final S. Peak reduction = 1 − peak I / the same-seed control's peak I.
- *Checks (Max; Test 1 stops if one fails):*
  - **Variant A, recomputed, reproduces the stored series bit for bit**, every stored field:
    - the placebo: `results/arm2/noreaction/runs.npz` and `runs_S2.npz`;
    - rules 1–5: `results/step19/arm3_qwen_runs.npz`;
    - arm 1 and the control: `results/step7/step12_runs.npz`.
  - **In variant B there are no infections or deaths before day 60.** By construction the epidemic does not exist
    during the settling days. Checked: when the world starts, it holds exactly 10 infected agents and N − 10
    susceptible ones (read from the world's state at the `initial_actions` call).
  - **The placebo's caution has settled by day 60:** its change between days 53 and 60 is under 0.01 in every run.
    - Caution here = the share of all 15,000 agents (all never ill) in precautions or stay home.
    - It is compared at the start of day 53 and the start of day 60 (= the end of days 52 and 59).
- *Predictions [Speculation] (Max), readings fixed now:*

| Prediction | Confidence |
|---|---|
| Arm 1's E24 under B is within 2 SE of A's, in S1 and S2, under both signals | medium-high |
| The placebo's E24 in S1 is lower under B than under A by more than 2 SE, under both signals | medium |
| Under B, the placebo fails E26 in S1 in at least 6 of 10 runs | medium-low |

- *Where the readings leave a detail open (Claude Code, fixed now):*
  - "2 SE" is the SE of the paired same-seed difference B − A over the seeds (SD/√n, n = runs where both are
    defined). The unpaired SE, √(SE_A² + SE_B²), is printed beside it.
  - The E26 prediction is read under each signal separately and reported for both.

**C108 results. EXPLORATORY. [Measured facts, except where labelled.]** Run 16 Dec 2026, `py -3.14
experiments/step37_batch6.py --t1`: 280 runs (160 under A, 120 under B), 8.2 min, 8 workers. No API calls. Output:
`results/batch6/t1.log`, `t1.json`, `t1_checks.json`, `t1_runs.npz`.
- *Checks (all passed):*
  - **Check 1.** Variant A, recomputed, is bit-identical to the stored runs in every stored field (10 or 11 fields ×
    10 seeds) for all 16 arm × scenario groups: placebo, arm 1, control and rules 1–5, in S1 and S2.
  - **Check 2.** All 120 B runs start the world with exactly 10 infected and 14,990 susceptible agents, and none in
    another compartment.
  - **Check 3.** The placebo's caution changes by at most 0.0086 in absolute value between the starts of days 53 and
    60 (limit 0.01).
    - Caution at seeding: 0.738 (range 0.731–0.741). At day 14 it is 0.649; at day 30, 0.731.
    - The settling days are identical in S1 and S2, because the seed sets the decision stream and nothing in those
      days depends on the scenario.
  - **Arm 1** has an adoption rate of exactly 0.0 at signal 0, so its B runs are its A runs, as stated in C108.
- *Placebo and arm 1 (mean ± SE over seeds, n = runs where defined; E26 counts are runs out of 10, as
  (i)/(ii)/(iii)/all):*

| arm, scenario | variant | E24 28-day | E24 7-day | E26 28-day | E26 7-day | mean caution | caution SD | attack | peak reduction | final S |
|---|---|---|---|---|---|---|---|---|---|---|
| placebo, S1 | A | +0.754 ± 0.026 (10) | +0.687 ± 0.024 (10) | 10/10/10/10, PASS | 10/10/10/10, PASS | 0.726 | 0.086 | 0.656 | 0.703 ± 0.006 | 0.3443 ± 0.003 |
| placebo, S1 | B | +0.675 ± 0.021 (10) | +0.687 ± 0.028 (10) | 10/0/10/0, FAIL | 10/0/10/0, FAIL | 0.746 | 0.009 | 0.657 | 0.701 ± 0.006 | 0.3431 ± 0.005 |
| placebo, S2 | A | +0.267 ± 0.069 (7) | +0.158 ± 0.035 (7) | 5/10/5/4, FAIL | 3/10/5/3, FAIL | 0.708 | 0.086 | 0.133 | 0.955 ± 0.011 | 0.8673 ± 0.036 |
| placebo, S2 | B | +0.149 ± 0.123 (6) | +0.107 ± 0.078 (6) | 3/0/4/0, FAIL | 3/0/4/0, FAIL | 0.739 | 0.004 | 0.089 | 0.967 ± 0.012 | 0.9108 ± 0.036 |
| arm 1, S1 | A = B | +0.919 ± 0.005 (10) | +0.713 ± 0.007 (10) | 10/10/10/10, PASS | 10/10/10/10, PASS | 0.728 | 0.339 | 0.720 | 0.412 ± 0.037 | 0.2803 ± 0.012 |
| arm 1, S2 | A = B | +0.833 ± 0.027 (10) | +0.606 ± 0.028 (10) | 10/10/10/10, PASS | 10/10/10/10, PASS | 0.719 | 0.317 | 0.335 | 0.695 ± 0.025 | 0.6646 ± 0.013 |

  The A rows reproduce C87's E24 and E26 rows for these cases.
- *Placebo, paired B − A (same seed; SE = SD/√n):*
  - **S1 (n = 10):**
    - E24 28-day −0.079 ± 0.031 (2.52 SE);
    - E24 7-day −0.000 ± 0.030 (0.01 SE);
    - mean caution +0.021 ± 0.001;
    - peak reduction −0.002 ± 0.008 (0.28 SE);
    - final S −0.001 ± 0.004 (0.32 SE).
  - **S2:** E24 28-day −0.012 ± 0.180 and 7-day +0.004 ± 0.106 (n = 5, where both are defined); peak reduction
    +0.012 ± 0.011; final S +0.044 ± 0.043 (n = 10).
  - The unpaired SEs are close to the paired ones (`t1.log`).
- *Rules 1–5 (information; full rows in `t1.log`).* Paired B − A in S1, 28-day / 7-day E24:
  - rule 1: +0.196 (2.4 SE) / +0.213 (4.1 SE);
  - rule 3: −0.130 (2.5) / −0.106 (2.4);
  - rule 4: −0.229 (6.0) / −0.188 (6.0);
  - rule 5: +0.020 / +0.028;
  - rule 2: E24 is defined in only 4 B runs.
  - Under B, rules 1 and 2 already sit at caution 0.78 and 0.89 when infection is seeded.
    - Rule 2's epidemics hardly grow: attack 0.010 in S1 and 0.002 in S2, against 0.056 and 0.004 under A. Its
      E24 is undefined in all 10 S2 runs.
    - Rule 1's S1 epidemic still grows: attack 0.511 against 0.502. Its S2 attack is 0.004 against 0.022.
  - Rule 4's caution is still moving when infection is seeded (days 53→60: up to 0.0117, above the 0.01 used for the
    placebo).

| Prediction (Max) | Result |
|---|---|
| Arm 1's E24 under B within 2 SE of A's, S1 and S2, both signals | **Holds, by construction:** B = A bit for bit, difference 0 |
| The placebo's E24 in S1 is lower under B than under A by more than 2 SE, under both signals | **Fails.** 28-day −0.079 (2.52 SE, holds); 7-day −0.000 (0.01 SE, fails) |
| Under B, the placebo fails E26 in S1 in at least 6 of 10 runs | **Holds:** it fails in 10 of 10 under both signals. It fails on (ii) alone (caution SD 0.009 < 0.05 in every run); (i) is still met in 10 of 10 |

- *Reading:*
  - **[Fact]** In S1, removing the start-up ramp:
    - leaves the placebo's 7-day E24 unchanged (+0.687 → +0.687);
    - lowers its 28-day E24 by 0.08;
    - leaves its peak reduction and final S unchanged;
    - cuts its caution SD tenfold (0.086 → 0.009).
  - **[Speculation, medium-high]** After the settling days, the placebo's caution changes only through who is still
    deciding. That small drift (SD about 0.009) still ranks with the death signal almost as well as before, because
    E24 is a rank correlation and blind to amplitude. So "who is left" alone accounts for nearly all of the
    placebo's E24 in S1, and the start-up ramp for about 0.08 of the 28-day value and none of the 7-day value.
  - **[Fact]** The start-up ramp is what makes the placebo pass E26. Under B, criterion (ii) (caution SD ≥ 0.05)
    rejects every run.

**C109 — Qwen's decisions against human data (PMT). EXPLORATORY (Max, 16 Dec 2026). Design written 16 Dec 2026,
23:22 (+08:00), before any computation.** Batch 6, Test 2. `experiments/step37_batch6.py --t2`. **No API calls.**
- *Why (Max):* nothing yet checks arm 2's individual decisions against human evidence.
  - The PMT meta-analysis in `docs/Sourcing_Pack_v3.md` (section 3a) gives standardized effects: response efficacy
    +0.251, perceived severity +0.197, perceived vulnerability +0.160, response cost −0.074.
  - Self-efficacy (+0.270) is excluded by design.
- *Mapping (Max):*
  - belief in precautions → response efficacy;
  - the age fatality rate (vulnerability = IFR_10age[age_band]) → severity and vulnerability;
  - ease of staying home (occupation_flex) → response cost, reversed. The human value to compare is therefore +0.074.
- *Data (Max):* arm 2's S1 and S2 runs, seeds 0–2, replayed from stored answers (0 requests).
- *Method (Max):*
  - **Per agent:** mean stated caution (1 − P(normal)) over its askings (a) before the run's first death and (b) over
    the whole run. Agents with no askings in a window are left out; n is reported.
  - **Across agents:** regress it on the three traits together, each standardized: belief, the age fatality rate (as
    IFR and, separately, log IFR) and ease. Report standardized β with a bootstrap 95% CI over agents, plus the simple
    correlations, per scenario and window.
  - **No control for current action:** like the surveys, this is the total association.
  - **Information:** the same on C104's 1,000 sampled prompts, for flash and for max (per prompt, weighted as in
    C104).
- *Stated with every table (Max):* a rough comparison — survey effects on self-reported intention or behaviour versus
  Qwen's stated probabilities in our simulated population, whose trait spreads are partly invented (C101, C106).
- *Checks (Max):* the replays reproduce `outputs.npz` bit for bit; the correlations among the three traits are
  printed.
- *Implementation (Claude Code), fixed now:*
  - **The replay** is C106's: arm 2's decision code with the stored answers and no model. An answer missing from the
    store is an error.
  - **An asking's stated caution** = 1 − P(normal) of the answer the agent drew (the stored answer at its picked
    index). Fallback answers (none in these runs) are left out and counted.
  - **Window (a)** = askings whose prompt shows a total of 0 deaths (C104's "before the first death"). One death
    reported as 0.7 rounds to 1, so this is exactly the days up to and including the day of the run's first
    realised death (deaths are counted at the end of the day). **Window (b)** = every asking.
  - **Pooling over seeds.** All six runs have the same 15,000 agents, so per scenario an agent's value is the mean
    over its askings in all three seeds. Per-seed β are printed as information.
  - **Traits:**
    - belief = `response_efficacy`, the value, not the 0–10 level shown;
    - the age fatality rate = `vulnerability`, 10 distinct values;
    - ease = `occupation_flex`.
  - **Standardized β** = the OLS coefficients of the z-scored outcome on the three z-scored traits, z-scored over the
    agents in that window. There are two regressions, one with IFR and one with log IFR.
    - Bootstrap: 1,000 resamples of agents, `default_rng(1216)`, percentile 95% CI.
    - Simple correlations are Pearson's r.
  - **C104 information:**
    - per prompt and model, the mean caution over its 3 answers;
    - C104's weights, with weighted z-scores and weighted least squares;
    - windows: C104's pre_death prompts, and all 1,000;
    - CI from 1,000 bootstrap resamples of prompts within C104's strata (`default_rng(1216)`).
- *Predictions [Speculation] (Max), readings fixed now:*

| Prediction | Confidence |
|---|---|
| Qwen's standardized β for belief is at least 0.50 (twice the human +0.251), in S1 and S2, before the first death | medium |
| By \|β\|, the three traits rank as in PMT: belief > age fatality rate > ease | medium |

- *Where the readings leave a detail open (Claude Code, fixed now):*
  - Prediction 1 is read on the point estimate, in both the IFR and the log-IFR regression.
  - Prediction 2 is read on arm 2's eight regressions (S1 and S2 × both windows × IFR and log IFR). The number in
    which the order holds is reported.

**C109 results. EXPLORATORY. [Measured facts, except where labelled.]** Run 16 Dec 2026, `py -3.14
experiments/step37_batch6.py --t2`. No API calls. Output: `results/batch6/t2.log`, `t2.json`.
- *Checks:*
  - **The replays.** All six reproduce `outputs.npz` bit for bit, with 0 fallbacks.
    - S1 askings: 1,358,427 / 1,010,729 / 1,374,320; first deaths on days 9 / 37 / 18.
    - S2 askings: 583,967 / 2,445,245 / 500,898; first deaths on days 16 / 66 / 18.
  - **Trait correlations over the 15,000 agents (Pearson):**
    - belief–fatality +0.002, belief–log fatality −0.005, belief–ease −0.003;
    - **fatality–ease +0.645 (log fatality–ease +0.572).**
  - **Correction to C109's implementation note:** the age fatality rate takes **9** distinct values, not 10. Bands 2
    and 3 share 0.000309.
- *Stated with every table (Max):* a rough comparison — survey effects on self-reported intention or behaviour versus
  Qwen's stated probabilities in our simulated population, whose trait spreads are partly invented (C101, C106).
- *Standardized β [bootstrap 95% CI] (simple r).* Arm 2 pooled over seeds 0–2; n = agents with an asking in the
  window (all 15,000 in every case).

| data, window | fatality as | belief | age fatality rate | ease |
|---|---|---|---|---|
| **PMT (human, meta-analysis)** | — | **+0.251** | **+0.197 (severity), +0.160 (vulnerability)** | **+0.074** (response cost −0.074, reversed) |
| arm 2 S1, before the first death | IFR | +0.812 [0.807, 0.817] (+0.812) | +0.146 [0.134, 0.159] (+0.187) | +0.061 [0.049, 0.073] (+0.153) |
| arm 2 S1, before the first death | log IFR | +0.813 [0.808, 0.819] | +0.184 [0.174, 0.195] (+0.209) | +0.050 [0.040, 0.060] |
| arm 2 S1, whole run | IFR | +0.876 [0.872, 0.881] (+0.876) | +0.222 [0.212, 0.231] (+0.269) | +0.070 [0.062, 0.079] (+0.211) |
| arm 2 S1, whole run | log IFR | +0.878 [0.873, 0.882] | +0.207 [0.199, 0.215] (+0.257) | +0.095 [0.087, 0.103] |
| arm 2 S2, before the first death | IFR | +0.827 [0.822, 0.832] (+0.827) | +0.159 [0.148, 0.170] (+0.199) | +0.060 [0.049, 0.072] (+0.160) |
| arm 2 S2, before the first death | log IFR | +0.829 [0.824, 0.834] | +0.202 [0.192, 0.212] (+0.225) | +0.047 [0.037, 0.057] |
| arm 2 S2, whole run | IFR | +0.874 [0.870, 0.879] (+0.874) | +0.227 [0.218, 0.237] (+0.277) | +0.074 [0.065, 0.083] (+0.218) |
| arm 2 S2, whole run | log IFR | +0.876 [0.871, 0.881] | +0.235 [0.227, 0.242] (+0.279) | +0.087 [0.079, 0.095] |
| C104 flash, before the first death (228 prompts) | IFR | +0.409 [0.197, 0.572] | −0.048 [−0.229, 0.136] | +0.087 [−0.102, 0.284] |
| C104 flash, all 1,000 prompts | IFR | +0.400 [0.326, 0.475] | +0.074 [0.003, 0.142] | +0.066 [−0.011, 0.145] |
| C104 max, before the first death (228) | IFR | +0.412 [0.182, 0.586] | +0.107 [−0.066, 0.301] | +0.099 [−0.102, 0.316] |
| C104 max, all 1,000 prompts | IFR | +0.469 [0.408, 0.529] | +0.145 [0.085, 0.206] | +0.098 [0.024, 0.173] |

  The C104 rows with log IFR are in `t2.log`. In two of them ease ranks above fatality.
- *Per seed (information, log IFR, before the first death):* belief β is 0.673–0.701 in S1 and 0.674–0.747 in S2.
  Over the whole run it is 0.771–0.846.

| Prediction (Max) | Result |
|---|---|
| Belief β ≥ 0.50 in S1 and S2 before the first death | **Holds:** +0.812 / +0.813 (S1, IFR / log IFR) and +0.827 / +0.829 (S2) |
| Order by \|β\|: belief > age fatality rate > ease | **Holds** in 8 of 8 arm-2 regressions |

- *Reading:*
  - **[Fact] The size of Qwen's belief β depends on how many answers are averaged.**
    - Per seed (about 3–20 askings per agent before the first death: 44,979–298,376 askings over about 15,000 agents) it is 0.67–0.75.
    - Pooled over three seeds it is 0.81–0.83.
    - On C104's prompts (3 answers each, different situations) it is 0.40–0.47, below 0.50.
    - Averaging removes answer-to-answer noise from the outcome, which raises a standardized β. The human values are
      per respondent, so the comparison is rough in scale as well as in kind.
  - **[Fact]** The order belief > age fatality rate > ease holds in every arm-2 regression.
  - **[Fact]** Age fatality rate and ease are correlated at +0.64 in the population, so their separate β partly
    trade off against each other. On C104's prompts their order is unstable.
  - **[Speculation, medium]** Arm 2's belief effect is about 2.5–3.5 times the human +0.251, and its fatality and
    ease effects are near the human sizes (0.15–0.24 against 0.16–0.20; 0.05–0.10 against 0.07).

**C110 — Raw death counts versus death rate. EXPLORATORY (Max, 16 Dec 2026). Design written 16 Dec 2026, 23:22
(+08:00), before any check or request.** Batch 6, Test 3. `experiments/step37_batch6.py --t3check`,
`--t3run <model>`, `--t3report`. **Spends Qwen credits: up to $0.50 approved (plan about $0.20).**
- *Why (Max):* arm 2 saw tiny death numbers partly because the town has 15,000 people.
  - C100 held the counts fixed and changed the town size (flash M8: 0.772 at 1,000; 0.632 at 15,000; 0.605 at
    1,000,000).
  - This test holds the death RATE fixed instead, to see whether Qwen reacts to bigger raw numbers.
- *Design (Max):*
  - C100's four bases (P2, P8, M2, M8), frozen v2 template, rendered exactly as in C100.
  - Two death levels per 15,000 people: 1 and 5 deaths in the past week.
  - Town sizes 15,000, 150,000 and 1,000,000, with past-week, week-before and total deaths scaled by the same factor
    (×10, ×66.7, rounded to whole numbers).
    - P bases: week before 0, total = past week.
    - M bases: week before equal to past week, total 20 per 15,000 (200 and 1,333 when scaled).
  - 4 bases × 2 levels × 3 sizes = 24 prompts. flash 20 repeats, max 10 (480 + 240 requests); A79 settings, thinking
    off.
- *Checks before any call (Max; stop if one fails):*
  - text diff: each prompt differs from its base only in the town-size and death lines;
  - where a prompt equals one already asked in C100, reuse its answers and say so;
  - plan: print calls and cost per model, with caps 10% above.
- *Measures (Max):*
  - mean caution per prompt;
  - per base, level and model: the change from 15,000 to 1,000,000 at a fixed rate, beside C100's change at fixed
    counts.
- *Implementation (Claude Code), fixed now:*
  - **Fields** are C100's `base_fields` (P: day 10; M: day 60; social norm, age band, fatality, ease 0.5, belief 0.5,
    action normal as C100), with:
    - population = 15,000, 150,000 or 1,000,000;
    - deaths_7day_mean = past week / 7 and deaths_7day_mean_7d_ago = week before / 7 (as C100);
    - deaths_cumulative = total.
  - **Scaled counts** are rounded half up to whole numbers:
    - 1 → 1, 10, 67;
    - 5 → 5, 50, 333;
    - 20 → 20, 200, 1,333.
    - Checked: the rendered past-week, week-before and total figures equal these counts.
  - **The text-diff base** is the same base at 15,000 with the same level. The town line and the death line are
    `{population}`'s and `{deaths_recent}`'s template lines.
  - **Reuse** is matched by the SHA-256 of the prompt against C100's design. C100 asked every prompt 20 times to
    flash and 10 times to max, so a reused prompt keeps its C100 answers and is not asked again.
  - **Requests:**
    - C100's client and loop (A79 settings, thinking off, A64/A61 as in the runs), at most 2 at a time;
    - stop on any HTTP 429;
    - order permuted with `default_rng(20261216)`;
    - stored in `results/ratefix/<model>/`;
    - cap per model = planned decisions × 1.10, rounded;
    - flash first.
  - **Cost estimate:** C100's token model (53.03 + 0.2635 × characters in, 13.5 out; max 13 fewer in); prices C57.
  - **Caution:**
    - per prompt: the mean of 1 − P(normal) over its valid answers, SE = SD/√n;
    - the change 15,000 → 1,000,000: the difference of the two means, SE = √(SE₁² + SE₂²);
    - C100's change at fixed counts: the same estimator on C100's town levels 15,000 and 1,000,000 (the base's own
      counts).
    - The 150,000 means are printed as information.
- *Prediction [Speculation] (Max), reading fixed now:* at a fixed death rate, moving from 15,000 to 1,000,000 people
  raises caution by more than 2 SE in at least half of the 16 model × base × level cells (low-medium).
  - Claude Code's reading of "raises by more than 2 SE": the difference is positive and larger than 2 SE.

**C110 results. EXPLORATORY. [Measured facts, except where labelled.]** Checks and requests 16 Dec 2026, 23:37–23:41 (+08:00):
`py -3.14 experiments/step37_batch6.py --t3check`, `--t3run qwen3.8-flash`, `--t3run qwen3.8-max`, `--t3report`.
Output: `results/ratefix/` (`check.log`, `design.json`, `<model>/answers.jsonl`, ledgers, `report.log`, `report.json`).
- *Checks (all passed before any request):*
  - **Rendered counts.** The past-week, week-before and total figures shown equal the intended counts in all 24
    prompts.
  - **Text diff.** Each 150,000 and 1,000,000 prompt differs from the same base and level at 15,000 only in lines 0
    and 2 (the town line and the death line). Each 15,000 prompt differs from C100's base only in the death line, or
    not at all.
  - **Reuse.** 6 of the 24 prompts are identical to prompts C100 already asked: P2 and P8 at past week 1 and 5
    (C100's `past_week=1` and `=5`), and M2 and M8 at level 5 (C100's bases). Their C100 answers are reused (flash
    20, max 10 each, all valid) and they were not asked again.
  - **Plan.** 18 prompts were asked:
    - flash 360 decisions, cap 396 requests, about $0.020;
    - max 180 decisions, cap 198, about $0.125;
    - total about $0.145, at most $0.159 at both caps, within the $0.50 approved.
- *Requests:*

| model | requests | cost | wall time | retries | invalid replies | fallbacks | HTTP |
|---|---|---|---|---|---|---|---|
| qwen3.8-flash | 360 (cap 396) | $0.0198 (116,260 in / 4,992 out tokens) | 2.3 min | 0 | 0 | 0 | all 200 |
| qwen3.8-max | 180 (cap 198) | $0.1267 (55,790 in / 2,520 out tokens) | 1.7 min | 0 | 0 | 0 | all 200 |

  Total 540 requests, $0.1465. At most 2 at a time; no HTTP 429.
- *Caution (1 − P(normal)), mean ± SE (n = 20 for flash, 10 for max). The change is from 15,000 to 1,000,000 people,
  with |change|/SE in brackets. C100's change is at fixed counts (the base's own counts: 0 deaths in P, 5 / 5 / 20 in
  M):*

| model | base | level per 15,000 | 15,000 | 150,000 | 1,000,000 | change at a fixed rate | C100: change at fixed counts |
|---|---|---|---|---|---|---|---|
| flash | P2 | 1 | 0.557 ± 0.029 | 0.578 ± 0.031 | 0.625 ± 0.028 | +0.068 ± 0.040 (1.7) | −0.027 ± 0.040 (0.7) |
| flash | P2 | 5 | 0.560 ± 0.027 | 0.598 ± 0.032 | 0.588 ± 0.028 | +0.028 ± 0.039 (0.7) | −0.027 ± 0.040 (0.7) |
| flash | P8 | 1 | 0.645 ± 0.027 | 0.660 ± 0.024 | 0.688 ± 0.026 | +0.043 ± 0.037 (1.2) | +0.090 ± 0.050 (1.8) |
| flash | P8 | 5 | 0.655 ± 0.028 | 0.652 ± 0.030 | 0.657 ± 0.037 | +0.002 ± 0.046 (0.1) | +0.090 ± 0.050 (1.8) |
| flash | M2 | 1 | 0.542 ± 0.021 | 0.560 ± 0.033 | 0.548 ± 0.034 | +0.005 ± 0.040 (0.1) | +0.055 ± 0.045 (1.2) |
| flash | M2 | 5 | 0.550 ± 0.037 | 0.598 ± 0.029 | 0.630 ± 0.037 | +0.080 ± 0.052 (1.5) | +0.055 ± 0.045 (1.2) |
| flash | M8 | 1 | 0.568 ± 0.032 | 0.595 ± 0.032 | 0.625 ± 0.028 | +0.057 ± 0.043 (1.4) | −0.027 ± 0.041 (0.7) |
| flash | M8 | 5 | 0.632 ± 0.028 | 0.627 ± 0.046 | 0.640 ± 0.045 | +0.008 ± 0.053 (0.1) | −0.027 ± 0.041 (0.7) |
| max | P2 | 1 | 0.425 ± 0.008 | 0.410 ± 0.007 | 0.480 ± 0.008 | **+0.055 ± 0.012 (4.7)** | −0.010 ± 0.010 (1.0) |
| max | P2 | 5 | 0.435 ± 0.017 | 0.405 ± 0.005 | 0.420 ± 0.008 | −0.015 ± 0.019 (0.8) | −0.010 ± 0.010 (1.0) |
| max | P8 | 1 | 0.855 ± 0.005 | 0.845 ± 0.005 | 0.850 ± 0.000 | −0.005 ± 0.005 (1.0) | −0.030 ± 0.017 (1.7) |
| max | P8 | 5 | 0.850 ± 0.000 | 0.850 ± 0.000 | 0.850 ± 0.000 | +0.000 ± 0.000 (every answer identical) | −0.030 ± 0.017 (1.7) |
| max | M2 | 1 | 0.410 ± 0.007 | 0.405 ± 0.005 | 0.440 ± 0.023 | +0.030 ± 0.024 (1.2) | −0.000 ± 0.009 (0.0) |
| max | M2 | 5 | 0.410 ± 0.007 | 0.400 ± 0.000 | 0.465 ± 0.020 | **+0.055 ± 0.021 (2.6)** | −0.000 ± 0.009 (0.0) |
| max | M8 | 1 | 0.820 ± 0.011 | 0.775 ± 0.013 | 0.840 ± 0.012 | +0.020 ± 0.017 (1.2) | +0.005 ± 0.009 (0.6) |
| max | M8 | 5 | 0.845 ± 0.005 | 0.820 ± 0.008 | 0.850 ± 0.000 | +0.005 ± 0.005 (1.0) | +0.005 ± 0.009 (0.6) |

| Prediction (Max) | Result |
|---|---|
| At a fixed death rate, 15,000 → 1,000,000 people raises caution by more than 2 SE in at least 8 of the 16 cells | **Fails:** 2 of 16 (max P2 level 1, +0.055, 4.7 SE; max M2 level 5, +0.055, 2.6 SE) |

- *Reading:*
  - **[Fact]** 13 of the 16 point estimates are positive (all 8 for flash), 1 is zero and 2 are negative. flash's
    mean change is +0.036, against C100's fixed-count changes of −0.027 to +0.090.
  - **[Fact]** max's answers in the band-8 bases barely vary: caution sits at 0.85 in nearly every answer. Its SE
    there is 0–0.013.
  - **[Speculation, medium]** Qwen may lean slightly towards more caution when the raw counts are bigger at the same
    rate, by a few points. That is too small to show in one cell with 10–20 repeats. The test does not show a large
    raw-count effect.
  - **[Fact] Rendering, information only.** The frozen v2 renderer prints totals without a thousands separator ("In
    total, 1333 people …"), while the town size has one ("a town of 1,000,000 people"). It also prints "1 people" at
    level 1. Both are the frozen template's behaviour, unchanged here.

*Order (C108–C110):*
- these entries are committed first;
- then Test 1, then Test 2, then Test 3's checks and plan, then its requests (flash first);
- a test whose checks fail stops and is reported;
- results and code are committed and pushed at the end.
- Pools use at most 8 workers.
- S3: the runner, `results/arm2/S3_N15000_seed*`, `experiments/step18_arm2_run.py`, `src/` and `prompts/` are not
  touched.

*Correction 16 Dec 2026 (the entries above are otherwise unchanged):* the three design times first read 23:40, a
time typed before it had passed. The entries were committed at 23:22:43 (+08:00) (commit 4b88bbc); Test 1 started
after that, at about 23:27.

**C111 — Stand-in (c): a belief-matched placebo. EXPLORATORY, decided after seeing C89's results (Max, 18 Dec 2026).
Design written 18 Dec 2026, 22:47 (+08:00), before any of it was run or computed.** Batch 7, Part 1.
`experiments/step38_batch7.py --c`. **No API calls.**
- *Why (Max):* in S1 and S3 arm 2 flattens the epidemic far more than stand-in (b) (S3, C89 Part C: +17.4 points of
  peak reduction, +0.157 final S), although E24 does not separate the two. Two candidate reasons:
  - (i) arm 2's small reaction to deaths (C89 Part D: +0.0118 per weekly death) comes when many people are infectious;
  - (ii) in arm 2 the same high-belief people stay careful, while stand-in (b) resamples by current action and age band
    only, so who is careful reshuffles over time.
  - Stand-in (c) keeps (ii) and still has no reaction to deaths.
- *Design (Max):*
  - **Built exactly as stand-in (b)** (C74/C76): C74's pool of arm 2's S1 answers given at a zero 7-day death figure,
    seeds 0–2, and arm 2's own decision code. The only change is the cells: current action × age band × shown belief
    level (0–10), 330 cells instead of 30.
  - **Cell-size rule, fixed now:** a cell with fewer than 50 answers is merged with the nearest belief level(s) in the
    same action × age band until it has at least 50. Every merge is reported.
  - **Runs:** S1, seeds 0–9.
  - **Measures, as for stand-in (b) (C74, C87, C89):** mean caution; peak reduction and final S against the control;
    stretch; E24 and E26 under both signals; C92's protection over time; C99's infectious-weighted protection.
  - **Comparisons (C70 grading):** (c) − (b), seeds 0–9, paired; arm 2 − (c) in S1 and in S3, seeds 0–2, paired.
  - **Information:** (c) under C108's settled start (variant B), S1, seeds 0–9: E24, E26 and caution SD.
- *Check (Max; Part 1 stops if it fails):* with the belief split switched off, the code reproduces stand-in (b)'s stored
  S1 runs (`results/arm2/noreaction/runs.npz`, seeds 0–9) bit for bit in every stored field.
- *Where the design leaves a detail open (Claude Code, fixed now):*
  - **Random stream:** (run seed, 74), as stand-in (b)'s. The check needs it. The same seed picks different answers once
    the cells differ.
  - **Shown belief** is the whole number in the prompt, half-up of 10 × response efficacy. For the pool it is read from
    each answer's prompt text: `results/arm2/answers_table.npz` (C81), whose S1 rows must equal C74's pool file row by
    row (day, zero signal, action, age band, the three shares). If they do not, Part 1 stops.
  - **Merging:** the small cell adds the levels one step away on both sides, then two steps, and so on, until it has at
    least 50 answers, and draws uniformly from them all. A neighbour with 50 or more keeps its own cell, so a merge
    never blurs a large cell. Each merge is listed with the number of people in the population who could use it and the
    answers drawn from it.
  - **S3 runs.** Max's design checks on seed 0 that (c)'s S3 run equals its S1 run in infections and caution, then uses
    the S1 runs for the S3 comparisons. That covers caution, peak reduction, final S, stretch and protection. E24, E26
    and the window "before the first death" need S3's own deaths, so (c) is run in S3 on seeds 0–9 and the identity is
    checked on all ten. If it fails, the S3 comparisons stop.
  - **Code for the measures:** C87's and C108's for E24 and E26, C66's for the rest, C92's three windows, C99's 1 − m̄.
    Stand-in (b)'s and arm 2's values are the stored ones of C92 and C99, or are recomputed from their stored runs.
  - **Grading:** within 2 SE no evidence either way; beyond 2 SE weak; beyond t(0.975, n − 1) clear (4.30 at n = 3, 2.26
    at n = 10). SE = SD/√n of the paired differences.
- *Predictions [Speculation] (Max), with readings fixed now:*

| Prediction | Confidence | Read as |
|---|---|---|
| (c) closes at least half of the peak-reduction gap between (b) and arm 2, in S1 and in S3 | low-medium | [mean (c) − mean (b)] / [mean arm 2 − mean (b)] ≥ 0.5 on seeds 0–2, in both scenarios. Seeds 0–9 for (b) and (c), with arm 2 on 0–2, as information |
| (c) passes E26 under both signals | high | S1, seeds 0–9: more than half the runs meet (i)–(iii), under each signal. S3 as information |
| (c)'s E24 is at least as high as (b)'s under both signals | medium | S1, seeds 0–9: mean E24 of (c) ≥ mean E24 of (b), under each signal. S3 as information |
| Under the settled start, (c) fails E26 in at least 6 of 10 runs | medium | S1, seeds 0–9, read under each signal separately and reported for both, as C108 did |

- *Also in batch 7, with no new design:* C96's S3 rows (Part 2) and C91's S1 and S2 comparison figures redrawn with the
  shortened y-label (Part 3). They are added under C96 and C91.

**C111 results. EXPLORATORY. [Measured facts, except where labelled.]** Run 18 Dec 2026, `py -3.14
experiments/step38_batch7.py --check`, then `--runs` (30 runs, 1.6 min, 8 workers), `--report` and `--info`. 0 requests.
Output: `results/batch7/c_check.log`, `c_runs.npz`, `c_report.{log,json}`, `c_info.{log,json}`.

*Checks (all passed):*
- **Split off = stand-in (b):** with one belief level, the code reproduces (b)'s stored S1 runs bit for bit (11 fields and
  the number of answers drawn, seeds 0–9).
- C81's S1 rows equal C74's pool file row by row, and the weekly figure shown is 0 exactly on the pool's zero-signal rows.
- Each cell's belief level equals the number in the prompt, for every distinct prompt of every run.
- (c)'s S3 runs equal its S1 runs bit for bit in everything except H, deaths and the death signal (seeds 0–9).
- The protection code reproduces C92's stored values for (b) and arm 2.
- Settled start: every run starts with 10 infected and 14,990 susceptible people. Caution at seeding is 0.727, and
  changes by at most 0.0091 between days 53 and 60 (C108's limit 0.01).

*Merges: 8 of 330 cells.* The pool has 1,118,834 answers. The other 322 cells hold 65 or more each (median 2,119).

| current action | age band | belief | own answers | levels used | answers after merging | people with this band and belief | answers drawn, S1 seeds 0–9 |
|---|---|---|---|---|---|---|---|
| normal | 9 | 10 | 26 | 9–10 | 369 | 3 | 100 |
| stay home | 0 | 0 | 26 | 0–1 | 589 | 10 | 79 |
| stay home | 1 | 0 | 49 | 0–1 | 531 | 14 | 155 |
| stay home | 2 | 0 | 28 | 0–1 | 434 | 6 | 45 |
| stay home | 3 | 0 | 33 | 0–1 | 494 | 9 | 114 |
| stay home | 6 | 0 | 43 | 0–1 | 745 | 10 | 125 |
| stay home | 7 | 0 | 25 | 0–1 | 1,072 | 8 | 123 |
| stay home | 9 | 0 | 28 | 0–1 | 1,096 | 3 | 82 |

- The merged cells supplied 823 of 3,194,945 answers drawn (0.03%).

*Measures (mean ± SE). (b) and (c) have the same infections and caution in S3 as in S1, so only their death-dependent rows
differ there:*

| Measure | (b), S1, 0–9 | (c), S1, 0–9 | (b), S1, 0–2 | (c), S1, 0–2 | arm 2, S1, 0–2 | arm 2, S3, 0–2 |
|---|---|---|---|---|---|---|
| mean caution | 0.726 ± 0.000 | 0.724 ± 0.001 | 0.725 ± 0.001 | 0.722 ± 0.001 | 0.761 ± 0.003 | 0.779 ± 0.006 |
| peak reduction | 0.703 ± 0.006 | 0.695 ± 0.007 | 0.686 ± 0.010 | 0.688 ± 0.003 | 0.849 ± 0.024 | 0.860 ± 0.012 |
| final S | 0.344 ± 0.003 | 0.346 ± 0.004 | 0.346 ± 0.002 | 0.351 ± 0.005 | 0.493 ± 0.010 | 0.503 ± 0.004 |
| stretch | ×2.73 ± 0.06 | ×2.71 ± 0.07 | ×2.56 ± 0.04 | ×2.64 ± 0.10 | ×5.18 ± 0.28 | ×4.85 ± 0.30 |
| E24 28-day | +0.754 ± 0.026 | +0.709 ± 0.030 | +0.794 ± 0.056 | +0.688 ± 0.043 | +0.838 ± 0.048 | +0.709 ± 0.017 |
| E24 7-day | +0.687 ± 0.024 | +0.528 ± 0.039 | +0.687 ± 0.026 | +0.510 ± 0.052 | +0.728 ± 0.075 | +0.662 ± 0.034 |
| E26, both signals | PASS 10/10 | PASS 10/10 | PASS 3/3 | PASS 3/3 | PASS 3/3 | PASS 3/3 |
| protection to the first death | 0.322 ± 0.015 | 0.326 ± 0.014 | 0.307 ± 0.042 | 0.310 ± 0.034 | 0.353 ± 0.043 | 0.371 ± 0.016 |
| protection to the control's peak | 0.377 ± 0.001 | 0.377 ± 0.001 | 0.379 ± 0.002 | 0.378 ± 0.001 | 0.457 ± 0.016 | 0.453 ± 0.010 |
| protection, infection days | 0.437 ± 0.000 | 0.437 ± 0.000 | 0.437 ± 0.001 | 0.436 ± 0.000 | 0.476 ± 0.004 | 0.493 ± 0.007 |
| 1 − m̄ (infection-weighted) | 0.456 ± 0.001 | 0.454 ± 0.001 | 0.456 ± 0.001 | 0.454 ± 0.000 | 0.536 ± 0.006 | 0.539 ± 0.006 |

- S3's own E24, seeds 0–9: (b) +0.723 / +0.682 (28-day / 7-day), (c) +0.746 ± 0.034 / +0.605 ± 0.039. Seeds 0–2: (c)
  +0.710 / +0.562. (c) passes E26 in S3 too (10/10 under both signals).

*Paired comparisons (mean ± SE, |mean|/SE, grade: **C** clear, **W** weak, **N** no evidence either way):*

| Measure | (c) − (b), S1, n = 10 | arm 2 − (c), S1, n = 3 | arm 2 − (c), S3, n = 3 |
|---|---|---|---|
| mean caution | −0.0017 ± 0.0007, 2.58 C | +0.038 ± 0.003, 12.3 C | +0.056 ± 0.006, 8.72 C |
| peak reduction | −0.008 ± 0.005, 1.45 N | +0.161 ± 0.024, 6.66 C | +0.171 ± 0.016, 11.0 C |
| final S | +0.002 ± 0.002, 0.76 N | +0.142 ± 0.015, 9.69 C | +0.152 ± 0.007, 22.0 C |
| stretch | −0.02 ± 0.06, 0.29 N | +2.54 ± 0.35, 7.33 C | +2.21 ± 0.25, 8.67 C |
| E24 28-day | −0.044 ± 0.034, 1.32 N | +0.150 ± 0.077, 1.94 N | −0.001 ± 0.031, 0.04 N |
| E24 7-day | −0.160 ± 0.024, 6.53 C | +0.218 ± 0.083, 2.63 W | +0.100 ± 0.057, 1.77 N |
| protection to the first death | +0.004 ± 0.006, 0.66 N | +0.042 ± 0.015, 2.84 W | +0.040 ± 0.009, 4.42 C |
| protection to the control's peak | +0.001 ± 0.001, 1.18 N | +0.078 ± 0.015, 5.30 C | +0.075 ± 0.009, 8.38 C |
| protection, infection days | +0.000 ± 0.001, 0.87 N | +0.040 ± 0.004, 10.8 C | +0.057 ± 0.008, 7.39 C |
| 1 − m̄ | −0.0011 ± 0.0004, 3.16 C | +0.082 ± 0.006, 13.7 C | +0.085 ± 0.006, 13.3 C |

- In S3, (c) − (b) on E24 (information, n = 10) is +0.023 ± 0.051 (28-day, N) and −0.077 ± 0.043 (7-day, N).

*Settled start (C108's variant B), S1, seeds 0–9, information:*

| | E24 28-day | E24 7-day | E26 (i)/(ii)/(iii)/all, both signals | caution SD |
|---|---|---|---|---|
| (c), settled | +0.711 ± 0.025 | +0.555 ± 0.025 | 10/0/10/0, FAIL | 0.0112 ± 0.0003 |
| (c), as run | +0.709 ± 0.030 | +0.528 ± 0.039 | 10/10/10/10, PASS | 0.0824 ± 0.0015 |
| (b), settled (C108) | +0.675 ± 0.021 | +0.687 ± 0.028 | 10/0/10/0, FAIL | 0.0085 ± 0.0003 |

| Prediction (Max) | Result |
|---|---|
| (c) closes at least half of the peak-reduction gap between (b) and arm 2, in S1 and S3 (low-medium) | **Fails:** 1.5% in S1 and 1.4% in S3 (seeds 0–2). With (b) and (c) on seeds 0–9: −5.4% and −5.0% |
| (c) passes E26 under both signals (high) | **Holds:** 10/10 under each |
| (c)'s E24 is at least (b)'s under both signals (medium) | **Fails:** lower under both, +0.709 against +0.754 (28-day, N) and +0.528 against +0.687 (7-day, C) |
| Under the settled start, (c) fails E26 in at least 6 of 10 runs (medium) | **Holds:** 10 of 10 under each signal, all on (ii) (caution SD) |

*Did the belief split work? Information, added after seeing the result above (`--info`; S1, seeds 0–2; every run's
infections equal its stored run):*

| | Share careful on day 60, never-ill people, belief 0–2 / 3–4 / 5–6 / 7–8 / 9–10 | Careful on day 90: people careful on day 60 minus the others | Caution on day 7 |
|---|---|---|---|
| (b) | 0.744 / 0.750 / 0.747 / 0.747 / 0.751 | +0.017 ± 0.001 | 0.523 ± 0.003 |
| (c) | 0.518 / 0.679 / 0.769 / 0.855 / 0.913 | +0.089 ± 0.007 | 0.539 ± 0.001 |
| arm 2 | 0.664 / 0.779 / 0.857 / 0.909 / 0.944 | +0.084 ± 0.004 | 0.617 ± 0.003 |

- **[Fact]** The split works. In (c) the same high-belief people stay careful, about as persistently as in arm 2. In (b) who
  is careful does not depend on belief.

*Reading:*
- **[Fact]** Making the same people careful changes the epidemic hardly at all. (c)'s curve is not distinguishable from
  (b)'s on seeds 0–9, and the gap to arm 2 stays (peak reduction +16 to +17 points, clear in S1 and S3). Candidate reason
  (ii) is not supported.
- **[Fact]** Arm 2's extra protection is a matter of level: it is more careful than (c) at every belief level on day 60,
  and gives 0.46 against 0.38 protection up to the control's peak.
- **[Fact]** Part of that level is there before any death. On day 7, arm 2's caution is 0.617 against (c)'s 0.539. No one
  has died yet in any of arm 2's three runs (first deaths on days 9, 37 and 18). A reaction to deaths cannot cause that
  part.
- **[Speculation, medium-high]** The pool itself explains that early part. Both stand-ins draw at every moment from all of
  arm 2's zero-signal answers, and 87% of those were given after the first death, half of the pool on day 288 or later. They
  are less cautious than the answers given before any death (C97: an asked normal person turns careful with chance 0.348 in
  the pool against 0.406 before any death; a careful person returns to normal with chance 0.124 against 0.098).
  - So the gap between arm 2 and either stand-in is not only arm 2's reaction to deaths. Candidate reason (i) is neither
    confirmed nor measured here.
- Not explained: why (c)'s 7-day E24 falls below (b)'s in S1.

*Caveat, 18 Dec 2026 (Max; the text above is unchanged):* stand-in (c) draws from the same zero-death pool as (b), so the
caveat at the end of C74 applies. The differences between arm 2 and (c) in peak reduction, final S and protection mix any
reaction to deaths with the pool's timing mismatch, and are **not read as evidence of a reaction to deaths.** The E24 and E26
results are unaffected. So is (c) − (b), because both draw from the same pool.

**C112 — Few-shot rules for arm 3 ("arm 3, few-shot"; A88). EXPLORATORY, decided after the earlier results were seen (Max, 19
Dec 2026). Design written 19 Dec 2026, 11:28 (+08:00), before anything was drawn or sent.** `experiments/step39_fewshot.py`.
**Step 2 spends API credits** (approved: up to 15 requests and $0.20).
- *Question:* does Qwen write a rule closer to its own direct answers (arm 2) when it first sees 30 of those answers?
- *Not changed:* the zero-shot rules, the frozen v2 arm-3 instruction, `prompts/`, the runner and every stored answer.
- *Marked (CC):* details Max left open, chosen by Claude Code and fixed here.

*1. The 30 examples:*
- **Source:** arm 2's S1 runs, seeds 0–2, replayed from stored answers (0 requests; each replay must reproduce its
  `outputs.npz` bit for bit).
- **Situations:** one from each of C104's 27 strata (phase × current action × age group, C104's definitions, on the S1 runs
  only), plus 3 at random.
  - (CC) Within a stratum: one distinct prompt, uniformly. The 3 extra: uniformly from the S1 prompts not yet picked.
  - (CC) Seed `default_rng([1219, 0])`; prompts sorted by SHA-256 before each draw. The same generator then shuffles the 30
    lines, so that their order carries no pattern.
- **Fields shown:** all 11 perception fields, under the names the frozen instruction uses (`p.day`, …), as raw values.
  - (CC) Where one prompt was shown to several agents, the raw values are those of the first agent asked (as C104).
  - (CC) Values have 4 significant digits, and more only if the line would otherwise render to a different prompt.
- **Answer shown:** the mean of arm 2's stored S1 answers to that prompt, in whole percents summing to 100 (CC: largest
  remainder). The number of answers behind each mean is recorded but not shown.
- **Not shown:** infections, outcomes, curves, or any label of stratum, seed or run.
- The set and its SHA-256 are committed before generation. All 5 rules see the same set.

*2. The instruction:* the frozen v2 arm-3 instruction word for word, plus one block.
- (CC) The block goes between the list of attributes of `p` and "Rules for the function:", because it uses the names that the
  list defines.
- Exact wording (Max's lead-in on one line, then 30 lines of this form, then one blank line):

```
Examples of decisions in this town. Each line shows a situation and the split between A, B and C (in %) chosen for it.
p.population=…, p.day=…, p.deaths_7day_mean=…, p.deaths_7day_mean_7d_ago=…, p.deaths_cumulative=…, p.social_norm=…, p.age_band=…, p.vulnerability=…, p.occupation_flex=…, p.response_efficacy=…, p.current_action="…": A=…, B=…, C=…
```

- The disease stays unnamed.

*3. Generation, as C62 step 3b:*
- qwen3.8-flash, A79 settings, thinking off, max_tokens 8192, the same A53 checks on the same grid, at most 15 requests (its own
  ledger). Rules 1–5 are generated in parallel, then each failed one again, round by round.
- Every rule that passes is kept. None is picked or dropped because of its results.
- Frozen with hashes in `src/arm3_rules/qwen_v2_fewshot/` before any simulation, beside the example set and the instruction.
- **If fewer than 5 pass within 15 requests: stop and report. Nothing is simulated or scored.**
- *Known in advance:* in C62, 10 of 15 generations failed a check, and the 15th request gave the fifth rule. At that pass rate
  (1 in 3) the chance of 5 passes in 15 requests is about 60% [computed, assuming independent attempts]. Five of those failures
  returned sums of 100 instead of 1; examples in percent may make that more common [Speculation, medium].

*4. Scoring, fixed before generation:*

**(a) Main score: match to arm 2.**
- *Situations:* distinct prompts from arm 2's runs (seeds 0–2), one sample per scenario: S1-unseen, S2 and S3. The 30 example
  prompts are left out of all three.
  - (CC) 1,000 per scenario, with C104's strata, allocation and weights applied within each scenario. A prompt's weight is its
    share of the askings. Seeds `default_rng([1219, k])`, k = 1, 2, 3 for S1, S2, S3.
- *Target:* the mean of arm 2's stored answers to that prompt in that scenario.
- *Gaps:* (CC) **caution gap** = |rule's caution − target's caution|, where caution = stay home + precautions; **stay-home gap**
  = the same for stay home. Each is averaged over situations with the weights. Signed differences are reported too.
- *SE:* C104's stratified linearisation, with the situation as the unit.
- *Reported:* per rule and per scenario, for the 5 few-shot and the 5 zero-shot Qwen rules, and for each set's average (the 5
  rules' gaps averaged within each situation first).
- *Reference 1, arm 2 against its own repeat answers (the noise floor):* (CC) on the sampled situations with at least 2 stored
  answers, each answer against the mean of the others, averaged.
  - That sets one noisy answer against a mean, so it is larger than what a perfect copy would score against the mean of n
    answers. Multiplying by √(n − 1)/n corrects this (exact if the gaps scale with the noise SD). Both are reported, next to
    the rules' gaps on the same situations.
- *Reference 2, placebo (b)'s cells:* the mean answer of C74's cell (current action × age band). This is a copy that knows only
  those two facts. Its pool is S1 answers, so it has seen S1's answers too.

**(b) One-fact profile.** The few-shot rules on C100's 174 distinct prompts, with effects computed as in C100 (highest minus
lowest level, and the signed difference), next to flash's direct answers and the zero-shot rules.

**(c) Epidemic runs.** S1–S3, seeds 0–9 (150 runs), in C66's world. Peak reduction, final S, stretch (flagged TRUNCATED under A35
if any run is active at day 600), E24 and E26 under both signals (A84), and mean caution. Next to arm 1, the zero-shot rules,
placebo (b) and arm 2 (seeds 0–2).
- *Grading (C70):* paired by seed; N within 2 SE, W beyond 2 SE, C beyond t(0.975, n − 1), which is 4.30 at n = 3 and 2.26 at
  n = 10.
- (CC) *Comparisons:* each few-shot rule against arm 2 (n = 3), arm 1 and placebo (b) (n = 10); and the few-shot average
  against the zero-shot average (n = 10). Rule k few-shot and rule k zero-shot are not a pair.

**(d) Reading the code.** For each few-shot rule: which inputs it uses and how, as in C94, with C94's computed values at zero
deaths.

*5. Predictions (Max), written before generation. The readings (CC) are fixed now:*

| Prediction | Confidence | Read as |
|---|---|---|
| P1. The few-shot rules match arm 2 better than the zero-shot rules in S1-unseen, S2 and S3 | medium-high | the few-shot average's mean caution gap minus the zero-shot average's is below 0 beyond 2 SE (same situations), in all three |
| P2. They react less to deaths | medium | caution at 25 past-week deaths minus caution at 0, absolute value, averaged over the 5 rules: smaller for few-shot in all four of C100's bases |
| P3. They are more alike | medium | the range (highest − lowest rule) of mean S1 peak reduction, seeds 0–9, is smaller for few-shot |
| P4. Their average S1 peak reduction is closer to arm 2's 84.9% | low-medium | the distance of the 5-rule mean (seeds 0–9) from 84.9% is smaller for few-shot. Seeds 0–2 for both are information |

*Limits known now:*
- **Five rules per set.** The SEs over situations or seeds say nothing about which rules Qwen would write next time. The spread
  over the 5 rules is reported beside every average.
- **The main score favours this variant by design:** the examples come from the same runs that S1-unseen is drawn from, and S2
  and S3 share the population. It measures how well examples teach a rule to copy arm 2, not which arm is closer to the
  referent.
- **The few-shot rules break A49's rule that arm 3 sees no simulation data.** That is why they are a separate variant.

*Step 1, checks before any request (a failure stops the test):*
1. the replays are bit for bit, and the picker gives the same set when re-run in a new process;
2. every example line renders to the prompt whose answers it carries;
3. the instruction differs from the frozen v2 instruction only by the examples block (the diff is printed);
4. arm 2's mean answers scored against themselves give a gap of exactly 0;
5. the zero-shot rules, run through this test's own run code, reproduce C66's 150 runs bit for bit.

*Order:* this design is committed; examples drawn; checks; examples and instruction committed; plan printed; generation; rules
frozen and committed; scoring and runs; results. Pools use at most 8 workers.

**C112 examples and check results. EXPLORATORY. [Measured facts.]** Run 19 Dec 2026, `py -3.14 experiments/step39_fewshot.py
--replay`, `--pick`, `--check`, `--check5`. 0 requests. Output: `results/fewshot/{replay,pick,check,check5}.log`.
- **Example set:** `src/arm3_rules/qwen_v2_fewshot/examples.json`, SHA-256
  `2042c11abbcb9d31769d46963c703ffdea1f5ccb164bdf6ae4e413f2ca56d48d`.
- **Instruction:** `src/arm3_rules/qwen_v2_fewshot/arm3_instruction_fewshot.txt`, SHA-256
  `0b48083998614cf4ccff3e8c198d0e69509d6e19141f411ce570f4aaa7b9b535` (3,280 → 11,501 characters).
- *Drawn from* 1,097,465 distinct S1 prompts; the smallest of the 27 strata has 1,315.
- *Answers behind the 30 means:* 71 in all. 13 examples rest on 1 answer, 5 on 2, 8 on 3 and 4 on 6, so many of the means
  shown are noisy.
- *Deaths in the examples:* the past-week mean is at most 0.5 a day (3 or 4 people a week). The examples cannot show how arm 2
  would answer at the higher death levels of C100 (10 and 25).
- *Two lines have long decimals* (for example `p.deaths_7day_mean=0.4999999999999999`): the renderer shows 3 deaths for that
  value and 4 for 0.5, so the design's rule kept the digits for the whole line.
- **Checks (all pass):**
  1. All nine replays of arm 2 (S1–S3, seeds 0–2) are bit for bit, and every stored answer is matched to its prompt. The picker
     gives the same set in a new process.
  2. All 30 lines render to the prompt whose answers they carry.
  3. The diff removes nothing and adds only the examples block.
  4. Arm 2's mean answers scored against themselves give a gap of exactly 0 in each scenario (1,000 situations each, 27 of 27
     strata).
  5. The zero-shot rules reproduce C66's 150 runs bit for bit (11 series each).

**C112 generation result: STOPPED. 2 of 5 rules passed within the 15 requests. [Measured facts, except where labelled.]** Run 19
Dec 2026, `py -3.14 experiments/step39_fewshot.py --plan`, then `--generate`. Output: `results/fewshot/generation/` (ledger,
replies, `run.json`) and `generate_console.log`.
- **Per the design, nothing is frozen, scored or simulated, and P1–P4 are not graded.** The scoring code is not written yet.
- *Requests:* 15, which is the cap; all HTTP 200; 0 transport errors; 0 reasoning characters; 74,295 tokens in and 67,356 out;
  about $0.043; 308 s.

| Rule | Attempts | Outcome |
|---|---|---|
| 1 | 1 | PASS (code SHA-256 `0efde8d34a440f30…`) |
| 2 | 1 | PASS (code SHA-256 `3214cdb5b6408906…`) |
| 3 | 5 | FAIL: sums of 100 (attempts 1, 3, 5), reply cut off at 8,192 tokens (2, 4) |
| 4 | 4 | FAIL: syntax error, closing code fence missing (1), sums of 100 (2, 3, 4) |
| 5 | 4 | FAIL: sums of 100 (1, 3), syntax error, unterminated docstring (2, 4) |

- **Why they failed:** 8 of the 13 failures return percents (summing to 100) instead of probabilities (summing to 1). In C62
  the same mistake was 5 of 10 failures. The other 5 are 3 syntax errors and 2 replies that were cut off.
  - The replies are longer than in C62: 4,490 output tokens on average against 2,116. Some work through the examples by hand in
    code comments, and the two that were cut off were still doing so.
  - [Speculation, medium] The examples' "A=14, B=28, C=58" leads Qwen to return percents.
- *Checked after the stop, format only* (`results/fewshot/diagnose.py`): 7 of the 8 "sum 100" replies would pass every check if
  their three numbers were rescaled to sum to 1. The eighth (rule 5, attempt 1) also has an overflow error.
- No rule's behaviour has been looked at, neither of the two that passed nor of the rejected ones. Both passing replies are kept
  in `results/fewshot/generation/staged/`.
- **Open for Max:** how to get the remaining 3 rules, if at all.

*Note 19 Dec 2026, 11:59 (+08:00), on C112 (Max; the text above is unchanged). Written before any further request and before any
rule's behaviour was looked at.*
1. **Request cap raised from 15 to up to 60** [Decision, Max]. Reason: 13 of the first 15 replies failed on format.
   - Rules 1 and 2 stay. The next 3 replies that pass are kept, in order, as rules 3, 4 and 5. The instruction, examples,
     settings and checks are unchanged.
   - *Stop at* 3 more passes, 60 requests or $0.20 in total (the first 15 cost $0.043), whichever comes first. If fewer than 5
     rules pass, stop and report.
   - (CC) Each round sends only as many requests as passes are still needed, so no extra rule can pass. Order = ledger number.
     A round is sent only if it stays within $0.20 even when every reply runs to 8,192 tokens.
   - **The zero-shot rules stay at their 15-request cap.** Pass rates for the report: **zero-shot 5 of 15; few-shot 2 of 15 so
     far.** The final few-shot rate is recorded with the results.
   - *Limit:* the few-shot rules get more attempts than the zero-shot rules had, and a smaller share of the replies passes.
2. **P2, a second comparison:** the death effect from 0 to 5 deaths a week, next to 0 to 25, computed and read the same way.
   P2's own reading (0 to 25) does not change.
   - *Correction [Measured, Claude Code]:* the examples show **at most 3** deaths in the past week (0 in 19 examples, 1 in 6, 2 in
     2, 3 in 3), not "3 or 4" as in the examples entry above. So 5 is just above their range. (CC) 0 to 2 is inside it, and is
     reported too, as information.
   - *Caveats for the report:* 13 of the 30 examples rest on a single answer, and none shows more than 3 deaths in a week.
3. **Side check, information only, never part of the main result:** did the strict check filter out rules that follow the examples
   more closely?
   - Once the 5 main rules are frozen, the 7 percent-format replies from the first 15 requests that pass after dividing by 100
     are fingerprinted: code unchanged, SHA-256 recorded, kept in their own folder.
   - They are scored on the main score (a) only, next to the 5 main rules. No profile and no epidemic runs.
   - (CC) They must pass all the A53 checks after division by exactly 100; any that does not is reported and left out. Percent
     replies among the new requests are counted but not scored.

**C112 results. EXPLORATORY. [Measured facts, except where labelled.]** Run 19 Dec 2026, `py -3.14
experiments/step39_fewshot.py --extend`, then `--match`, `--side`, `--profile`, `--runs` (150 runs, 4.6 min, 8 workers) and
`--report` (scoring code `experiments/step39_score.py`, committed before any few-shot rule was scored). Output:
`results/fewshot/` (`extend_console.log`, `match`, `side`, `profile`, `report`: `.log` and `.json`; `runs.npz`).

*Generation:*
- **40 requests in all (cap 60), 5 passes, about $0.097.** All HTTP 200, 0 errors; 198,120 tokens in, 143,263 out. The further
  25 requests took 8.2 min and gave 3 passes (requests 31, 32 and 40 = rules 3, 4 and 5).
- **Pass rates for the report: zero-shot 5 of 15 (33%); few-shot 5 of 40 (12.5%).**
- *The 35 failures:* sums of 100: 25 (8 + 17); syntax errors: 4; cut off at 8,192 tokens: 3; undefined name: 2; sum of 0.9999: 1.
- Rules frozen and committed before any scoring or simulation. Code SHA-256 (first 16 digits), rules 1–5: `0efde8d34a440f30`,
  `3214cdb5b6408906`, `7865b0c19ff9b447`, `96d9a315cab57b93`, `117f4ecae2851b4f`.

*Checks:* with the zero-shot rules in the few-shot slots, every few-shot minus zero-shot difference is 0. The zero-shot rules give
C100's stored values exactly, and their rows equal C93's stored values at p = 0.3.

| Prediction (Max) | Result |
|---|---|
| P1. Smaller caution gap to arm 2 in S1-unseen, S2 and S3 (medium-high) | **Holds as read:** −0.176 ± 0.003, −0.172 ± 0.004, −0.178 ± 0.003 (1,000 situations each). Over the 5 + 5 rules it is not clear: 1.5–1.6 SE |
| P2. Smaller reaction to deaths, 0 to 25 (medium) | **Fails:** larger in all four bases (mean of 5 rules 0.115–0.280 against 0.073–0.112). Also larger in all four for 0 to 5 and 0 to 2 |
| P3. Smaller range of S1 peak reduction (medium) | **Holds:** 59.3 points against 96.4 (SD 24.5 against 41.9). With 5 rules each this could be chance (F test, one-sided p = 0.16) |
| P4. Average S1 peak reduction closer to 84.9% (low-medium) | **Holds:** 59.6% (25.3 points away) against 50.1% (34.8). Seeds 0–2: 57.9% against 49.2%. Over the rules: +9.5 ± 21.7 points, so also not clear |

**(a) Match to arm 2** (weighted by askings; caution gap / stay-home gap; SE over situations ≤ 0.012):

| | S1-unseen | S2 | S3 |
|---|---|---|---|
| few-shot 1 | 0.074 / 0.148 | 0.076 / 0.155 | 0.072 / 0.136 |
| few-shot 2 | 0.105 / 0.110 | 0.096 / 0.108 | 0.105 / 0.126 |
| few-shot 3 | 0.159 / 0.109 | 0.154 / 0.116 | 0.165 / 0.103 |
| few-shot 4 | 0.337 / 0.086 | 0.284 / 0.098 | 0.339 / 0.089 |
| few-shot 5 | 0.128 / 0.078 | 0.141 / 0.076 | 0.125 / 0.078 |
| **few-shot average** | **0.161 / 0.106** | **0.150 / 0.111** | **0.161 / 0.107** |
| zero-shot 1 | 0.145 / 0.165 | 0.131 / 0.171 | 0.135 / 0.172 |
| zero-shot 2 | 0.153 / 0.207 | 0.149 / 0.243 | 0.138 / 0.196 |
| zero-shot 3 | 0.413 / 0.107 | 0.339 / 0.093 | 0.421 / 0.119 |
| zero-shot 4 | 0.271 / 0.112 | 0.272 / 0.118 | 0.286 / 0.109 |
| zero-shot 5 | 0.698 / 0.190 | 0.720 / 0.186 | 0.716 / 0.211 |
| **zero-shot average** | **0.336 / 0.156** | **0.322 / 0.162** | **0.339 / 0.161** |
| placebo (b)'s cells | 0.063 / 0.064 | 0.068 / 0.060 | 0.067 / 0.074 |

- *Noise floor, situations with at least 2 stored answers (n = 662, 700, 649):*

| | S1-unseen | S2 | S3 |
|---|---|---|---|
| one arm-2 answer against the mean of its others | 0.071 / 0.078 | 0.063 / 0.075 | 0.060 / 0.082 |
| a perfect copy (scaled) | 0.033 / 0.037 | 0.029 / 0.035 | 0.028 / 0.039 |
| few-shot average, same situations | 0.157 / 0.102 | 0.147 / 0.108 | 0.158 / 0.103 |
| zero-shot average, same situations | 0.335 / 0.156 | 0.321 / 0.162 | 0.336 / 0.162 |

- **The few-shot average halves the caution gap.** A few-shot rule beats a zero-shot rule in 20, 19 and 20 of the 25 pairs (exact
  rank test, two-sided p = 0.15, 0.22, 0.15). Much of the zero-shot average comes from rules 3 and 5, which are hardly ever
  careful; without rule 5 it is 0.245, 0.223 and 0.245.
- **No few-shot rule matches arm 2 as well as placebo (b)'s cells,** which know only the current action and the age band. The best,
  rule 1, comes close on caution (0.072–0.076) but not on staying home (0.136–0.155).
  - The cells average 1.1 million answers, so they show what those two facts can give, not what 30 examples could teach.
- Both sets are less careful than arm 2 on average (signed: few-shot −0.107, −0.083, −0.115; zero-shot −0.257, −0.241, −0.275).

**(b) One-fact profile** (highest minus lowest caution; mean over C100's bases and the 5 rules; flash = the range over bases):

| Fact | flash | few-shot mean | zero-shot mean |
|---|---|---|---|
| belief in precautions | 0.78–0.80 | 0.360 | 0.277 |
| current action | 0.32–0.45 | 0.429 | 0.195 |
| % normal | 0.22–0.32 | 0.324 | 0.245 |
| age band | 0.12–0.19 | 0.225 | 0.034 |
| fatality line alone | 0.03–0.16 | 0.241 | 0.043 |
| past-week deaths | 0.06–0.16 | 0.198 | 0.090 |
| ease of staying home | 0.06–0.20 | 0.106 | 0.076 |
| week-before deaths (M) | 0.04–0.05 | 0.062 | 0.037 |
| total deaths (M) | 0.04–0.10 | 0.032 | 0.059 |
| day | 0.10–0.19 | 0.000 | 0.000 |
| town size | 0.04–0.17 | 0.000 | 0.053 |

*Death effect on caution, few-shot rules 1 / 2 / 3 / 4 / 5 (signed), and the mean of absolute values:*

| Base | 0 to 25 | few-shot | zero-shot | flash | 0 to 5: few-shot / zero-shot / flash | 0 to 2: few-shot / zero-shot / flash |
|---|---|---|---|---|---|---|
| P2 | +0.12 / 0.00 / 0.00 / +0.26 / +0.20 | 0.115 | 0.112 | +0.152 ± 0.036 | 0.072 / 0.033 / +0.117 | 0.045 / 0.014 / +0.075 |
| P8 | +0.11 / +0.79 / 0.00 / +0.27 / +0.23 | 0.280 | 0.099 | +0.135 ± 0.055 | 0.145 / 0.034 / +0.148 | 0.076 / 0.015 / +0.160 |
| M2 | +0.04 / +0.01 / 0.00 / +0.30 / +0.32 | 0.133 | 0.075 | +0.007 ± 0.045 | 0.072 / 0.022 / 0.000 | 0.029 / 0.009 / +0.047 |
| M8 | +0.04 / +0.63 / 0.00 / +0.30 / +0.35 | 0.264 | 0.073 | +0.068 ± 0.054 | 0.141 / 0.020 / +0.078 | 0.053 / 0.008 / +0.078 |

- What the few-shot rules share with flash is the habit: every one gives the current action a clear weight (0.15–0.80).
- They do not pick up how strongly flash weighs belief, or its drift with the day. Three overshoot: rule 3 on age and fatality
  (0.70–0.76), rule 2 on deaths for old people, rules 4 and 5 on deaths.
- *Caveats (example set):* 13 of the 30 examples rest on one answer, and none shows more than 3 deaths in a week. The 0 to 25 and 0
  to 5 effects are therefore the rules' own extrapolation.

**(c) Epidemic runs** (mean ± SE; seeds 0–9, arm 2 seeds 0–2; **T** = TRUNCATED, A35; E26 = runs meeting all three):

| S1 | peak reduction | final S | stretch | E24 28-day / 7-day | E26 28-day / 7-day | mean caution |
|---|---|---|---|---|---|---|
| few-shot 1 | 94.2% ± 0.8 | 0.724 | ×7.89 | +0.671 / +0.597 | PASS 10 / PASS 10 | 0.771 |
| few-shot 2 | 41.1% ± 1.2 | 0.279 | ×1.54 | +0.936 / +0.822 | PASS 10 / PASS 10 | 0.470 |
| few-shot 3 | 74.4% ± 0.7 | 0.377 | ×3.09 | +0.500 / +0.570 | PASS 10 / PASS 10 | 0.589 |
| few-shot 4 | 34.9% ± 0.9 | 0.184 | ×1.50 | +0.775 / +0.919 | PASS 10 / PASS 10 | 0.251 |
| few-shot 5 | 53.3% ± 3.1 | 0.350 | ×3.11 | +0.932 / +0.814 | PASS 10 / PASS 10 | 0.386 |
| few-shot average | 59.6% | 0.383 | ×3.43 | +0.763 / +0.744 | — | 0.493 |
| zero-shot average | 50.1% | 0.363 | ×2.77 | +0.166 / +0.315 | 1 of 5 rules passes | 0.424 |
| arm 1 | 41.2% ± 3.7 | 0.280 | ×1.51 | +0.919 / +0.713 | PASS 10 / PASS 10 | 0.728 |
| placebo (b) | 70.3% ± 0.6 | 0.344 | ×2.73 | +0.754 / +0.687 | PASS 10 / PASS 10 | 0.726 |
| arm 2 | 84.9% ± 2.4 | 0.493 | ×5.18 | +0.838 / +0.728 | PASS 3 / PASS 3 | 0.761 |

| | S2: peak reduction | S2: final S | S2: stretch | S2: E26 28-day / 7-day | S3: peak reduction | S3: final S | S3: stretch | S3: E26 28-day / 7-day |
|---|---|---|---|---|---|---|---|---|
| few-shot 1 | 98.7% | 0.991 | ×1.24 | FAIL 0 / FAIL 0 | 93.0% | 0.684 | ×7.35 | PASS 10 / PASS 10 |
| few-shot 2 | 79.1% | 0.778 | ×1.60 | PASS 10 / PASS 10 | 38.9% | 0.261 | ×1.47 | PASS 10 / PASS 10 |
| few-shot 3 | 94.5% | 0.834 | ×5.39 | FAIL 2 / FAIL 1 | 74.1% | 0.378 | ×3.12 | PASS 10 / PASS 10 |
| few-shot 4 | 48.1% | 0.381 | ×1.64 | PASS 10 / PASS 10 | 32.2% | 0.169 | ×1.44 | PASS 10 / PASS 10 |
| few-shot 5 | 72.5% | 0.565 | ×5.39 **T** (seeds 1, 7) | PASS 10 / PASS 10 | 48.6% | 0.350 | ×1.80 | PASS 10 / PASS 10 |
| few-shot average | 78.6% | 0.710 | ×3.05 (includes a **T**) | — | 57.3% | 0.368 | ×3.04 | — |
| zero-shot average | 58.1% | 0.591 | ×1.61 | 0 of 5 rules pass | 48.7% | 0.356 | ×2.79 | 2 of 5 / 1 of 5 |
| arm 1 | 69.5% | 0.665 | ×2.30 | PASS 10 / PASS 10 | 30.6% | 0.243 | ×1.31 | PASS 10 / PASS 10 |
| placebo (b) | 95.5% | 0.867 | ×4.06 **T** | FAIL 4 / FAIL 3 | 70.3% | 0.344 | ×2.73 | PASS 10 / PASS 10 |
| arm 2 | 97.9% | 0.941 | ×4.62 **T** | FAIL 1 of 3 / 1 of 3 | 86.0% | 0.503 | ×4.85 | PASS 3 / PASS 3 |

*Paired, graded as C70 (SE over seeds, the 5 rules taken as given). The full tables, every rule against arm 2, arm 1 and (b), are
in `report.log`:*

| | peak reduction, S1 / S2 / S3 | E24 28-day, S1 / S2 / S3 |
|---|---|---|
| few-shot − zero-shot average (n = 10) | +9.5 C / +20.5 C / +8.6 C points | +0.596 C / +0.234 C / +0.497 C |
| few-shot average − arm 2 (n = 3) | −26.9 C / −18.4 C / −29.4 C points | −0.081 C / −0.311 W / −0.022 N |

- **Matching arm 2's answers does not mean matching its epidemic.** Rule 1 has the smallest caution gap but overshoots: S1 peak
  reduction 94.2% against 84.9% (W), stretch ×7.89 against ×5.18 (W). It sends more people home than arm 2 does (signed
  stay-home difference +0.128 in S1).
- The single rule closest to arm 2's S1 peak reduction is a zero-shot one (rule 1, 83.1%).
- **All 5 few-shot rules pass E26 in S1 and S3; 1 of the 5 zero-shot rules does in S1, and 2 (28-day) or 1 (7-day) in S3.** As placebo
  (b) also passes (C74), this alone does not show a reaction to deaths. The profile does, for four of the five.

**(d) What the few-shot rules' code does** (read from the frozen code; each claim about an unused input checked by changing that
input alone). Chance of caution at zero deaths, from normal, at 90% normal, as in C94's table:

| Rule | How it works | Deaths | Careful at zero deaths |
|---|---|---|---|
| 1 | Three scores, divided by their sum. Lately-action +35, belief ×25 (precautions), % normal, ease, fatality ×40 (stay home). Its first scoring block is overwritten and has no effect | log of the total, ×1.2 or ×0.8 if the past week is above or below the week before | 0.263 |
| 2 | Softmax. Lately-action ±20, belief, ease (−40 for stay home), % normal. Its first block is overwritten too; age band and town size are read but never used | only multiplied by the fatality (×1,000), so large for old people and almost nil for the young | 0.043 |
| 3 | Starts from a fixed split per current action (60/30/10, 20/60/20, 10/20/70), then shifts it by thresholds: fatality above 1% or below 0.1%, % normal, ease, belief. Whole percents | almost none: only when ease is above 0.8, and through "fatality % + half the past week's deaths > 1" | 0.305 |
| 4 | Softmax. Belief ×60 / −30, ease ×40, % normal ×40 for normal. Weakest habit (+9) | log(past week + 1), ×1.2 or ×0.8 by trend | 0.131 |
| 5 | Softmax. A "danger" score, belief, ease, % normal, fatality ×5, lately-action 0.35 × (2, 0.5, −0.5) | danger = deaths per day (full at 0.5), ratio to the week before, total / 100 | 0.061 |

- No rule reacts to the day or the town size. Rules 1, 2 and 4 refer to single examples in their comments, and rule 1 works
  through several by hand (318 comment lines).

**Side check. INFORMATION ONLY, not part of the main result.** The 7 percent-format replies of the first 15 requests all pass the
A53 checks after division by exactly 100. Fingerprints: `src/arm3_rules/qwen_v2_fewshot/percent_replies/manifest.json`. The 17
percent replies among the later requests are counted, not scored.

| | S1-unseen | S2 | S3 |
|---|---|---|---|
| 7 percent replies, caution gap (range) / stay-home gap | 0.203 (0.095–0.380) / 0.145 | 0.203 (0.116–0.378) / 0.146 | 0.206 (0.089–0.392) / 0.148 |
| 5 main rules | 0.161 (0.074–0.337) / 0.106 | 0.150 (0.076–0.284) / 0.111 | 0.161 (0.072–0.339) / 0.107 |
| difference in caution gap; SE over rules | +0.043; 0.059 | +0.052; 0.050 | +0.045; 0.061 |

- **No sign that the strict check filtered out rules that follow the examples more closely:** the rejected ones match arm 2
  slightly worse, within about 1 SE over rules.

*Reading:*
- **[Fact]** In this sample, rules written after 30 examples answer more like arm 2 than rules written without them, and behave more
  alike. They still match it less well than a table of two facts, and react to deaths more than the zero-shot rules do.
- **[Fact]** With 5 rules per set, P1, P3 and P4 hold for these rules. They do not show that new few-shot rules would do better.
- [Speculation, medium] The examples teach habit best because it is visible line by line, and deaths badly because 19 of the 30
  examples show none in the past week; the weight on deaths then comes from Qwen's own ideas.
- This variant measures copying of arm 2. It says nothing about which arm is closer to the referent.

## D. Reversals and corrections

**D1 — Discretisation bug.** Setting the daily transition probability to `1 − exp(−rate)` at a
one-day step gives a mean infectious period of 6.51 d instead of 6 and **R₀ = 3.257 instead of
3.000**. Invisible in any single run; caught only by the ODE-convergence test. Gozzi's fix —
12 sub-steps per day — measured at R₀ = 3.006.

**D2 — Shape metric, reversed twice.** First reported as failing in the ABM (control 0.65,
awareness 0.97, wrong direction). Cause: it was being computed on the **death** series, which
has 8 events at N=1,000. Recomputed on incidence it works, and needs N ≥ 3,000.

**D3 — N revised 1,000 → 3,000.** N=1,000 was recommended on control-versus-behaviour
separation alone. That test establishes only that behaviour *matters*, not that it is *graded*.
C5 shows the response is a switch at N=1,000, so all four arms would face a binary input in the
one channel the referent runs through, and could not differ.

**D4 — Caching estimate withdrawn.** A "~4× saving" was quoted without calculation. The
combinatorial state space (~4.6×10⁵) is comparable to the decision count, so caching may save
little. The realised state space must be measured from arm 1's logs.

**D5 — IFR table.** Sourcing pack v3 lists the 9-band `IFR`; the 10-band `IFR_10age` is the one
that pairs with `pop_data_Nk.csv`. Values unaffected, band boundaries differ.

**D7 — The C4 shape-metric result is WITHDRAWN.** "Weitz symmetry reliable at N=3,000,
Cohen's d = 2.58" was computed on 11/30 control runs and **2/30 awareness runs**; the summary
silently dropped undefined values. The tight `0.28 ± 0.03` was two numbers. What looked like
separation was a selection effect over the runs where the metric happened to be computable.

**D8 — Root cause, and it is structural.** Two contributing factors, one fixable and one not:
- *Fixable:* the ABM seeded 1% infected at t=0 (30 agents at N=3,000), leaving no exponential
  growth phase and hence no pre-peak 10% crossing. Reducing the seed to 10 agents (0.33%) takes
  control-run definability from 12/40 to **40/40**. Adopt this regardless — the large seed was
  an unrealistic initial condition anyway.
- *Not fixable:* even with the smaller seed, the metric is defined on only ~50% of awareness
  runs (19–22/40) and has >100% relative variance where defined (26.6 ± 30.3). **The symmetry
  coefficient is referenced to a peak, and the awareness regime is defined by the absence of a
  peak.** A smooth deterministic plateau still has a well-defined maximum with monotone flanks;
  a stochastic plateau does not. Weitz could use this metric because their output is an ODE.

*Consequence:* peak-referenced shape metrics are the wrong family for this problem. Candidates
that avoid a peak landmark — final susceptible fraction, peak-to-mean ratio, time above a
threshold fraction, area concentration — are the direction to search.

**D6 — Oscillation dropped as a scenario target.** Weitz's ODE reproduces waves rising with T_H
(2, 2, 3, 3 at T_H = 7, 14, 21, 28) *under one specific prominence threshold*. The ABM does not
reproduce this under any threshold tested. ⚠️ **This claim is now known to be threshold-fragile
even at the ODE level — see D9.** The integration scheme (D1/E11) has been ruled out as the
cause (E12, disconfirmed). Root cause remains unknown.

**D9 — The wave-count metric is unsourced and threshold-fragile, even on the ODE.** Unlike
Weitz's symmetry coefficient (extracted from their Fig 1C), "count peaks with
`scipy.signal.find_peaks`" is not a method described in either source paper — it was introduced
in this project as an analytical convenience. [Fact] On the *same deterministic ODE curve*,
three reasonable, independently-chosen prominence thresholds give three different qualitative
answers: 5% of the global peak → rising 2,2,3,3 (this register's original citation); 10% of the
global peak → flat 2,2,2,2; 10% of each local peak's own height → rising 2,3,3,4. Consequence:
**no sourced, robust, quantitative definition of "number of oscillations" currently exists in
this project**, at either the ABM or the ODE level. Peak height and final susceptible fraction
remain the only metrics that have been robust throughout, and they carry no shape information.

**D10 — Test 2's δ(t) specification was wrong; corrected.** Originally specified as "raw death
count from the running simulation" — a tally of realized D-transitions (tried both lagged,
δ(t)=deaths(t−1), and same-day via a two-pass split). Measured at ~26% relative error (lagged)
and ~48% (same-day two-pass — worse, not better) against the ODE at N=100,000, 30 seeds, far
outside Test 2's 2% tolerance. Confirmed NOT a two-sided/Bernoulli artifact: a deterministic
`direct-g` version (no `q`, no per-agent draws, transmission multiplied by g(δ) directly, same
lagged δ) gave essentially the same wrong answer (0.392 vs the q-based 0.388, 5 seeds).
**Root cause:** Weitz's own model defines δ(t) = γ_H·H(t) — a continuous instantaneous rate from
the *current* H-compartment stock — not a discrete count of deaths that already happened.
Recomputing δ this way (from the running H count each sub-step, no lag) drops the deterministic
`direct-g` version's error to ~1.6% (5 seeds) — confirms the diagnosis. **Not yet closed:** even
with this fix, the actual two-sided `q` mechanism still shows a residual gap against the ODE —
see E16. Diagnostic script: `experiments/verify_meanfield_delta_bug.py`.

**D11 — D10's 5-seed `direct-g` number (~1.6%) does not hold at full scale; withdrawn.** Re-run
at N=100,000, 30/30 seeds, days=900 (C11): `direct-g` measures **4.56%**, not ~1.6%, a
statistically real gap (−7.11 SEMs), not sampling noise. [Fact] Since `direct-g` has no
per-agent stay-home draws at all — the only mechanism is `transmission_rate × g(δ) × I/N` with δ
computed exactly as the ODE defines it — this rules out the two-sided `q`/Bernoulli mechanism
*and* decision cadence as the sole cause of the residual gap (E16), because the deterministic,
mechanism-free variant fails by nearly as much as the two `q`-based variants (4.13%/5.91%).
[Speculation, low confidence — CONFIRMED, see C12] One candidate: δ_c=0.5 corresponds to a small
H-compartment stock (measured peak ~23 agents, C12), so early in an epidemic `g(δ)` is being
evaluated on small integer H counts where the ABM's discreteness diverges most from the ODE's
continuous H(t) — a Jensen's-gap-style effect (E[g(H)] ≠ g(E[H]) for nonlinear g under
population-level stochastic fluctuation in H, distinct from the sub-step time-discretisation
bias C9 already ruled out as the cause here). **C12's δ_c sweep (direct-g only, N=100,000, 30
seeds) confirms this directly: 4.56% error at δ_c=0.5 (peak H≈23) collapses to 0.10-0.80% at
δ_c=2.0/3.5/7.0 (peak H≈66-172), tracking the H-count scale, not δ_c per se.** Root cause of the
C11 residual is no longer open for `direct-g`. **Still undecided (per CLAUDE.md's working
conventions, reported not decided):** whether the two-sided `q` variants show the same collapse
at larger δ_c (not tested this round — C12 deliberately isolated `direct-g` alone), and what this
implies for Test 2's δ_c=0.5 baseline, its tolerance, or arm 1/2's operating δ_c — see E16.

**D12 — C16/C17's `direct-g` simplification is confirmed NOT a valid stand-in for CBF's real
mechanism.** [Fact, verified directly against `models/compartment_model_age_deaths.py` lines
74–147, the same repo already used for A20/C9/C13.] CBF is explicitly a **5-compartment** model
(S, S^B, E, I, R) — S^B is a genuine tracked stock, not a derived instantaneous quantity. Each of
the `daily_steps` sub-steps runs a proper **competing-hazards** split: from S, agents race between
"→E" (force of infection, full rate) and "→S^B" (adoption, `prob_S_to_SB`), drawn as one joint
binomial then split by relative hazard (source lines 114–118); from S^B, agents race between "→S"
(relaxation, `prob_SB_to_S = μ_B·(S+R)/N`) and "→E" (force of infection at the *reduced* rate
`r·β`) (lines 120–126). **Relaxation is driven by μ_B alone, essentially independent of the death
signal.** With Gozzi's own sourced μ_B=0.01/day (C13), the relaxation half-life is
`ln(2)/0.01≈69 days` — far slower than the disease's own timescale (latent+infectious≈8 days,
T_H=14 days). Cautious agents stay cautious long after deaths subside: genuine memory/hysteresis
that an instantaneous, memoryless multiplier `g(D)` structurally cannot reproduce. `direct-g` was
a fair match for **Weitz's** mechanism (whose own published ODE literally *is* a direct
multiplicative modulation, no separate compartment) — that does not carry over to CBF, which has
a real two-compartment structure Weitz's does not.

**What the correct version needs (not built):** an explicit S^B stock evolved sub-step-by-sub-step
alongside S/E/I/H/R/D, with `prob_S_to_SB(t) = β_B·(1−exp(−γ_beh·D(t)))` (adoption, driven by
whatever death signal — 28-day mean per C17, or otherwise) and `prob_SB_to_S(t) = μ_B·(S(t)+R(t))/N`
(relaxation, driven by a roughly constant rate, *not* the death signal), with competing-hazards
transitions at each sub-step exactly as Gozzi's code implements them.

**Consequence for C16/C17: those results remain valid AS TESTS OF THE SIMPLIFIED `direct-g`
FORMULA (methodologically consistent with C12's isolation approach), but they do NOT establish
whether the REAL two-compartment CBF mechanism is safe at N=10,000/30,000 (let alone N=3,000).**
S^B is itself a new stock subject to its own small-N discreteness questions (C12's own finding
applied to a different compartment), and the adoption/relaxation timescale mismatch could produce
dynamics (e.g. hysteresis across epidemic waves) a memoryless multiplier cannot exhibit in either
direction — untested, either way. **The requested C17-style test at N=3,000 was deliberately NOT
run this round**, since it would have rested on the same unconfirmed premise. Reported, not
fixed — building the real S/S^B mechanism is a modelling/implementation decision for the planning
chat, not made here.

**D13 — N=3,000 reaffirmed; C13's motivating concern for possibly needing a larger N is
resolved.** C13 raised the possibility that N=3,000 might be structurally too small for arm 1's
own count-based trigger to escape a small-count bias regime, independent of the specific rule or
parameter — potentially requiring a larger operating N to make arm 1 viable at all. C18-C20
answer this: the real CBF mechanism's ~4-6% gap against its mean-field reference is present at
N=3,000, 10,000, AND 30,000 alike (C18/C19) and does not shrink with N, so a larger N would not
have removed it — the effect C13 worried about (small S^B/H-type counts) is confirmed absent at
every N tested (C20), and the gap that does exist is N-independent. **A7 (N=3,000) is
reaffirmed, not revised** — there is no reason to trade N=3,000's original justification (C5's
response-gradation requirement, D3) for a larger, more expensive population; doing so buys
nothing against the one concern that motivated considering it.

**D14 — Data-correctness note: the symmetry-coefficient ODE values 0.48 (control) / 0.10
(awareness) are unverified; do not cite them.** These values, quoted in `Sourcing_Pack_v3.md`
(Referent metric section), `Scenario_Spec.md` §6 and earlier in this register, **could not be
reproduced by any code in this repo or by Weitz's own method** (C29). Fresh K1 values (Weitz
model B, k=2, Nδ_c=50, T_H=14, 600 days; C29) replace them:

| symmetry coefficient | incidence ctrl / beh | deaths ctrl / beh |
|---|---|---|
| `experiments/metrics.py` `sym_pt` (SA) | 0.841 / 0.432 | 0.264 / 0.171 |
| Weitz R-LOESS method, Python approximation (SB) | 1.321 / 0.147 | 1.443 / 0.170 |

SB approximates Weitz's R `loess` (R is not installed): a direct tricube local-quadratic fit, not
R's default interpolation surface, on a 0.1-day grid instead of 0.01. **Correction to a statement
made while planning C29:** "Weitz-LOESS is undefined on control incidence" was measured on
`metrics.py`'s own ODE (initial I=10⁻⁶, instantaneous rate rather than daily-integrated
incidence). On K1 as specified it is defined (1.321). That is itself evidence of how sensitive
this metric is to inputs that should be immaterial.

**D15 — Check 2(b)'s stated reference was not equivalent; corrected before running (C31).
ACCEPTED (planning chat, Max, 10 Oct 2026).** The
check as first specified said "a fixed 50% of susceptibles forced to stay home = ODE with β×0.5".
[Fact, computed from the ODE] Both start with the same growth rate (R_eff = 1.5), but they are
different systems: with β×0.5 every susceptible is exposed at half the rate; with 50% held home,
the exposed half meets the full rate and is depleted twice as fast per infection. Final S: β×0.5
0.41708; 50% home 0.70840. The final-size equation for the exposed half is the same as for β×0.5
(s = exp(−1.5(1 − s))), so the exposed half ends at 0.417 of its size and total S = 0.5 + 0.5 ×
0.417. Fourth instance of the CLAUDE.md "simplified stand-in" pattern, caught here before a run.
Also: in (c) R_eff = 1.0 exactly, so the ODE final S depends on the initial condition (0.99989 at
I(0)=10⁻⁶, 0.99062 at I(0)=10/N); the ABM's I(0)=10/N is used.

**D16 — Data correction: the combinatorial state-space figure is ~5.2 × 10⁵, not ~4.6 × 10⁵.**
Design_Spec §5's product of its own bin counts is 10 × 3 × 3 × 3 × 8 × 6 × 10 × 4 = 518,400
(computed). The "about 4.6 × 10⁵" printed there, and quoted in D4, was wrong. Corrected in
Design_Spec §5. Nothing depended on it: D4's conclusion (the space is comparable to the
~5.4 × 10⁵ decision count, so caching may save little) holds either way, and the realised
state count is measured separately (C15, E3).

**D17 — A24 reversed (A71): the 28-day signal and N = 3,000 are replaced for all further work.**
Before: N = 3,000 (A7, reaffirmed A30) and the 28-day rolling mean of reported deaths (A8,
reaffirmed A24). After: N = 15,000 and the 7-day rolling mean (A71; Max, 26 Nov 2026; evidence
C51, C52, C54). C7's objection to the 7-day window was measured at N ≤ 3,000. Every result
recorded under the earlier settings stands as measured; it is not re-labelled.

**D18 — The A62 checks become a reported diagnostic for v2, not a freeze gate (C63; Max, 27 Nov
2026).** Before: C59 froze v2 only if A62's checks (i)–(iv) all passed. After: on the final 3a
verdict (C63's 20 fresh repeats) check (iii) failed — qwen3.8-flash shows no rising-vs-falling
difference at the same past-week total — and v2 was frozen anyway. A66 closed rewording, so there
is no alternative wording to select; the checks are reported for v2, not used to gate it. The C62
3-repeat verdict ((ii) failed at D125) was superseded by C63's re-score, which was decided after
seeing that result.

## E. Open items

| # | Item | Blocks |
|---|---|---|
| E1 | Arm-2 budget at N=3,000 — 1.62M calls at p=0.3, 810k weekly, 540k weekly with 2 scenarios. ⚠️ These counts assume all 3,000 agents decide every day; since A38/A42 only never-ill agents decide (and with E19 none after E+I = 0), they are upper bounds and need recounting | arm 2 |
| E2 | Re-decision cadence sweep, p ∈ {0.1, 0.3, 1}/day. **Updated by A41:** run with **arm 3** once built, NOT in arm 1 and NOT with a stand-in rule (arm 1 keeps CBF's continuous rates and has no cadence) | E1 |
| E3 | Realised state count from arm 1 logs. **First read with a stand-in rule (C15, not real CBF): 3,040-3,364 distinct states out of millions of decisions (ratio ~0.0002-0.0006, ~1,768-5,869x compression) at N=10,000/30,000** — one seed, hand-picked bins, not yet with the real CBF rule or at N=3,000. **The option to build caching exists and looks promising on this first read, but whether to build it is Max's call, not a Claude Code decision — noted here, not acted on** | caching decision (Max's) |
| E4 | Re-measure C3 scenario separation with CBF at N=3,000 | scenario spec |
| E5 | **ANSWERED — yes.** See C7. N=3,000 + 28-day window adopted | closed |
| E11 | `experiments/abm.py` uses a single daily step with raw-rate transitions, contradicting A20 | correctness of the delay kernel |
| E12 | **DISCONFIRMED** — see D9/G3. Switching to 12 sub-steps did not change the T_H → wave-count direction under either definition | closed as a candidate cause; D6 itself remains open |
| E13 | **RESOLVED → A47** (`deaths_28day_mean_7d_ago`, 7-day horizon, unsourced) | closed |
| E14 | Find a sourced, robust way to quantify "number of oscillations" — or drop oscillation as a target signature entirely and rely solely on peak-height reduction / final-S shift from control (both robust throughout) | shape metric, stated project contribution |
| E15 | **RESOLVED — see C9/A20-rev.** Bias confirmed (not a bug); 48 substeps adopted | closed |
| E16 | **Root cause of the C11 residual identified for `direct-g` (C12): small H-compartment stock at δ_c=0.5 (peak H≈23 agents) produces a Jensen's-gap-style bias that vanishes at larger δ_c (0.10-0.80% error at δ_c=2.0/3.5/7.0, vs 4.56% at 0.5).** Not yet resolved for the actual `q`-based variants: continuous-q (4.13%) and daily-q (5.91%) at δ_c=0.5 have NOT been re-swept across δ_c (C12 deliberately isolated `direct-g` only, one variable at a time) — it is not yet confirmed the same collapse happens once per-agent stochastic draws are added back in. Open questions for the planning chat: (a) does the `q`-mechanism residual also collapse at larger δ_c, or does the Bernoulli draw add its own scale-dependent bias on top; (b) Test 2's actual δ_c=0.5 comes from rescaling Weitz's N·δ_c=50 down to N=100,000 — if small-N/small-δ_c is intrinsically biased, does that indict the rescaling approach itself, or only this validation test's choice of N; (c) what cadence to adopt for arm 1 given neither has been shown to close the gap at the production δ_c; (d) whether Test 2's stated 2% tolerance is still the right gate; (e) **C13's higher-priority finding: at N=3,000 (arm 1's actual population, not Test 2's N=100,000), the raw counts behind EITHER Weitz's H-stock or CBF's own γ_beh/daily-deaths trigger are already at or below the "broken" scale even with behaviour off — this may not be a δ_c/γ_beh tuning problem at all, but an N=3,000 problem that affects arm 1 directly, not just this validation test** | Test 2 closure; E2; arm 1 cadence choice; **arm 1 viability at N=3,000 (C13); N=30,000 tested for the real CBF mechanism and found NOT safe except at weak-behaviour settings when using Gozzi's literal yesterday-count signal (C16) — but IS statistically clean at both N=10,000 and N=30,000 (gap <2 SEMs) once the project's own actual 28-day-mean signal is used instead, at Gozzi's own unmodified γ_beh (C17). N=3,000 itself still untested under C17's configuration. **D12: C16/C17 both used a `direct-g` simplification now confirmed NOT a valid stand-in for CBF's real 5-compartment, memory-laden mechanism — their results stand only as tests of that simplified formula, not of arm 1's actual planned dynamics; the N=3,000 test was withheld pending this** |
| E6 | **CLOSED → A66** (pilot C34–C37; template frozen as v1). Prompt wording and anchoring scheme; pilot before full arm-2 run. **Pilot plan (planning chat, Oct 2026):** about 10 sample situations — before the epidemic, rising, peak, falling; young and old — run BEFORE the prompt is frozen. **Pass criteria — APPROVED (A62):** (i) more caution at peak deaths than before the epidemic; (ii) older or more vulnerable agents are at least as cautious, all else equal; (iii) at the same death level, rising deaths give at least as much caution as falling; (iv) valid output every time. **The pilot is never judged on epidemic outcomes** (flattening, stretch). Draft template: `prompts/DRAFT_arm2_arm3.md` (not frozen) | arm 2; arm 3 (A49) |
| E7 | Persona layer — may be redundant given the sourced population construction | diversity metric |
| E8 | Gozzi SI prior ranges for β_B, μ_B, γ_beh (per-city posteriors, no canonical value) — confirmed directly against source (C13): no calibrated value exists anywhere in the repo, only the authors' own uncalibrated demo default (β_B=0.5, μ_B=0.01, r=0.5, γ_beh=1). C13 additionally finds this demo value implies a sub-single-digit death-count trigger even at the authors' own Madrid scale, before any rescaling | arm 1 calibration; Test 2 (E16) |
| E9 | Whether the ABM/ODE oscillation discrepancy (D6) indicates a simulator defect | milestone 2 |
| E10 | Contamination experiment: named vs unnamed disease, decision-level agreement | arm 2 writeup |
| E17 | **BUILT, TESTED, AND CLOSED — see C18/C19/C20.** `src/model.py`'s `run_cbf_behaviour` implements the real S/S^B two-compartment mechanism (adoption + relaxation, competing hazards). The ~4-6% relative-error gap against a sanity-checked DDE reference (N=3,000/10,000/30,000, 30 then 90 seeds) is confirmed real, N-independent, not a small-S^B-count artifact, and not a coding bug — adopted as a documented, accepted limitation (C20) rather than pursued further | closed |
| E19 | **ADOPTED → A55** (arm 2 stops LLM calls once E + I = 0) | closed |
| E20 | **RESOLVED → A42** (recovered agents do not decide; act normal). Consequence A43 (own_health dropped from the main-design vector) | closed |
| E21 | **CLOSED → A68 (supervisor, 16 Oct 2026: ill agents do not decide; no extension). C41 T2 is the only measurement made.** Original text: **Planned measured extension (A45), a reported result, not a side note:** once arm 3 exists, run it with and without ill agents deciding. **Variant A:** ill agents may decide; if an ill agent stays home, it neither catches nor SPREADS (two-sided, as A23), so staying home then stops transmission from that agent. Report the difference (variant A − main design, paired seeds) in stretch factor, peak reduction and final S. Needs own_health back in the vector (A43). Code-change estimate in C31's report. Open for variant A, to decide before building it: whether a newly ill agent keeps its last action or starts normal until re-asked (at p = 0.3/day that is ~3.3 days of a 6-day infectious period), and whether precautions reduce an ill agent's infectiousness | arm 3; the stated contribution |
| E22 | **RESOLVED → A48** (CBF's exact value; wording "About X% of people in your town are going about their lives normally."; undercounts) | closed |
| E23 | **Open: plateau reachability under stay home is shown by arithmetic only, not yet by a run.** With stay home ×0 on own susceptibility, effective R = R₀ × (share of susceptibles not at home) when the rest act normal, so at R₀ = 3 holding R ≤ 1 needs a stay-home share > 2/3 (A37's reason). No run has yet shown an epidemic plateau produced this way. C31 Check 2(b) tested a FIXED 50% at home (below 2/3), not a plateau | the Weitz signature being reachable at all in S1/S3 |
| E24 | **PROPOSED, report-only measure, for supervisor approval: "death responsiveness".** (a) Per run: the correlation over time between the population's mean caution among deciding agents and `deaths_28day_mean`, over the days while E + I > 0. (b) For any rule (arm 1, each arm-3 rule, arm 2 via its pilot answers): its caution curve across 4-week deaths 0 / 3 / 12 / 50 / 100 for the young (band 2) and old (band 8) pilot agents, on C37's situations. Caution = 1 − P(normal). **Open points filled (Max, 10 Oct 2026, before any arm-3 run):** Spearman rank correlation; caution = the REALISED share of deciding agents (never-ill and alive: S or E) whose action is stay_home or precautions; lag 0; days while E + I > 0; for arm 1, the share in S^B among the same agents (S^B / (S + E); CBF has no cautious E state, so arm 1's E agents never count as cautious, whereas arm 3's E agents count by their realised action — recorded asymmetry). *Implementation (C39):* per run, day t pairs `deaths_28day_mean` at the start of day t (the world's awareness signal) with the caution share at the end of day t, over the days t whose end-of-day E + I > 0; undefined if either series is constant on those days (count reported). Not a pass mark; not used to select or discard anything | [Proposal, planning chat (Max), 10 Oct 2026] Motivation: C35–C37 |
| E25 | **RESOLVED → A71 (N = 15,000 with a 7-day signal, not 30,000; Max, 26 Nov 2026).** Original text: **Open, for the supervisor meeting (NOT decided): candidate switch of the main town size from N = 3,000 to N = 30,000.** Reason: a Weitz-style plateau is reachable in the shared world at N = 30,000 (C43: Step B stretch ×19.5, 9/10 runs active at day 600, about 2.7 people in H in the main phase) but not at N = 3,000 (C42: ×1.83, 0/30 active; about one hospitalised person switches q between ≈ 0 and ≈ 0.96). **If adopted:** rerun Steps 1–3 and arm 3 at N = 30,000; re-measure the run-to-run spread under arm 1 to set the seed count; consider re-testing the 7-day window (A47, `deaths_28day_mean_7d_ago`). N = 3,000 is currently settled by C5/C7 (measured floor) and D13. *Cost (C44):* arm 2 at N = 30,000 is $718–$1,371 for 10 runs × 3 scenarios (about $4,500 if arm 2 plateaus), against a budget of about $100 (A67). Cheaper routes to a plateau: C45 | N (C5/C7, D13); seed count; arm-2 call budget (C32, C44); every result C26–C41 |
| E26 | **PROPOSED (for supervisor point 6; NOT adopted): the "real plateau" check.** A flattened result counts as behaviour-driven only if ALL hold: **(i)** death responsiveness (E24, exactly as implemented in C39) ≥ 0.3; **(ii)** the cautious share among deciding agents varies over time: SD (ddof = 1) of the daily caution share (E24's realised share; arm 1: S^B / (S + E)) over the days with end-of-day E + I > 0 ≥ 0.05; **(iii)** the disease really spread: attack size = 1 − S at day 600 (includes the 10 initial cases) ≥ 0.10. **All three thresholds are UNSOURCED** (planning chat's proposal, 16 Oct 2026). *Operationalisation (Claude Code, fixed before computing):* criteria are applied per run; an undefined death responsiveness (either series constant on the active days, E24) fails (i) for that run, and an undefined SD (< 2 active days) fails (ii). **Config verdict: PASS if more than half of its runs meet all three**; config means (DR over defined runs, n reported) are shown alongside. *Validation on known cases:* should PASS — Weitz's rule at N = 30,000 (C43 step B, 10 runs; rerun with the caution series logged, incidence checked bit-identical to the stored runs); should FAIL — everyone careful from day 0 (C31 ceiling: (a) S1 and (c) S2 all precautions, 30 runs each; rerun, final S checked against C31) and arm-3 rule 2 (C39; S1, S2, S3). Information only: arm 1 (C30, via C39's shared-world rerun) and rules 1, 3, 4, 5 (C39), in S1–S3; and every C45 case. **If a known case lands on the wrong side it is reported and the thresholds are NOT adjusted.** *Predictions (Claude Code), [Speculation]:* ceiling FAILs (ii) with SD exactly 0 and DR undefined on every run (high); rule 2 FAILs (iii) in all three scenarios (high; C39 attack ≈ 0.01–0.02); C43 N = 30,000 meets (ii) and (iii) (high) but (i) is uncertain (~50%) — its rule follows H (zero lag), while E24 correlates against the 28-day mean of reported deaths, which lags H by weeks, and on a plateau both move slowly; arm 1 PASSes in S1–S3 (medium); rules 1 and 3 PASS (medium-high); rules 4 and 5 FAIL in S1 and S3 on (i) (medium; C39 DR 0.26 / 0.17 and −0.01 / −0.05). **Validation result (C46): the should-PASS case (C43, N = 30,000) FAILs on (i) (DR +0.187); all should-FAIL cases FAIL. Thresholds not adjusted; open for the planning chat.** **Criterion (i) REVISED after that failure (C50, planning chat, 16 Oct 2026; still PROPOSED): maximum Spearman correlation over lags −42…+42 days, best lag reported; (ii), (iii) and thresholds unchanged. Under it every known case is on its expected side (C50).** **Planning chat (Max), 16 Oct 2026: criteria (i)–(iii) are kept as revised in C50. E26 is a NECESSARY check only: it rejects constant caution (ii) and plain suppression (iii), but it cannot show that a flattened curve is CAUSED by reacting (C50: step-C cases that do not flatten pass it; rules 4 and 5 meet the revised (i)). Still PROPOSED, for supervisor approval** | supervisor point 6; the claim "behaviour produced the plateau" |
| E27 | **Open: get on file the Alibaba confirmation the key owner reports** (A77) — that using the lab's Token Plan key for automated pilot scripts was checked with Alibaba's team, given the published Token Plan terms quoted in A72's flag. No written confirmation is held in the repo yet | record-keeping for A72/A77; not a blocker for the pilot (A77) |
| E18 | **CLOSED — see C20.** The ~4-6% gap between the real CBF mechanism and its mean-field DDE reference is accepted as a documented, N-independent limitation of the ABM-vs-mean-field comparison, not chased further with more seeds, more N, or mechanism audits. (Whether it is mechanistically the same phenomenon as E16's separate Weitz-mechanism residual remains an open curiosity, not pursued — E16 itself stays open, it concerns Test 2/Weitz's own rule, not arm 1's CBF) | closed |

## F. Known limitations of everything measured above

- All ABM results are **well-mixed**; no clustered network has been tested.
- Seed counts are 8–30 depending on the run; none are large.
- C3 used the Weitz reference rule, not CBF.
- The 7-day awareness window was not re-tested under the real CBF mechanism. N=3,000 was
  originally justified with it (C5/C7); A30 re-checks N only with the 28-day window.
- E9 remains unresolved: the ABM does not reproduce the ODE's T_H → oscillation relationship,
  and it is not yet known whether this is a metric problem or a simulator defect.
- **Ill agents' isolation is omitted from the main design (A38/A45).** It is probably the most
  important real-world protective behaviour, so the main design likely UNDERSTATES how much
  behaviour can flatten an epidemic. The two source models omit it too: Gozzi's CBF acts on
  healthy (susceptible) agents only, and Weitz's model is population-level with no individuals.
  E21 measures the size of the omission for arm 3.
- **The arm-2 template says "1 people"** whenever a rendered death count is 1 (in "{n} people in your town died of it" and the cumulative sentence). Present since v1 and kept in v2 (A74; Max, 27 Nov 2026: no rewording). It occurs in the pilot prompts (e.g. C59 repeat-pilot early0, rising1).

---

## G. Build-phase state

Repo `fyp-abm` (GitHub). Layout: `docs/` · `src/` · `tests/` · `experiments/` · `results/` ·
`CLAUDE.md` · `requirements.txt` · `.gitignore`.

| Item | State |
|---|---|
| Verification Test 1 — ODE convergence | ✅ **CLOSED.** `tests/test_ode_convergence.py`, repointed to `src/model.py` (G2 resolved), 30/30 seeds, N=100,000, behaviour off, 1% relative tolerance (G1 resolved). Measured: mean final S=0.05926 vs ODE 0.05952, 0.431% relative error. See C10 |
| Verification Test 2 — mean-field recovery | ❌ **BLOCKED, not passing.** δ fix (D10) now applied in `src/model.py`'s `run_weitz_behaviour` (continuous, per-sub-step, zero-lag) and re-tested at full N=100,000/30 seeds (C11): 4.13% relative error for the actual (continuous-q) implementation, still outside the file's stated 2% tolerance. The deterministic sanity variant also fails at this scale (4.56%, D11) — the residual is not fully explained by cadence or the two-sided mechanism. Root cause of the remaining ~4-6% gap is open (E16) |
| Verification Test 3 — renderer totality | ❌ cannot exist — no `Perception` dataclass or renderer yet |
| `src/` | `model.py` — SEIR+H disease dynamics, behaviour off (`run`, Test 1); Weitz's own behaviour rule for simulator validation (`run_weitz_behaviour`, Test 2, A4/A19/A23); and arm 1's real CBF mechanism (`run_cbf_behaviour`, S/S^B compartments with competing hazards, C18/E17), now with per-agent heterogeneity in `r` via `cbf_r_from_response_efficacy` (C21). `perception.py` — the `Perception` dataclass (shape only, no renderer/computation yet). `population.py` — quota-drawn `Population` construction at N=3,000, `build_population` (age_band/vulnerability sourced and derived; occupation_flex/response_efficacy configurable free Beta draws) |
| `experiments/abm.py` | validated pilot; **contradicts A20** — single daily step with raw-rate transitions rather than 12 sub-steps. Untouched throughout the `src/model.py` build |
| `experiments/metrics.py` | shape-metric exploration; computes the symmetry coefficient, which D7/D8 show is unreliable. Do not build on it |
| `experiments/verify_substep_bias.py`, `verify_substep_scheme.py`, `verify_meanfield_delta_bug.py` | diagnostic scripts kept alongside the pilot, not part of `src/` — back C9, D9/G3, and D10 respectively |

**G1 — Tolerance note. RESOLVED.** Test 1 used 2% relative tolerance against CLAUDE.md's stated
"three decimals" while it guarded the pilot. Tightened to 1% when repointed to `src/model.py`
(C10) — measured at 0.431% relative error, comfortably inside it.

**G2 — Test 1 currently guards a pilot script, not the model. RESOLVED.** Repointed to
`src/model.py` (C10); the suite now validates the code that is actually run.

**G3 — [DISCONFIRMED, measured].** Switching to 12 sub-steps/day (A20's mandated scheme) did
not change the T_H → wave-count direction under either counting convention tested (prominence
relative to the run's global peak, or to each local peak's own height). Wave counts stayed
flat/noisy (~1.0–2.2) across T_H ∈ {7,14,21,28} under both the old and new integration schemes,
20/20 seeds, N=3,000. The wrong dwell-time distribution (D1/E11) is ruled out as the explanation
for D6. A20 still stands on its own merits — it matches Gozzi's published implementation and
gives the correct dwell-time distribution shape — independent of whether it explains D6. See D9
for why D6's own ODE reference is now in question too.
