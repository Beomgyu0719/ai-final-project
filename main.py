# -*- coding: utf-8 -*-
"""기록 CSV를 읽어 분류별로 묶어 보는 프로그램."""

import csv
import os
import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 분류 is None or 분류.strip() == "":
            continue

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """한 번의 반복으로 분류별 합계, 건수, 최댓값을 계산한다."""
    통계 = {}
    전체합 = 0

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 통계:
            통계[분류] = [0, 0, 값]

        통계[분류][0] += 값
        통계[분류][1] += 1

        if 값 > 통계[분류][2]:
            통계[분류][2] = 값

        전체합 += 값

    return 통계, 전체합


def 표_찍기(제목, 통계, 기준, 단위):
    """통계 자료를 기준에 따라 정렬해서 출력한다."""
    print()
    print(제목)

    for 분류 in sorted(통계, key=lambda k: -통계[k][기준]):
        값 = 통계[분류][기준]
        print("  %-12s %10s %s" % (
            분류, format(값, ","), 단위
        ))


def 분석하고_출력하기(남김, 설정):
    """분류별 통계와 전체 평균을 화면에 출력한다."""
    단위 = 설정["단위"]

    통계, 전체합 = 묶기(남김)

    표_찍기("[분류별 합계]", 통계, 0, 단위)
    표_찍기("[분류별 건수]", 통계, 1, "건")
    표_찍기("[분류별 최댓값]", 통계, 2, 단위)

    print()
    if len(남김) > 0:
        print("전체 평균: %.1f %s" % (
            전체합 / len(남김), 단위
        ))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def CSV로_저장하기(통계):
    """분류별 분석 결과를 CSV 파일로 저장한다."""
    os.makedirs("results", exist_ok=True)

    with open("results/category_summary.csv", "w",
              encoding="utf-8-sig", newline="") as 파일:
        writer = csv.writer(파일)
        writer.writerow(["음식 종류", "합계", "건수", "최댓값"])

        for 분류, 값 in sorted(통계.items()):
            writer.writerow([분류, 값[0], 값[1], 값[2]])

    print("\n분석 결과를 results/category_summary.csv에 저장했습니다.")


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())
    ))

    분석하고_출력하기(남김, 설정)
    통계, 전체합 = 묶기(남김)
    CSV로_저장하기(통계)


if __name__ == "__main__":
    main()
