#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
화병빌딩(서울 중랑구 면목동 146-8) 매각 검토 — 수익률·매각 차익 검증 스크립트

매도자가 제공한 v0 정보의 수치를 재계산해서 일치 여부를 점검하고,
시나리오별 NOI / Cap Rate / 매도자 순수령액을 출력합니다.

단위:
  - 면적: m² (제곱미터), 평
  - 금액: 만원 (1만원 = 10,000원). 출력 단계에서 억/만원으로 환산해 표시.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

SQM_PER_PYEONG = 3.3058  # 1평 ≈ 3.3058㎡

DATA_PATH = Path(__file__).with_name("data.json")


# --- 유틸 -------------------------------------------------------------------

def sqm_to_pyeong(sqm: float) -> float:
    return sqm / SQM_PER_PYEONG


def fmt_krw_man(man: float) -> str:
    """만원 단위 금액을 사람이 읽기 좋은 한국어 표기로 변환.

    예: 430000 만원 → '43억원' / 9230 만원 → '9,230만원'
    """
    if man >= 10000:
        eok = man / 10000
        if abs(eok - round(eok)) < 1e-9:
            return f"{int(round(eok))}억원"
        return f"{eok:,.2f}억원"
    return f"{man:,.0f}만원"


def pct(x: float) -> str:
    return f"{x * 100:,.2f}%"


# --- 모델 -------------------------------------------------------------------

@dataclass
class Scenario:
    name: str
    annual_rent_man: float
    annual_opex_man: float

    @property
    def noi_man(self) -> float:
        return self.annual_rent_man - self.annual_opex_man

    def cap_rate(self, price_man: float) -> float:
        return self.noi_man / price_man


def net_proceeds(price_man: float, mortgage_man: float, deposits_man: float) -> float:
    """대출 상환 + 임차 보증금 반환 후 매도자 순수령액(세전·중개비 전)."""
    return price_man - mortgage_man - deposits_man


# --- 메인 -------------------------------------------------------------------

def load_data() -> dict:
    with DATA_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def section(title: str) -> None:
    print()
    print("=" * 76)
    print(f" {title}")
    print("=" * 76)


def main() -> None:
    data = load_data()
    bldg = data["building"]
    inc = data["income"]
    enc = data["encumbrances"]
    terms = data["saleTerms"]

    asking = terms["askingPriceKrwMan"]
    minimum = terms["minimumPriceKrwMan"]
    kb = terms["kbAppraisalPriceKrwMan"]

    mortgage = enc["mortgage"]["principalKrwMan"]
    deposits = enc["totalDepositLiabilityKrwMan"]

    # ---------- 1. 건물 메타 ----------
    section("1. 건물 메타")
    print(f"  명칭     : {bldg['name']}")
    print(f"  지번주소 : {bldg['address']['jibun']}")
    print(f"  도로명   : {bldg['address']['doroMyeong']}")
    s = bldg["structure"]
    print(f"  규모     : 지상 {s['groundFloors']}층 / 지하 {s['basementFloors']}층 "
          f"(엘리베이터 {'O' if s['elevator'] else 'X'}, 주차 {s['parkingSpaces']}대)")
    a = bldg["areasSqm"]
    print(
        f"  면적     : 대지 {a['land']:.2f}㎡({sqm_to_pyeong(a['land']):.2f}평) / "
        f"건축 {a['buildingFootprint']:.2f}㎡({sqm_to_pyeong(a['buildingFootprint']):.2f}평) / "
        f"연면적 {a['grossFloorArea']:.2f}㎡({sqm_to_pyeong(a['grossFloorArea']):.2f}평)"
    )
    coverage = a["buildingFootprint"] / a["land"]
    print(f"  건폐율   : 약 {coverage * 100:.1f}%  (건축면적 ÷ 대지면적)")
    print(f"  사용승인 : {s['useApprovalDate']}  /  주용도: {s['primaryUse']}")
    print(f"  위반건축물: {'있음' if s['violationStatus'] else '없음'}")

    # ---------- 2. 임대 합계 검증 ----------
    section("2. 임대 합계 검증")
    leases = data["tenancy"]["leases"]
    deposit_sum = sum(l["depositKrwMan"] for l in leases)
    rent_sum_actual = sum(l["monthlyRentKrwMan"] for l in leases)
    rent_sum_potential = rent_sum_actual + sum(
        l.get("marketRentKrwMan", 0) for l in leases
    )

    print(f"  층별 보증금 합계      : {fmt_krw_man(deposit_sum)} "
          f"(매도자 명시: {fmt_krw_man(deposits)})")
    print(f"  실제 월세 합계        : {fmt_krw_man(rent_sum_actual)} (1층 자가사용 제외)")
    print(f"  1층 시장가 포함 월세  : {fmt_krw_man(rent_sum_potential)} "
          f"(매도자 명시: {fmt_krw_man(inc['current']['monthlyRentTotal'])})")

    # 교회 월세 전환 가정
    convert_floors = [l for l in leases if l.get("convertibleMonthlyRentKrwMan")]
    convert_add = sum(l["convertibleMonthlyRentKrwMan"] for l in convert_floors)
    rent_sum_converted = rent_sum_potential + convert_add
    print(f"  전환 후 월세 합계     : {fmt_krw_man(rent_sum_converted)} "
          f"(매도자 명시: {fmt_krw_man(inc['scenarioJeonseToWolse']['monthlyRentTotal'])})")

    # 보증금 일치 여부
    assert deposit_sum == deposits, "보증금 합계 불일치"
    assert rent_sum_potential == inc["current"]["monthlyRentTotal"], "현재 월세 불일치"
    assert rent_sum_converted == inc["scenarioJeonseToWolse"]["monthlyRentTotal"], (
        "전환 후 월세 불일치"
    )
    print("  → 매도자 명시 수치와 모두 일치 ✓")

    # ---------- 3. 시나리오별 수익률 ----------
    section("3. 시나리오별 수익률 (Cap Rate)")

    scenarios = [
        Scenario("현재 임대", inc["current"]["annualRent"], inc["current"]["annualOpex"]),
        Scenario(
            "교회 월세 전환",
            inc["scenarioJeonseToWolse"]["annualRent"],
            inc["scenarioJeonseToWolse"]["annualOpex"],
        ),
    ]
    prices = [("희망가", asking), ("최저 수용가", minimum)]

    print(f"  {'시나리오':<14} {'매각가':>10} {'연 임대':>10} {'운영비':>8} "
          f"{'NOI':>10} {'수익률':>8}")
    print("  " + "-" * 70)
    for sc in scenarios:
        for label, p in prices:
            print(
                f"  {sc.name + ' / ' + label:<14} "
                f"{fmt_krw_man(p):>10} "
                f"{fmt_krw_man(sc.annual_rent_man):>10} "
                f"{fmt_krw_man(sc.annual_opex_man):>8} "
                f"{fmt_krw_man(sc.noi_man):>10} "
                f"{pct(sc.cap_rate(p)):>8}"
            )

    # ---------- 4. 매도자 순수령액 ----------
    section("4. 매도자 순수령액 추정 (세전·중개비 전)")
    print(f"  {'매각 시나리오':<14} {'매각가':>10} {'대출상환':>10} "
          f"{'보증금반환':>10} {'순수령':>10}")
    print("  " + "-" * 64)
    for label, p in prices:
        net = net_proceeds(p, mortgage, deposits)
        print(
            f"  {label:<14} "
            f"{fmt_krw_man(p):>10} "
            f"-{fmt_krw_man(mortgage):>9} "
            f"-{fmt_krw_man(deposits):>9} "
            f"{fmt_krw_man(net):>10}"
        )

    # ---------- 5. 감정가 대비 할인율 ----------
    section("5. KB감정가 대비 할인율")
    print(f"  KB 감정가({terms['kbAppraisalYear']}): {fmt_krw_man(kb)}")
    for label, p in prices:
        discount = (kb - p) / kb
        print(f"  {label:<10} {fmt_krw_man(p):>8} → 할인율 {pct(discount):>7}")

    # ---------- 6. 평당가 ----------
    section("6. 평당 매매가")
    land_pyeong = sqm_to_pyeong(a["land"])
    gfa_pyeong = sqm_to_pyeong(a["grossFloorArea"])
    for label, p in prices:
        print(
            f"  {label:<10} {fmt_krw_man(p):>8}  "
            f"대지 평당 {p / land_pyeong:>7,.0f}만원/평  "
            f"연면적 평당 {p / gfa_pyeong:>7,.0f}만원/평"
        )

    # ---------- 7. 핵심 요약 ----------
    section("7. 핵심 요약")
    print(f"  ▸ 희망 매각가 : {fmt_krw_man(asking)}  /  최저 수용 : {fmt_krw_man(minimum)}")
    print(f"  ▸ 현재 NOI    : {fmt_krw_man(inc['current']['noi'])} "
          f"(43억 매각 시 Cap {pct(inc['current']['noi']/asking)})")
    print(f"  ▸ 전환 NOI    : {fmt_krw_man(inc['scenarioJeonseToWolse']['noi'])} "
          f"(43억 매각 시 Cap {pct(inc['scenarioJeonseToWolse']['noi']/asking)})")
    print(f"  ▸ 매도자 순수령(43억): "
          f"{fmt_krw_man(net_proceeds(asking, mortgage, deposits))}")
    print(f"  ▸ 매도자 순수령(41억): "
          f"{fmt_krw_man(net_proceeds(minimum, mortgage, deposits))}")
    print()
    print("  ※ 본 결과는 매도자 제공 v0 자료 기반 단순 계산이며,")
    print("    재산세·종부세·양도세·중개수수료 등은 별도 차감 필요.")
    print()


if __name__ == "__main__":
    main()
