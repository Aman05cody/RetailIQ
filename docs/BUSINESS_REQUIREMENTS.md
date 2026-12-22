# Business requirements
Audience: retail operations, commercial planning and customer strategy teams.
| Question | Decision supported | Deliverable |
|---|---|---|
| Are sales/orders growing? | Prioritize periods and investigate downturns | Executive, sales trends |
| Are customers returning? | Identify retention opportunities | Repeat rate, RFM, cohorts |
| Which products and regions lead sales? | Prioritize assortment and markets | Category Pareto, state comparison |
| Are deliveries timely? | Investigate slow lanes / states | Delay rate, delivery duration |
| Does delivery correlate with reviews? | Prioritize operational investigation | Review scores by delay group |
| Which payment types are used? | Understand tender mix | Payment totals/share |

Acceptance: every KPI has an explicit grain, population, date basis, denominator and unit. SQL and independent Python values must agree within documented tolerances. BI values must reconcile to SQL under equivalent filters. Label observations, not causation. Dates and incomplete periods must be disclosed.
Non-goals: profit, margin, net revenue, causal attribution, customer lifetime value prediction, marketing CAC, production deployment. No paid infrastructure, dedicated GPU or ML model is required.
