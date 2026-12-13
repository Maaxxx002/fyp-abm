# CLAUDE.md — FYP CCDS26-0406

Read `docs/` before writing any code. `docs/Decision_Register.md` is authoritative; if
anything here conflicts with it, the register wins and this file should be corrected.

## What this project is

NTU Final Year Project comparing three ways of encoding agent decision-making in an epidemic
ABM, measured against an external referent that sits outside all three arms (arm 4 dropped,
register A83).

- **Arm 1** — rule-based (Gozzi's CBF)
- **Arm 2** — an LLM makes each decision
- **Arm 3** — an LLM writes the decision function once, with no simulation data
- ~~**Arm 4** — a model distilled from arm 2's logs~~ — **dropped** by Max on 2 Dec 2026 (register A83)
- **Referent** — Weitz et al. 2020 signature: awareness-driven behaviour shifts epidemics away
  from a single peak. Not an arm. Measured as the shift *relative to a no-behaviour control*.

**The single most important structural rule: the arms differ only in the decision function.**
Same population, same seeds, same perception vector, same scenarios. Any change that gives one
arm information another lacks breaks the entire comparison.

**One shared world (register A37–A45, `src/shared_world.py`).** Every arm acts in the same world
with three actions — stay home / precautions / normal — that change only the agent's own
susceptibility (×0 / ×r / ×1). Only never-ill agents decide: currently-ill (A38) and recovered
(A42) agents act normal in every arm. Arm 1 is CBF unchanged (S → normal, S^B → precautions,
never stay home) and is bit-identical to `run_cbf_behaviour` (C31).

## Hard constraints — do not drift from these

1. **Never invent a parameter value.** Every constant traces to `docs/Sourcing_Pack_v3.md`.
   If a value is needed that isn't there, stop and say so rather than picking a plausible number.
2. **All three arms read the same `Perception` dataclass.** Arm 2 reads a deterministic text
   rendering of it. The renderer is total — every field appears exactly once, covered by a test.
3. **Ablation = removing a field from the dataclass**, which must propagate to rule and prompt
   together. Never implement ablation separately in two places.
4. **The disease is never named in the arm-2 prompt.** Arm 1's rule has no disease identity;
   naming it in arm 2 is an input asymmetry, not a decision-function difference.
5. **Agents never read their own latent compartment.** The observation model `own_health` is
   `never_ill` / `currently_ill` / `recovered`; E collapses into `never_ill` deliberately. In
   the main design only `never_ill` agents decide, so `own_health` is not a Perception field
   (A43); it returns if ill agents are allowed to decide (variant A, E21).
6. **The population is drawn once by quota and frozen.** Identical agents across every arm,
   scenario and seed.

## Settled numbers

| | Value | Source |
|---|---|---|
| N | **15,000** for all further work (was 3,000) | register A71, D17 (evidence C51, C52, C54) |
| Run length | 600 days | |
| Initial infected | 10 agents | register D8 — larger seeds destroy the growth phase |
| Integration | **48 sub-steps/day**, `1 − exp(−rate·dt)` | measured convergence, register C9 (Gozzi's own default of 12 is insufficient for this model's extra H-compartment chain) |
| R₀ / latent / infectious | 3.0 / 2 d / 6 d | Weitz Table 1 |
| f_D | **per-agent** `IFR_10age[age_band]` (mean 0.009721 in the N = 15,000 population; 0.009718 in the N = 3,000 one); 0.01 flat only in the DDE/aggregate reference for flat-f_D checks | Gozzi; register A26 |
| T_H | 14 d default | Weitz Fig 6 |
| Awareness signal | **7-day rolling mean** of reported deaths for all further work (was 28-day, A24 reverted); Gozzi's one-day signal rejected | register A71, D17 |
| Detection rate | 0.7, **plain multiplier** on realised deaths, no integer truncation (deviation from Gozzi's code) | Gozzi; register A25 |
| Death delay Δ | **not added** — the H compartment (T_H) already supplies the infection-to-death delay | register A25 |
| Age structure | New York `pop_data_Nk.csv`, 10 bands | Gozzi repo |
| Population-weighted IFR | 0.9718% (vs Weitz's 1.000%) | computed |
| Scenarios | S1 R₀=3/T_H=14 · S2 R₀=2 · S3 T_H=28 | `docs/Scenario_Spec.md` |
| Actions | normal ×1 / precautions ×r=0.5 / stay home ×0, own susceptibility only | register A37, A39, A29 |
| Who decides | never-ill agents only (not ill, not recovered, not H/D) | register A38, A42 |
| Re-decision cadence | p = 0.3/day, arms 2–3, **provisional and UNSOURCED**; arm 1 continuous | register A41 |
| `social_norm` | (S_normal + R)/N, CBF's exact term; wording "About X% of people in your town are going about their lives normally." | register A44, A48 |
| LLM (arms 2, 3) | `qwen3.8-flash`, lab's Qwen account (Token Plan key, pilot only, A76/A77); every request sends temperature 0.7, top_p 0.8, presence_penalty 1.5 and `extra_body={"enable_thinking": False, "top_k": 20}`; pay-as-you-go $0.15 / $0.47 per M input / output tokens (C57). Replaces Claude Haiku 5.5 (A63) | register A72, A79 |
| Arm-2 answer reuse | stored answers keyed by (scenario, N, seed, SHA-256 of the exact prompt, answer index); never shared between runs, so reuse is only among agents asked the same day in the same run; call estimates use C53 column (b) | register A78, A80, A81 |
| Prompt | v1 frozen (`prompts/frozen_v1/`, 28-day wording); **v2 frozen 27 Nov 2026** (`prompts/frozen_v2/`, 7-day wording); A62 checks are a reported diagnostic for v2, not a gate | register A66, A74, C63, D18 |
| Arm-3 rules (Qwen) | 5 rules from the frozen v2 instruction, `src/arm3_rules/qwen_v2/` (Haiku rules in `v1/` untouched) | register C62 |
| Arm-2 answer reuse factor | m = 3 answers per prompt (A78 on the repeat pilot) | register C62, A78, A81 |

⚠️ **Symbol collision.** Gozzi's `mu` = 1/infectious period, `eps` = 1/latent period. Weitz's
`μ` = 1/latent, `γ` = 1/infectious. Same letters, opposite meanings. Use explicit names
(`latent_period_days`, `infectious_period_days`) and never the bare Greek letters.

## Verification tests — write these before the model

**Test 1 — ODE convergence.** Behaviour off, well-mixed, N ≥ 100,000. Final susceptible
fraction must match the Weitz ODE to three decimals (0.0594 at R₀ = 3). This test caught a
discretisation bug that inflated R₀ to 3.257 and was invisible in single runs.

**Test 2 — mean-field recovery** (Weitz-rule simulator validation only; two-sided stay home per
A23 — in the arms' shared world stay home is one-sided in effect, A39). With a per-agent
stay-home probability *q* and transmission requiring both parties out, the population
multiplier is `(1−q)²`. To recover Weitz's
`1/(1+(δ/δ_c)^k)`, use `q = 1 − (1 + (δ/δ_c)^k)^(−1/2)`. Verify against the ODE at large N.

**Test 3 — renderer totality.** Every `Perception` field appears in the rendered prompt exactly
once. Fails if a field is added to the dataclass and not to the renderer.

## Known unsolved problem

*Superseded by register A33 (frozen shape-metric list: primary M3, duration T10–90; secondary M1, wave
count; safety net peak I and final S). The paragraph is kept for history.* **There is no working shape metric.** The referent is a curve shape, and every peak-referenced
metric tried so far fails on stochastic output — Weitz's symmetry coefficient is undefined on
roughly half of awareness runs, because it is measured relative to a peak and the awareness
regime is defined by the absence of one. Peak height and final susceptible fraction are robust
and are the current gate. Finding a non-peak-referenced shape metric is open work; see register
D2, D7, D8.

Do not build analysis code that assumes the symmetry coefficient works.

**`experiments/abm.py` contradicts A20.** It uses a single daily step with raw-rate transitions,
not 12 sub-steps. It passes Test 1 because `p = rate` gives the correct mean dwell time, but the
distribution is geometric rather than exponential. Treat it as a pilot, not as the reference for
the integration scheme. Register E11/G3.

**Update:** switching integration schemes (12, then 24, then 48 sub-steps) did NOT close the
oscillation discrepancy (D6) — that hypothesis is disconfirmed (register G3). Separately, D9
shows the wave-count metric itself is unsourced and threshold-fragile even on the ODE. There was
then no working shape metric of any kind (*superseded by A33*). Do not attempt to fix D6 by further
integration-scheme changes; the cause is unknown.

**Resolved:** the substep count is now 48, not Gozzi's default of 12 (register C9). Measured
convergence: 12 substeps carries a 2.44% relative-error bias at N=100,000 (statistically real,
7.92 SEM from zero across 30 seeds), 24 gives 1.58%, 48 gives 0.05% — indistinguishable from
zero. Use 48 sub-steps in `src/`, and Test 1's 1% tolerance (G1) is now honestly achievable.

## Working conventions

- **If a question is a design or strategic choice (which metric to use, which parameter to
  change, whether a finding changes the plan) rather than an implementation detail, stop and
  report it back rather than deciding it inline.** This project is deliberately split: Claude
  Code implements and measures; the planning chat interprets and decides. Numeric results,
  test outcomes and code go back to the planning chat before being treated as settled.
- Label claims **[Fact]** / **[Speculation, confidence]** / **[Suggestion]**. Do not present
  speculation as fact.
- **Verify empirically before asserting.** Run the code, print the number. An uncalculated
  estimate is worse than no estimate — one was quoted in this project and had to be withdrawn.
- **Report the denominator.** When summarising across seeds, always print how many runs the
  statistic is defined on. A metric silently undefined on 28 of 30 runs once produced a
  headline result that was wrong.
- Own errors plainly and correct the register.
- Prefer small commits. Run the verification tests before claiming anything works.
- **Always run the project's Python 3.14 explicitly** (`py -3.14 ...`). `python` on PATH may
  resolve to another interpreter without numpy.
- **Credit rule:** before any call that spends API credits, print the planned number of calls
  and a rough cost, then proceed only within what Max has approved for that step.
- The Qwen key lives in `C:\Users\Admin\Documents\QWENAPI\.env` (`DASHSCOPE_API_KEY`,
  `QWEN_BASE_URL`). Read it at run time only; never print, log, copy or commit it.
  On another PC, set `QWEN_ENV_FILE` to the full path of the key file to override that path (used on Max's PC).
- **Pass marks (register A28/A31), fixed for every config:**
  (a) lower peak I and higher final S than the config's own no-behaviour control, each by
  > 2 SEM of the paired (same-seed) difference. (b) vs the DDE reference: the 30-seed run is
  a screen only. ≤ 6% relative error at 30 seeds → PASS. > 6% at 30 seeds → re-run at 90
  seeds, and the 90-seed result is the verdict: FAIL if relative error > 6% AND gap > 2 SEM,
  otherwise PASS. (A31 supersedes A27's INCONCLUSIVE rule.)
- **Before testing a simplified stand-in for a published mechanism (a formula, a scalar
  multiplier, a single-compartment approximation), confirm directly from source that the
  simplification is actually equivalent to the real mechanism — not just plausible.** This
  project has hit this exact failure three times (δ(t) definition, the CBF lag, and direct-g
  vs the real S/S^B structure).

## Repo layout

```
docs/          the four spec documents — read first, treat as authoritative
src/           model, arms, perception, rendering
tests/         verification tests 1-3 plus unit tests
experiments/   sweep scripts; outputs to results/
results/       generated, git-ignored
```
