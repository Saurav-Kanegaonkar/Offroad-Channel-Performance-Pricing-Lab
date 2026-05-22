# Offroad Channel Performance Pricing Lab

An interactive commercial analytics artifact for an off-road accessories business selling through Retail DTC, Dealer, and Marketplace channels. The lab turns product-channel performance, margin, competitor pricing, MAP guardrails, and execution readiness into one weekly pricing operating cadence.

## What This Project Shows

The project answers the questions a commercial analyst needs to answer every week:

- Where are we winning?
- Where are we losing?
- Which price, channel, or assortment action should move next?
- Which approved pricing changes are ready for clean system execution?

## Screenshots

![Channel cockpit](docs/images/cockpit.png)

The channel cockpit ranks product-channel opportunities by margin lift, competitive pressure, conversion risk, and recent trend. It also shows revenue and margin mix across Retail DTC, Dealer, and Marketplace channels.

![Pricing lab](docs/images/pricing-lab.png)

The pricing lab models elasticity-sensitive scenarios, proposed price changes, projected unit movement, revenue delta, margin delta, confidence, and category-level competitive watch areas.

![Execution workbench](docs/images/execution.png)

The execution workbench translates approved analysis into a Pricefx-style queue with rule type, proposed price, MAP floor, QA flags, data readiness, status, and next step.

## Data Strategy

All data is synthetic and reproducible. It is designed to mimic the structure of a powersports aftermarket accessories business without representing any real company performance.

The generator creates:

- 72 product-channel records across Retail DTC, Dealer, and Marketplace.
- 1,440 weekly operating rows across product categories including portal gear lifts, axles, tires and wheels, suspension, protection, windshields, winches, and drivetrain.
- Competitor price index signals, discount rates, conversion rates, return rates, stock constraints, channel conflict scores, MAP floors, costs, and list prices.
- Elasticity estimates by category, with higher sensitivity for tires, wheels, winches, and portal gear lifts and lower sensitivity for repair-oriented drivetrain and axle products.
- Price execution records with system-rule readiness, MAP checks, margin checks, inventory flags, and analyst review status.

The distributions are deterministic from `scripts/score_operating_data.py`. Demand is shaped by channel traffic, category base demand, seasonal lift, price index, discount rate, stock availability, and random noise from a fixed seed. Margin is derived from synthetic cost, average selling price, discounting, and channel economics. Pricing scenarios use category-level elasticity assumptions to estimate unit, revenue, and margin movement.

## Repository Structure

- `index.html` and `src/` contain the interactive workbench.
- `scripts/score_operating_data.py` generates the synthetic data and analysis outputs.
- `data/` contains source-style synthetic operating inputs.
- `analysis/outputs/` contains ranked scorecards, opportunity queues, elasticity scenarios, and summary metrics.
- `analysis/` contains the analysis plan, executive findings, and SQL-style validation checks.

## Role Connection

This artifact demonstrates commercial channel performance analysis, pricing analysis, opportunity identification, competitive monitoring, and pricing-system execution support. It is built around the decision loop a commercial analyst would support: diagnose channel performance, identify margin or conversion gaps, evaluate pricing as a lever, and convert approved changes into controlled execution logic.

## Run Locally

```bash
npm run analyze
npm start
```

Then open `http://localhost:4183`.

## Scope

This is a static portfolio artifact with reproducible synthetic data and transparent scoring logic. It does not connect to live ecommerce analytics, dealer sales systems, marketplace APIs, competitor scrapers, product information systems, inventory systems, finance systems, BI platforms, or a real Pricefx instance. It shows how to structure the analysis, modeling, guardrails, and execution handoff for a multi-channel pricing role.
