
import pytest
import main
import config

설정 = config.설정()


def 주문행(금액, 음식종류="치킨"):
    return {
        "날짜": "2026-11-26",
        "음식종류": 음식종류,
        "금액": 금액
    }


def test_정상적인_주문은_분석에_포함된다():
    남김, 버림 = main.정제([주문행("15000")], 설정)

    assert 남김 == [("2026-11-26", "치킨", 15000)]
    assert sum(버림.values()) == 0


def test_빈_금액은_제외된다():
    남김, 버림 = main.정제([주문행("")], 설정)

    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


def test_숫자가_아닌_금액은_제외된다():
    남김, 버림 = main.정제([주문행("만원")], 설정)

    assert 남김 == []
    assert 버림["숫자가 아님"] == 1


@pytest.mark.parametrize("금액,포함여부", [
    ("79999", True),
    ("80000", True),
    ("80001", False),
    ("-1", False),
])
def test_금액의_경계값을_정확히_처리한다(금액, 포함여부):
    남김, 버림 = main.정제([주문행(금액)], 설정)

    assert (len(남김) == 1) == 포함여부
def test_음식종류가_비어_있으면_제외된다():
    남김, 버림 = main.정제(
        [주문행("15000", 음식종류="")],
        설정
    )

    assert 남김 == []
def test_분류별_분석결과를_CSV로_저장한다(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    통계 = {
        "치킨": [30000, 2, 20000],
        "중식": [50000, 3, 30000]
    }

    main.CSV로_저장하기(통계)

    파일경로 = tmp_path / "results" / "category_summary.csv"

    with open(파일경로, encoding="utf-8-sig", newline="") as 파일:
        import csv
        결과 = list(csv.reader(파일))

    assert 결과[0] == ["음식 종류", "합계", "건수", "최댓값"]
    assert ["중식", "50000", "3", "30000"] in 결과
    assert ["치킨", "30000", "2", "20000"] in 결과
