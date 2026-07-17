from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AllocationBucket:
    asset: str
    bucket: str
    weight: float
    duration: str
    role: str
    action: str
    note: str


DEFAULT_CONFIG_BOOK_BUCKETS = [
    AllocationBucket(
        asset="货币基金（含逆回购）",
        bucket="场内货基 / 场外货基 / 隔夜逆回购",
        weight=15,
        duration="-",
        role="T+0/T+1、清算备付、应急流动性",
        action="增持/维持",
        note="最低不低于10%，当前建议15%",
    ),
    AllocationBucket(
        asset="国债",
        bucket="1-3Y",
        weight=15,
        duration="~2年",
        role="流动性缓冲、可变现安全垫",
        action="维持",
        note="资金扰动期保留中短端安全垫",
    ),
    AllocationBucket(
        asset="国债",
        bucket="5-7Y",
        weight=30,
        duration="~6年",
        role="子弹型主仓位",
        action="维持/小幅增持",
        note="兼顾票息和久期稳定",
    ),
    AllocationBucket(
        asset="国债",
        bucket="10Y+ / 30Y",
        weight=5,
        duration="待风控确认",
        role="票息/长端博弈",
        action="观察/小仓位",
        note="仅在资金宽松和长端调整后参与",
    ),
    AllocationBucket(
        asset="地方债",
        bucket="强省 5-7Y",
        weight=25,
        duration="~6年",
        role="品种利差、免税票息增强",
        action="择优增配",
        note="优先强区域、标准期限、活跃券",
    ),
    AllocationBucket(
        asset="地方债",
        bucket="强省 10-20Y",
        weight=10,
        duration="待风控确认",
        role="持有至到期票息",
        action="观察/择机",
        note="新增需利差、成交、haircut复核",
    ),
]


def build_config_book_allocation(amount: float) -> list[dict[str, float | str]]:
    """Return allocation buckets with amount in 亿元."""
    return [
        {
            "asset": bucket.asset,
            "bucket": bucket.bucket,
            "amount": round(amount * bucket.weight / 100, 2),
            "weight": bucket.weight,
            "duration": bucket.duration,
            "role": bucket.role,
            "action": bucket.action,
            "note": bucket.note,
        }
        for bucket in DEFAULT_CONFIG_BOOK_BUCKETS
    ]
