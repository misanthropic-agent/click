#!/bin/python3
from __future__ import annotations

import argparse
import csv
import random
from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

BASE_DATE = date(2025, 7, 1)
CENT = Decimal("0.01")

CHANNELS = [
    (1, "Яндекс Директ", "Paid Search"),
    (2, "VK Реклама", "Social Media"),
    (3, "Telegram Ads", "Social Media"),
    (4, "Email-рассылка", "Email"),
]

CHANNEL_ECONOMICS = {
    1: {"cpc": (15.0, 40.0), "cpm": (250.0, 600.0), "cvr": (0.05, 0.10), "aov": (2500.0, 6000.0)},
    2: {"cpc": (6.0, 16.0), "cpm": (100.0, 300.0), "cvr": (0.02, 0.05), "aov": (1500.0, 4000.0)},
    3: {"cpc": (5.0, 12.0), "cpm": (80.0, 250.0), "cvr": (0.015, 0.04), "aov": (1200.0, 3500.0)},
    4: {"cpc": (1.0, 4.0), "cpm": (20.0, 80.0), "cvr": (0.04, 0.09), "aov": (2000.0, 5000.0)},
}

AUDIENCES = ["18-24", "25-34", "35-44", "45+", "Широкая аудитория"]
THEMES = [
    "Летняя распродажа",
    "Запуск нового продукта",
    "Возврат клиентов",
    "Чёрная пятница",
    "Осенняя коллекция",
    "Лояльность и бонусы",
    "Тест новых креативов",
]

DEVICES = [("desktop", 0.42), ("mobile", 0.51), ("tablet", 0.07)]
COUNTRIES = [("Россия", 0.72), ("Казахстан", 0.12), ("Беларусь", 0.08), ("Армения", 0.08)]

EVENTS_HEADER = [
    "event_id",
    "event_date",
    "campaign_id",
    "channel_id",
    "event_type",
    "cost",
    "revenue",
    "device",
    "country",
]


@dataclass
class Campaign:
    campaign_id: int
    campaign_name: str
    channel_id: int
    start_date: date
    end_date: date
    daily_budget: Decimal
    target_audience: str


def money(value: float | Decimal) -> Decimal:
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def weighted_choice(rng: random.Random, options: list[tuple[str, float]]) -> str:
    values, weights = zip(*options)
    return rng.choices(values, weights=weights, k=1)[0]


def build_campaigns(rng: random.Random, count: int) -> list[Campaign]:
    campaigns = []
    for index in range(1, count + 1):
        channel_id = (index - 1) % len(CHANNELS) + 1
        start = BASE_DATE + timedelta(days=rng.randint(0, 20))
        end = start + timedelta(days=rng.randint(120, 180))
        campaigns.append(
            Campaign(
                campaign_id=index,
                campaign_name=f"{THEMES[(index - 1) % len(THEMES)]}",
                channel_id=channel_id,
                start_date=start,
                end_date=end,
                daily_budget=money(rng.uniform(300.0, 2000.0)),
                target_audience=rng.choice(AUDIENCES),
            )
        )
    return campaigns


def campaign_economics(rng: random.Random, channel_id: int) -> dict[str, float]:
    ranges = CHANNEL_ECONOMICS[channel_id]
    return {key: rng.uniform(low, high) for key, (low, high) in ranges.items()}


def write_channels(path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["channel_id", "channel_name", "channel_type"])
        writer.writerows(CHANNELS)


def write_campaigns(path: Path, campaigns: list[Campaign]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "campaign_id",
                "campaign_name",
                "channel_id",
                "start_date",
                "end_date",
                "daily_budget",
                "target_audience",
            ]
        )
        for campaign in campaigns:
            writer.writerow(
                [
                    campaign.campaign_id,
                    campaign.campaign_name,
                    campaign.channel_id,
                    campaign.start_date.isoformat(),
                    campaign.end_date.isoformat(),
                    f"{campaign.daily_budget:.2f}",
                    campaign.target_audience,
                ]
            )


def generate_events(
    rng: random.Random,
    campaigns: list[Campaign],
    days: int,
    events_path: Path,
) -> int:
    economics = {campaign.campaign_id: campaign_economics(rng, campaign.channel_id) for campaign in campaigns}
    event_id = 1

    with events_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(EVENTS_HEADER)

        for offset in range(days):
            event_date = BASE_DATE + timedelta(days=offset)
            for campaign in campaigns:
                if not campaign.start_date <= event_date <= campaign.end_date:
                    continue

                econ = economics[campaign.campaign_id]
                budget = money(float(campaign.daily_budget) * rng.uniform(0.55, 0.95))
                spend_impressions = money(float(budget) * rng.uniform(0.30, 0.45))
                spend_clicks = budget - spend_impressions

                cpm = econ["cpm"] * rng.uniform(0.9, 1.1)
                impressions = int(float(spend_impressions) / (cpm / 1000.0))
                impressions = max(50, min(800, impressions))

                cpc = econ["cpc"] * rng.uniform(0.9, 1.1)
                clicks = int(float(spend_clicks) / cpc)
                clicks = min(max(0, clicks), max(1, int(impressions * 0.15)))

                cvr = econ["cvr"] * rng.uniform(0.7, 1.3)
                conversions = min(clicks, round(clicks * cvr))

                impression_cost = money(float(spend_impressions) / impressions)
                click_costs = [money(cpc * rng.uniform(0.85, 1.15)) for _ in range(clicks)]
                revenues = [money(econ["aov"] * rng.uniform(0.75, 1.25)) for _ in range(conversions)]

                for _ in range(impressions):
                    writer.writerow(
                        [
                            event_id,
                            event_date.isoformat(),
                            campaign.campaign_id,
                            campaign.channel_id,
                            "impression",
                            f"{impression_cost:.2f}",
                            "0.00",
                            weighted_choice(rng, DEVICES),
                            weighted_choice(rng, COUNTRIES),
                        ]
                    )
                    event_id += 1

                for cost in click_costs:
                    writer.writerow(
                        [
                            event_id,
                            event_date.isoformat(),
                            campaign.campaign_id,
                            campaign.channel_id,
                            "click",
                            f"{cost:.2f}",
                            "0.00",
                            weighted_choice(rng, DEVICES),
                            weighted_choice(rng, COUNTRIES),
                        ]
                    )
                    event_id += 1

                for revenue in revenues:
                    writer.writerow(
                        [
                            event_id,
                            event_date.isoformat(),
                            campaign.campaign_id,
                            campaign.channel_id,
                            "conversion",
                            "0.00",
                            f"{revenue:.2f}",
                            weighted_choice(rng, DEVICES),
                            weighted_choice(rng, COUNTRIES),
                        ]
                    )
                    event_id += 1

    return event_id - 1


def validate_events(path: Path) -> None:
    events_total = 0
    event_types: Counter[str] = Counter()
    devices: set[str] = set()
    countries: set[str] = set()
    positive_cost = 0
    positive_revenue = 0

    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if not row["cost"].strip() or not row["revenue"].strip():
                raise ValueError(f"пустые cost/revenue в событии {row['event_id']}")
            events_total += 1
            event_types[row["event_type"]] += 1
            devices.add(row["device"])
            countries.add(row["country"])
            positive_cost += Decimal(row["cost"]) > 0
            positive_revenue += Decimal(row["revenue"]) > 0

    if events_total < 10_000:
        raise ValueError(f"событий {events_total}, требуется не менее 10 000")
    required_types = {"impression", "click", "conversion"}
    if missing := required_types - set(event_types):
        raise ValueError(f"нет типов событий: {', '.join(sorted(missing))}")
    if len(devices) < 2:
        raise ValueError("нужно минимум два разных значения device")
    if len(countries) < 2:
        raise ValueError("нужно минимум два разных значения country")
    if not positive_cost or not positive_revenue:
        raise ValueError("cost и revenue должны содержать положительные значения")

    print(f"events: {events_total} строк, типы: {dict(event_types)}")
    print(f"device: {sorted(devices)}; country: {sorted(countries)}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Генерация CSV для таблиц ClickHouse проекта click")
    parser.add_argument("--out", type=Path, default=Path("data"), help="каталог для CSV-файлов")
    parser.add_argument("--campaigns", type=int, default=8, help="количество кампаний")
    parser.add_argument("--days", type=int, default=90, help="количество дней с 2025-07-01")
    parser.add_argument("--seed", type=int, default=42, help="seed генератора")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    rng = random.Random(args.seed)
    args.out.mkdir(parents=True, exist_ok=True)

    campaigns = build_campaigns(rng, args.campaigns)
    write_channels(args.out / "channels.csv")
    write_campaigns(args.out / "campaigns.csv", campaigns)
    events_path = args.out / "events.csv"
    generate_events(rng, campaigns, args.days, events_path)

    print(f"channels: {len(CHANNELS)} строк -> {args.out / 'channels.csv'}")
    print(f"campaigns: {len(campaigns)} строк -> {args.out / 'campaigns.csv'}")
    validate_events(events_path)


if __name__ == "__main__":
    main()
