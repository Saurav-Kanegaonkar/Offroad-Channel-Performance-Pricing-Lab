import csv
import json
import math
import random
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "analysis" / "outputs"
ANALYSIS_DIR = ROOT / "analysis"

random.seed(47)


CHANNELS = {
    "Retail DTC": {
        "traffic": 1.35,
        "conversion": 0.032,
        "margin": 1.0,
        "price_flex": 0.92,
        "conflict": 0.18,
    },
    "Dealer": {
        "traffic": 0.72,
        "conversion": 0.085,
        "margin": 0.74,
        "price_flex": 0.98,
        "conflict": 0.31,
    },
    "Marketplace": {
        "traffic": 1.12,
        "conversion": 0.041,
        "margin": 0.82,
        "price_flex": 1.04,
        "conflict": 0.42,
    },
}


CATEGORIES = [
    {
        "category": "Portal Gear Lifts",
        "base_price": 2799,
        "cost_rate": 0.54,
        "base_units": 19,
        "elasticity": -1.15,
        "repair_mix": 0.35,
    },
    {
        "category": "Axles",
        "base_price": 239,
        "cost_rate": 0.49,
        "base_units": 138,
        "elasticity": -0.82,
        "repair_mix": 0.72,
    },
    {
        "category": "Tires and Wheels",
        "base_price": 899,
        "cost_rate": 0.58,
        "base_units": 43,
        "elasticity": -1.34,
        "repair_mix": 0.43,
    },
    {
        "category": "Suspension",
        "base_price": 689,
        "cost_rate": 0.52,
        "base_units": 54,
        "elasticity": -1.03,
        "repair_mix": 0.48,
    },
    {
        "category": "Protection",
        "base_price": 399,
        "cost_rate": 0.46,
        "base_units": 76,
        "elasticity": -0.96,
        "repair_mix": 0.32,
    },
    {
        "category": "Windshields",
        "base_price": 329,
        "cost_rate": 0.43,
        "base_units": 118,
        "elasticity": -0.88,
        "repair_mix": 0.37,
    },
    {
        "category": "Winches",
        "base_price": 449,
        "cost_rate": 0.57,
        "base_units": 61,
        "elasticity": -1.21,
        "repair_mix": 0.41,
    },
    {
        "category": "Drivetrain",
        "base_price": 529,
        "cost_rate": 0.51,
        "base_units": 87,
        "elasticity": -0.78,
        "repair_mix": 0.68,
    },
]


VEHICLE_FAMILIES = [
    "Sport UTV",
    "Utility UTV",
    "ATV",
    "Side by Side",
    "Golf Cart",
]


def money(value):
    return round(value, 2)


def pct(value):
    return round(value, 4)


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def build_entities():
    entities = []
    product_index = 1
    for category in CATEGORIES:
        for variant in range(1, 4):
            product_id = f"SKU{product_index:03d}"
            product_name = f"{category['category']} {variant}"
            base_price = category["base_price"] * random.uniform(0.86, 1.18)
            cost = base_price * category["cost_rate"] * random.uniform(0.96, 1.08)
            map_floor = base_price * random.uniform(0.88, 0.94)
            vehicle_family = random.choice(VEHICLE_FAMILIES)
            lifecycle = random.choices(
                ["Launch", "Core", "Mature", "Clearance"],
                weights=[0.15, 0.52, 0.25, 0.08],
            )[0]
            for channel in CHANNELS:
                entity_id = f"{product_id}-{channel.replace(' ', '').upper()[:3]}"
                channel_price = base_price * CHANNELS[channel]["price_flex"] * random.uniform(0.97, 1.04)
                competitor_index = random.uniform(0.91, 1.11)
                if channel == "Marketplace":
                    competitor_index -= random.uniform(0.02, 0.05)
                if channel == "Dealer":
                    competitor_index += random.uniform(0.01, 0.04)
                entities.append(
                    {
                        "entity_id": entity_id,
                        "product_id": product_id,
                        "product_name": product_name,
                        "category": category["category"],
                        "vehicle_family": vehicle_family,
                        "lifecycle": lifecycle,
                        "channel": channel,
                        "list_price": money(channel_price),
                        "cost": money(cost),
                        "map_floor": money(map_floor),
                        "competitor_price": money(channel_price * competitor_index),
                        "base_weekly_units": round(category["base_units"] * random.uniform(0.74, 1.24), 1),
                        "elasticity_seed": round(category["elasticity"] * random.uniform(0.86, 1.13), 2),
                        "repair_mix": pct(category["repair_mix"]),
                        "owner": random.choice(["Commercial Analytics", "Pricing Ops", "Channel Sales", "Ecommerce"]),
                    }
                )
            product_index += 1
    return entities


def build_weekly_metrics(entities):
    rows = []
    start = date(2026, 1, 3)
    for week in range(20):
        week_ending = start + timedelta(days=7 * week)
        seasonality = 1 + 0.19 * math.sin((week / 20) * math.pi)
        for entity in entities:
            channel = entity["channel"]
            list_price = float(entity["list_price"])
            cost = float(entity["cost"])
            competitor_price = float(entity["competitor_price"])
            price_index = list_price / competitor_price
            elasticity = float(entity["elasticity_seed"])
            discount_rate = max(0, random.gauss(0.055 if channel == "Marketplace" else 0.035, 0.018))
            promo_lift = 1 + (discount_rate * abs(elasticity) * 1.7)
            comp_pressure = max(0.78, min(1.18, 1 - ((price_index - 1) * abs(elasticity) * 0.42)))
            channel_factor = CHANNELS[channel]["traffic"]
            stock_factor = random.choices([1.0, 0.86, 0.62], weights=[0.84, 0.11, 0.05])[0]
            noise = random.uniform(0.88, 1.14)
            units = max(
                2,
                int(
                    float(entity["base_weekly_units"])
                    * seasonality
                    * channel_factor
                    * promo_lift
                    * comp_pressure
                    * stock_factor
                    * noise
                ),
            )
            asp = list_price * (1 - discount_rate)
            revenue = units * asp
            margin = (asp - cost) * units * CHANNELS[channel]["margin"]
            conversion = CHANNELS[channel]["conversion"] * promo_lift * comp_pressure * random.uniform(0.89, 1.12)
            sessions = int(units / max(conversion, 0.006))
            returns_rate = max(0.006, random.gauss(0.025 if entity["category"] == "Windshields" else 0.018, 0.006))
            channel_conflict = CHANNELS[channel]["conflict"] + max(0, 1 - price_index) * 0.45
            rows.append(
                {
                    "week_ending": week_ending.isoformat(),
                    "entity_id": entity["entity_id"],
                    "product_id": entity["product_id"],
                    "category": entity["category"],
                    "channel": channel,
                    "sessions": sessions,
                    "conversion_rate": pct(conversion),
                    "units": units,
                    "revenue": money(revenue),
                    "gross_margin": money(margin),
                    "gross_margin_rate": pct(margin / revenue),
                    "avg_selling_price": money(asp),
                    "discount_rate": pct(discount_rate),
                    "competitor_price_index": pct(price_index),
                    "stock_factor": pct(stock_factor),
                    "return_rate": pct(returns_rate),
                    "channel_conflict_score": pct(channel_conflict),
                }
            )
    return rows


def summarize_entities(entities, weekly_rows):
    by_entity = defaultdict(list)
    for row in weekly_rows:
        by_entity[row["entity_id"]].append(row)

    entity_map = {row["entity_id"]: row for row in entities}
    queue = []
    scenarios = []
    exec_queue = []
    intel = []

    for entity_id, rows in by_entity.items():
        entity = entity_map[entity_id]
        recent = rows[-6:]
        prior = rows[-12:-6]
        revenue = sum(float(r["revenue"]) for r in recent)
        margin = sum(float(r["gross_margin"]) for r in recent)
        units = sum(int(r["units"]) for r in recent)
        sessions = sum(int(r["sessions"]) for r in recent)
        prior_revenue = sum(float(r["revenue"]) for r in prior) or revenue
        conversion = units / sessions
        margin_rate = margin / revenue
        avg_price_index = sum(float(r["competitor_price_index"]) for r in recent) / len(recent)
        avg_discount = sum(float(r["discount_rate"]) for r in recent) / len(recent)
        stock_hit = 1 - (sum(float(r["stock_factor"]) for r in recent) / len(recent))
        conflict = sum(float(r["channel_conflict_score"]) for r in recent) / len(recent)
        trend = (revenue - prior_revenue) / prior_revenue
        price_gap = avg_price_index - 1
        leakage = max(0, 0.36 - margin_rate) * revenue
        underpriced = avg_price_index < 0.96 and margin_rate < 0.37
        overpriced = avg_price_index > 1.05 and conversion < CHANNELS[entity["channel"]]["conversion"] * 0.92
        low_conversion_high_traffic = sessions > 3600 and conversion < CHANNELS[entity["channel"]]["conversion"] * 0.94
        channel_imbalance = conflict > 0.44

        if underpriced:
            opportunity_type = "Margin leakage"
            action = "Raise floor price with MAP guardrail"
        elif overpriced:
            opportunity_type = "Price pressure"
            action = "Test narrower price gap"
        elif low_conversion_high_traffic:
            opportunity_type = "Traffic conversion gap"
            action = "Pair price test with PDP and fitment review"
        elif channel_imbalance:
            opportunity_type = "Channel conflict"
            action = "Align dealer and marketplace rule logic"
        elif trend > 0.08 and margin_rate > 0.41:
            opportunity_type = "Growth driver"
            action = "Protect inventory and expand assortment"
        else:
            opportunity_type = "Monitor"
            action = "Keep in weekly readout"

        forecast_revenue_lift = revenue * (
            max(0, -trend) * 0.24
            + max(0, 0.041 - conversion) * 5.8
            + max(0, 1.02 - avg_price_index) * 0.09
            + max(0, margin_rate - 0.42) * 0.07
        )
        forecast_margin_lift = forecast_revenue_lift * max(0.18, margin_rate)
        priority_score = (
            forecast_margin_lift / 900
            + max(0, -trend) * 28
            + max(0, 0.36 - margin_rate) * 62
            + max(0, stock_hit) * 19
            + conflict * 12
        )
        if opportunity_type == "Monitor":
            priority_score *= 0.62
        elif opportunity_type == "Growth driver":
            priority_score *= 0.84

        win_loss = "Win" if trend > 0.06 and margin_rate > 0.38 else "Loss" if trend < -0.05 or margin_rate < 0.32 else "Watch"
        queue.append(
            {
                "entity_id": entity_id,
                "product_name": entity["product_name"],
                "category": entity["category"],
                "channel": entity["channel"],
                "win_loss": win_loss,
                "opportunity_type": opportunity_type,
                "priority_score": round(priority_score, 1),
                "six_week_revenue": money(revenue),
                "six_week_margin": money(margin),
                "margin_rate": pct(margin_rate),
                "conversion_rate": pct(conversion),
                "revenue_trend": pct(trend),
                "competitor_price_index": pct(avg_price_index),
                "discount_rate": pct(avg_discount),
                "estimated_margin_leakage": money(leakage),
                "forecast_revenue_lift": money(forecast_revenue_lift),
                "forecast_margin_lift": money(forecast_margin_lift),
                "primary_action": action,
                "owner": entity["owner"],
            }
        )

        current_price = float(entity["list_price"])
        cost = float(entity["cost"])
        map_floor = float(entity["map_floor"])
        elasticity = float(entity["elasticity_seed"])
        if opportunity_type == "Margin leakage":
            proposed_price = max(current_price * 1.035, map_floor)
        elif opportunity_type == "Price pressure":
            proposed_price = max(current_price * 0.965, map_floor)
        elif opportunity_type == "Traffic conversion gap":
            proposed_price = max(current_price * 0.982, map_floor)
        else:
            proposed_price = current_price
        price_change = (proposed_price - current_price) / current_price
        demand_change = elasticity * price_change
        projected_units = max(1, units * (1 + demand_change))
        revenue_delta = projected_units * proposed_price - units * current_price
        margin_delta = projected_units * (proposed_price - cost) * CHANNELS[entity["channel"]]["margin"] - units * (current_price - cost) * CHANNELS[entity["channel"]]["margin"]
        confidence = 0.58 + min(0.24, sessions / 45000) - min(0.12, abs(price_gap) * 0.4) - min(0.08, stock_hit)
        guardrail = "Ready" if proposed_price >= map_floor and margin_rate > 0.27 else "Needs review"
        scenarios.append(
            {
                "entity_id": entity_id,
                "product_name": entity["product_name"],
                "category": entity["category"],
                "channel": entity["channel"],
                "current_price": money(current_price),
                "proposed_price": money(proposed_price),
                "price_change": pct(price_change),
                "elasticity_estimate": round(elasticity, 2),
                "projected_unit_change": pct(demand_change),
                "projected_revenue_delta": money(revenue_delta),
                "projected_margin_delta": money(margin_delta),
                "confidence_score": pct(confidence),
                "guardrail_status": guardrail,
                "recommended_test": action,
            }
        )

        qa_flags = []
        if proposed_price < map_floor:
            qa_flags.append("Below MAP")
        if stock_hit > 0.16:
            qa_flags.append("Inventory constraint")
        if abs(price_change) > 0.06:
            qa_flags.append("Large change")
        if confidence < 0.56:
            qa_flags.append("Low confidence")
        if not qa_flags:
            qa_flags.append("Clean")
        exec_queue.append(
            {
                "action_id": f"PX-{len(exec_queue) + 1:03d}",
                "entity_id": entity_id,
                "product_name": entity["product_name"],
                "channel": entity["channel"],
                "category": entity["category"],
                "approved_action": action,
                "pricefx_rule": "List price override" if price_change else "Monitor rule",
                "current_price": money(current_price),
                "proposed_price": money(proposed_price),
                "map_floor": money(map_floor),
                "margin_after_change": pct(((proposed_price - cost) * CHANNELS[entity["channel"]]["margin"]) / proposed_price),
                "data_inputs_ready": "Yes" if qa_flags == ["Clean"] or "Inventory constraint" not in qa_flags else "Partial",
                "qa_flags": "; ".join(qa_flags),
                "status": "Ready for approval" if guardrail == "Ready" and qa_flags == ["Clean"] else "Needs analyst review",
                "next_step": "Load approved rule and QA channel output" if guardrail == "Ready" and qa_flags == ["Clean"] else "Resolve guardrail before system update",
            }
        )

        intel.append(
            {
                "entity_id": entity_id,
                "product_name": entity["product_name"],
                "category": entity["category"],
                "channel": entity["channel"],
                "competitor_price_index": pct(avg_price_index),
                "market_pressure": "High" if avg_price_index > 1.05 else "Low" if avg_price_index < 0.96 else "Balanced",
                "promo_intensity": "High" if avg_discount > 0.07 else "Normal",
                "channel_conflict_score": pct(conflict),
                "watch_reason": opportunity_type,
            }
        )

    return queue, scenarios, exec_queue, intel


def build_channel_scorecard(weekly_rows):
    grouped = defaultdict(list)
    for row in weekly_rows:
        grouped[(row["channel"], row["category"])].append(row)
    scorecard = []
    for (channel, category), rows in grouped.items():
        recent = rows[-18:]
        revenue = sum(float(r["revenue"]) for r in recent)
        margin = sum(float(r["gross_margin"]) for r in recent)
        units = sum(int(r["units"]) for r in recent)
        sessions = sum(int(r["sessions"]) for r in recent)
        scorecard.append(
            {
                "channel": channel,
                "category": category,
                "revenue": money(revenue),
                "gross_margin": money(margin),
                "units": units,
                "margin_rate": pct(margin / revenue),
                "conversion_rate": pct(units / sessions),
                "competitor_price_index": pct(sum(float(r["competitor_price_index"]) for r in recent) / len(recent)),
                "return_rate": pct(sum(float(r["return_rate"]) for r in recent) / len(recent)),
            }
        )
    return sorted(scorecard, key=lambda row: float(row["gross_margin"]), reverse=True)


def build_quality_checks(entities, exec_queue):
    checks = []
    for entity in entities:
        related = [row for row in exec_queue if row["entity_id"] == entity["entity_id"]][0]
        ready = related["status"] == "Ready for approval"
        checks.append(
            {
                "entity_id": entity["entity_id"],
                "product_name": entity["product_name"],
                "channel": entity["channel"],
                "check_name": "Cost, MAP, competitor price, and channel rule completeness",
                "result": "Pass" if ready else "Review",
                "severity": "Low" if ready else "Medium",
                "remediation": "No action needed" if ready else "Resolve guardrail before system update",
            }
        )
    return checks


def write_analysis_docs(summary, top_queue):
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
    (ANALYSIS_DIR / "analysis_plan.md").write_text(
        "# Analysis Plan\n\n"
        "1. Join product, channel, weekly demand, margin, competitor, and pricing rule inputs.\n"
        "2. Score each product-channel on revenue trend, margin leakage, conversion gap, competitive pressure, channel conflict, and execution readiness.\n"
        "3. Estimate pricing scenarios with elasticity assumptions by category and guardrail each recommendation against MAP and margin constraints.\n"
        "4. Convert approved opportunities into a pricing-system execution queue with required data inputs and QA flags.\n",
        encoding="utf-8",
    )
    (ANALYSIS_DIR / "executive_findings.md").write_text(
        "# Executive Findings\n\n"
        "## What I analyzed\n\n"
        f"I modeled {summary['weekly_rows']:,} weekly product-channel rows across Retail DTC, Dealer, and Marketplace channels for off-road accessory categories.\n\n"
        "## Findings\n\n"
        f"- Highest-priority opportunity: {top_queue['product_name']} in {top_queue['channel']} with a priority score of {top_queue['priority_score']}.\n"
        f"- Estimated near-term margin lift from the ranked queue: ${summary['top_queue_margin_lift']:,.0f}.\n"
        f"- The largest watch area is {summary['largest_watch_area']}, where competitive pressure and margin guardrails need a combined readout.\n\n"
        "## Recommendation\n\n"
        "Run the weekly operating cadence from the opportunity queue, then move only approved price changes into the execution queue after MAP, cost, and channel rule QA.\n",
        encoding="utf-8",
    )
    (ANALYSIS_DIR / "sql_checks.sql").write_text(
        "-- SQL-style checks for the synthetic pricing operating model.\n\n"
        "-- 1. Find price changes that would violate MAP.\n"
        "select action_id, entity_id, proposed_price, map_floor\n"
        "from pricefx_execution_queue\n"
        "where proposed_price < map_floor;\n\n"
        "-- 2. Confirm each opportunity has a recent performance history.\n"
        "select entity_id, count(*) as weekly_rows\n"
        "from weekly_channel_metrics\n"
        "group by entity_id\n"
        "having count(*) < 20;\n\n"
        "-- 3. Review high-revenue segments with low gross margin rate.\n"
        "select entity_id, product_name, channel, six_week_revenue, margin_rate\n"
        "from opportunity_queue\n"
        "where six_week_revenue > 50000 and margin_rate < 0.32\n"
        "order by six_week_revenue desc;\n",
        encoding="utf-8",
    )


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    entities = build_entities()
    weekly_rows = build_weekly_metrics(entities)
    queue, scenarios, exec_queue, intel = summarize_entities(entities, weekly_rows)
    queue = sorted(queue, key=lambda row: float(row["priority_score"]), reverse=True)
    scenarios = sorted(scenarios, key=lambda row: float(row["projected_margin_delta"]), reverse=True)
    exec_queue = sorted(
        exec_queue,
        key=lambda row: (
            row["status"] != "Ready for approval",
            row["pricefx_rule"] != "List price override",
            row["category"],
            row["channel"],
        ),
    )
    scorecard = build_channel_scorecard(weekly_rows)
    quality_checks = build_quality_checks(entities, exec_queue)

    write_csv(DATA_DIR / "products.csv", entities, list(entities[0].keys()))
    write_csv(DATA_DIR / "weekly_channel_metrics.csv", weekly_rows, list(weekly_rows[0].keys()))
    write_csv(DATA_DIR / "competitive_intel.csv", intel, list(intel[0].keys()))
    write_csv(DATA_DIR / "pricefx_execution_queue.csv", exec_queue, list(exec_queue[0].keys()))
    write_csv(DATA_DIR / "data_quality_checks.csv", quality_checks, list(quality_checks[0].keys()))

    write_csv(OUTPUT_DIR / "channel_scorecard.csv", scorecard, list(scorecard[0].keys()))
    write_csv(OUTPUT_DIR / "opportunity_queue.csv", queue, list(queue[0].keys()))
    write_csv(OUTPUT_DIR / "elasticity_scenarios.csv", scenarios, list(scenarios[0].keys()))

    top_margin_lift = sum(float(row["forecast_margin_lift"]) for row in queue[:10])
    watch_counts = defaultdict(int)
    for row in queue:
        if row["opportunity_type"] != "Monitor":
            watch_counts[row["opportunity_type"]] += 1
    largest_watch_area = max(watch_counts.items(), key=lambda item: item[1])[0]
    summary = {
        "product_channel_records": len(entities),
        "weekly_rows": len(weekly_rows),
        "channels": list(CHANNELS.keys()),
        "categories": [row["category"] for row in CATEGORIES],
        "top_opportunity": queue[0],
        "top_queue_margin_lift": money(top_margin_lift),
        "ready_pricefx_actions": sum(1 for row in exec_queue if row["status"] == "Ready for approval"),
        "review_pricefx_actions": sum(1 for row in exec_queue if row["status"] == "Needs analyst review"),
        "largest_watch_area": largest_watch_area,
        "estimated_total_revenue": money(sum(float(row["revenue"]) for row in weekly_rows)),
        "estimated_total_margin": money(sum(float(row["gross_margin"]) for row in weekly_rows)),
    }
    (OUTPUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    write_analysis_docs(summary, queue[0])
    print(
        f"Generated {len(entities)} product-channel records, {len(weekly_rows)} weekly rows, "
        f"{len(queue)} ranked opportunities, and {summary['ready_pricefx_actions']} ready execution actions."
    )


if __name__ == "__main__":
    main()
