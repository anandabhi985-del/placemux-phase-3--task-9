# PlaceMux Experimentation Pre-Registration & Decision Protocol

## 1. Core Operating Principles
The purpose of this protocol is to eliminate bias, p-hacking, and early-stopping mistakes across PlaceMux product experiments.

---

## 2. Mandatory Pre-Registration Checklist
Before any feature flag or variant allocation is activated in production, the testing team must document:

1. **Primary Metric:** Must tie directly to a defined North-Star input driver.
2. **Minimum Detectable Effect (MDE):** The minimum target lift (e.g., $+10\%$ relative lift at $\alpha = 0.05, \beta = 0.20$).
3. **Required Sample Size:** Calculated upfront using fixed-horizon power modeling.
4. **Minimum Test Duration:** Minimum 7 full days to account for day-of-week seasonality. No experiment may be declared a winner on Day 2.

---

## 3. Automated Decision Rules

| Check | Criterion | Result if Violated |
| :--- | :--- | :--- |
| **Sample Ratio Mismatch (SRM)** | Chi-Square test $p < 0.01$ | **INVALID TEST:** Immediate abort; variant assignment bug |
| **Statistical Significance** | Two-sided Z-test $p < 0.05$ | **NO SHIP:** Inconclusive; treat as zero difference|
| **P95 Latency Guardrail** | Treatment P95 $\le 800\text{ms}$ | **BLOCK SHIP:** Performance regression|
| **HTTP 500 Error Guardrail** | Server Error Rate $< 1.0\%$ | **ROLLBACK:** Immediate kill-switch activation|