# Data Dictionary

## products.csv

- `entity_id`: Unique product-channel identifier.
- `product_id`: Synthetic product identifier.
- `product_name`: Synthetic product label.
- `category`: Product category.
- `vehicle_family`: Vehicle fitment family.
- `lifecycle`: Launch, Core, Mature, or Clearance.
- `channel`: Retail DTC, Dealer, or Marketplace.
- `list_price`: Current synthetic list price.
- `cost`: Synthetic unit cost.
- `map_floor`: Minimum advertised price guardrail.
- `competitor_price`: Synthetic competitor reference price.
- `base_weekly_units`: Baseline unit demand before weekly adjustments.
- `elasticity_seed`: Category-shaped demand elasticity estimate.
- `repair_mix`: Share of category demand modeled as repair or replacement oriented.
- `owner`: Functional owner for review.

## weekly_channel_metrics.csv

- `week_ending`: Weekly period ending date.
- `sessions`: Synthetic channel traffic.
- `conversion_rate`: Units divided by sessions.
- `units`: Weekly units sold.
- `revenue`: Weekly gross revenue.
- `gross_margin`: Weekly gross margin dollars.
- `gross_margin_rate`: Gross margin divided by revenue.
- `avg_selling_price`: List price after discounting.
- `discount_rate`: Synthetic average discount rate.
- `competitor_price_index`: Current list price divided by competitor price.
- `stock_factor`: Demand availability factor.
- `return_rate`: Synthetic return rate.
- `channel_conflict_score`: Modeled risk from cross-channel price imbalance.

## analysis/outputs/opportunity_queue.csv

- `win_loss`: Win, Watch, or Loss signal from trend and margin.
- `opportunity_type`: Primary commercial issue.
- `priority_score`: Composite score from margin lift, trend, margin leakage, stock risk, and conflict risk.
- `forecast_revenue_lift`: Estimated near-term revenue lift.
- `forecast_margin_lift`: Estimated near-term margin lift.
- `primary_action`: Recommended next commercial move.

## analysis/outputs/elasticity_scenarios.csv

- `current_price`: Current synthetic list price.
- `proposed_price`: Scenario price after guardrails.
- `price_change`: Proposed price movement.
- `elasticity_estimate`: Category-shaped elasticity value.
- `projected_unit_change`: Estimated unit movement from the price change.
- `projected_revenue_delta`: Estimated revenue movement.
- `projected_margin_delta`: Estimated margin movement.
- `confidence_score`: Synthetic confidence score from volume, price gap, and stock quality.
- `guardrail_status`: Ready or Needs review.

## data/pricefx_execution_queue.csv

- `action_id`: Synthetic pricing action identifier.
- `approved_action`: Action translated from analysis.
- `pricefx_rule`: Price-system rule type.
- `margin_after_change`: Estimated unit margin rate after proposed change.
- `data_inputs_ready`: Whether required source inputs are ready.
- `qa_flags`: Guardrail and readiness flags.
- `status`: Approval or analyst-review status.
- `next_step`: Execution handoff action.
