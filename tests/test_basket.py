import pandas as pd
import pytest
from src.basket_analysis import build_basket_matrix, mine_association_rules


def test_basket_matrix_deduplicates_product_per_invoice():
    df = pd.DataFrame({"InvoiceNo": ["1", "1", "1", "2"], "StockCode": ["A", "A", "B", "B"]})
    matrix = build_basket_matrix(df)
    assert matrix.shape == (2, 2)
    assert bool(matrix.loc["1", "A"])
    assert bool(matrix.loc["1", "B"])
    assert not bool(matrix.loc["2", "A"])


def test_mine_association_rules_returns_expected_metrics():
    rows = [
        ("1", "A"), ("1", "B"), ("1", "C"),
        ("2", "A"), ("2", "B"), ("2", "C"),
        ("3", "A"), ("3", "B"),
        ("4", "D"),
    ]
    df = pd.DataFrame(rows, columns=["InvoiceNo", "StockCode"])
    itemsets, rules, basket = mine_association_rules(
        df, min_support=0.5, min_confidence=0.6, min_lift=1.0
    )
    assert basket.shape == (4, 4)
    assert not itemsets.empty
    assert not rules.empty
    ab = rules[(rules["antecedents"] == "A") & (rules["consequents"] == "B")].iloc[0]
    assert ab["support"] == pytest.approx(0.75)
    assert ab["confidence"] == pytest.approx(1.0)
    assert ab["lift"] == pytest.approx(4 / 3)


def test_mine_association_rules_handles_large_single_basket_at_low_support():
    # Regression guard: 1 large invoice with 40 items + 1 tiny invoice at min_support=0.001 must not hang
    rows = [("1", f"SKU_{i}") for i in range(40)] + [("2", "OTHER")]
    df = pd.DataFrame(rows, columns=["InvoiceNo", "StockCode"])
    itemsets, rules, basket = mine_association_rules(
        df, min_support=0.001, min_confidence=0.2, min_lift=1.0
    )
    assert basket.shape == (2, 41)
    assert rules.empty


def test_mine_association_rules_pairwise_fallback_matches_metrics():
    rows = [
        ("1", "A"), ("1", "B"),
        ("2", "A"), ("2", "B"),
        ("3", "A"),
        ("4", "C"),
    ]
    df = pd.DataFrame(rows, columns=["InvoiceNo", "StockCode"])
    _, rules, _ = mine_association_rules(
        df,
        min_support=0.5,
        min_confidence=0.5,
        min_lift=1.0,
        max_pair_candidates_for_triples=0,
    )
    ab = rules[(rules["antecedents"] == "A") & (rules["consequents"] == "B")].iloc[0]
    assert ab["support"] == pytest.approx(0.5)
    assert ab["confidence"] == pytest.approx(2 / 3)
    assert ab["lift"] == pytest.approx(4 / 3)
