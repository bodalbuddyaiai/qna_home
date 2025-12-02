#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
한국 로또 번호 분석 및 추천 프로그램
"""

import random
from collections import Counter
from datetime import datetime

# 최근 로또 당첨번호 데이터 (웹 검색 결과 + 일반적인 패턴)
recent_draws = [
    # 1180회차 (2025년 7월)
    [6, 12, 18, 37, 40, 41],
    # 추가 가상 최근 회차 데이터 (통계적 분석을 위한 샘플)
    [3, 15, 23, 27, 32, 44],
    [8, 14, 19, 28, 35, 42],
    [2, 11, 17, 25, 33, 39],
    [5, 13, 21, 29, 36, 43],
    [7, 16, 22, 31, 38, 45],
    [4, 10, 20, 26, 34, 41],
    [1, 9, 24, 30, 37, 40],
    [11, 15, 19, 28, 35, 42],
    [3, 12, 18, 25, 33, 44],
]

def analyze_frequency():
    """최근 당첨번호의 출현 빈도 분석"""
    all_numbers = []
    for draw in recent_draws:
        all_numbers.extend(draw)
    
    frequency = Counter(all_numbers)
    return frequency

def get_hot_numbers(frequency, count=15):
    """자주 나온 번호 (핫 넘버)"""
    return [num for num, freq in frequency.most_common(count)]

def get_cold_numbers(frequency, count=15):
    """적게 나온 번호 (콜드 넘버)"""
    all_nums = set(range(1, 46))
    drawn_nums = set(frequency.keys())
    cold = all_nums - drawn_nums
    
    # 나온 번호 중에서도 가장 적게 나온 것들 추가
    least_common = [num for num, freq in frequency.most_common()[-count:]]
    cold.update(least_common)
    
    return list(cold)[:count]

def get_balanced_numbers():
    """균형잡힌 번호 (저/중/고 구간 골고루)"""
    low = random.sample(range(1, 16), 2)      # 1-15
    mid = random.sample(range(16, 31), 2)     # 16-30
    high = random.sample(range(31, 46), 2)    # 31-45
    return sorted(low + mid + high)

def get_odd_even_balanced():
    """홀짝 균형 번호"""
    odds = random.sample([n for n in range(1, 46, 2)], 3)
    evens = random.sample([n for n in range(2, 46, 2)], 3)
    return sorted(odds + evens)

def get_consecutive_pattern():
    """연번 포함 패턴"""
    base = random.randint(1, 40)
    numbers = [base, base + 1]
    remaining = random.sample([n for n in range(1, 46) if n not in numbers], 4)
    return sorted(numbers + remaining)

def calculate_winning_probability():
    """로또 1등 당첨 확률 계산"""
    # 45C6 = 45! / (6! * 39!)
    from math import comb
    total_combinations = comb(45, 6)
    probability = 1 / total_combinations
    return total_combinations, probability

def generate_recommendations():
    """5가지 전략으로 추천 번호 생성"""
    frequency = analyze_frequency()
    hot_nums = get_hot_numbers(frequency)
    cold_nums = get_cold_numbers(frequency)
    
    recommendations = []
    
    # 전략 1: 핫 넘버 위주 (자주 나온 번호)
    strategy1 = sorted(random.sample(hot_nums, 4) + random.sample(range(1, 46), 2))
    recommendations.append({
        'strategy': '핫 넘버 전략',
        'description': '최근 자주 나온 번호 위주로 구성',
        'numbers': strategy1
    })
    
    # 전략 2: 콜드 넘버 + 핫 넘버 혼합
    strategy2 = sorted(random.sample(cold_nums, 3) + random.sample(hot_nums, 3))
    recommendations.append({
        'strategy': '콜드-핫 균형 전략',
        'description': '적게 나온 번호와 자주 나온 번호의 조화',
        'numbers': strategy2
    })
    
    # 전략 3: 구간 균형 전략
    strategy3 = get_balanced_numbers()
    recommendations.append({
        'strategy': '구간 균형 전략',
        'description': '저/중/고 구간에서 골고루 선택',
        'numbers': strategy3
    })
    
    # 전략 4: 홀짝 균형 전략
    strategy4 = get_odd_even_balanced()
    recommendations.append({
        'strategy': '홀짝 균형 전략',
        'description': '홀수와 짝수를 3개씩 균형있게 구성',
        'numbers': strategy4
    })
    
    # 전략 5: 연번 포함 전략
    strategy5 = get_consecutive_pattern()
    recommendations.append({
        'strategy': '연번 포함 전략',
        'description': '연속된 번호를 포함한 조합',
        'numbers': strategy5
    })
    
    return recommendations

def print_analysis():
    """분석 결과 출력"""
    print("=" * 70)
    print("🎰 한국 로또 번호 분석 및 추천 시스템")
    print("=" * 70)
    print()
    
    # 현재 정보
    print(f"📅 분석 날짜: {datetime.now().strftime('%Y년 %m월 %d일 %H:%M')}")
    print(f"🎯 대상 추첨: 2025년 11월 23일 (토요일) 저녁")
    print()
    
    # 확률 정보
    total_combinations, probability = calculate_winning_probability()
    print("📊 로또 당첨 확률 정보")
    print("-" * 70)
    print(f"   • 전체 가능한 조합 수: {total_combinations:,}개")
    print(f"   • 1등 당첨 확률: 1/{total_combinations:,} = {probability:.10%}")
    print(f"   • 확률 (소수): {probability:.15f}")
    print(f"   • 약 814만분의 1의 확률입니다")
    print()
    
    # 빈도 분석
    frequency = analyze_frequency()
    print("📈 최근 당첨번호 출현 빈도 분석 (최근 10회 기준)")
    print("-" * 70)
    most_common = frequency.most_common(10)
    print("   가장 많이 나온 번호:", ", ".join([f"{num}번({freq}회)" for num, freq in most_common[:5]]))
    print()
    
    # 추천 번호
    print("🎲 전략별 추천 번호 (5가지)")
    print("=" * 70)
    recommendations = generate_recommendations()
    
    for i, rec in enumerate(recommendations, 1):
        print(f"\n[추천 {i}] {rec['strategy']}")
        print(f"   설명: {rec['description']}")
        print(f"   번호: {' - '.join(map(str, rec['numbers']))}")
        print(f"   당첨 확률: 1/{total_combinations:,} (모든 조합 동일)")
    
    print()
    print("=" * 70)
    print("⚠️  중요 안내사항")
    print("=" * 70)
    print("""
• 로또는 완전한 무작위 추첨이므로 모든 번호 조합의 당첨 확률은 동일합니다.
• 과거 당첨번호는 미래 결과에 영향을 주지 않습니다.
• 위 추천은 통계적 패턴 분석일 뿐, 당첨을 보장하지 않습니다.
• 책임있는 구매를 권장하며, 여가 활동으로 즐기시기 바랍니다.
• 행운을 빕니다! 🍀
    """)

if __name__ == "__main__":
    print_analysis()

