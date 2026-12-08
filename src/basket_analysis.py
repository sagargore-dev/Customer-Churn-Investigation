import math
import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import association_rules
from scipy.sparse import csc_matrix, csr_matrix, triu

EMPTY_ITEMSETS_COLS = ["support", "itemsets"]
EMPTY_RULES_COLS = ["antecedents", "consequents", "support", "confidence", "lift"]


def build_basket_matrix(df: pd.DataFrame, max_orders: int | None = None) -> pd.DataFrame:
    """Build an invoice-by-product sparse boolean matrix, deduplicating items per invoice."""
    if df.empty:
        return pd.DataFrame()
    work = df[["InvoiceNo", "StockCode"]].dropna().drop_duplicates()
    if work.empty:
        return pd.DataFrame()
    if max_orders and work["InvoiceNo"].nunique() > max_orders:
        keep = sorted(work["InvoiceNo"].unique())[:max_orders]
        work = work[work["InvoiceNo"].isin(keep)]
    inv_cat = pd.Categorical(work["InvoiceNo"])
    sku_cat = pd.Categorical(work["StockCode"])
    matrix = csr_matrix(
        (np.ones(len(work), dtype=bool), (inv_cat.codes, sku_cat.codes)),
        shape=(len(inv_cat.categories), len(sku_cat.categories)),
    )
    return pd.DataFrame.sparse.from_spmatrix(
        matrix,
        index=inv_cat.categories,
        columns=sku_cat.categories,
    )


def _pair_rules_frame(
    skus: list[str],
    c1: np.ndarray,
    rows: np.ndarray,
    cols: np.ndarray,
    counts: np.ndarray,
    n_orders: int,
    min_confidence: float,
    min_lift: float,
) -> pd.DataFrame:
    """Compute directional pair association rules vectorized without enumerating higher-order sets."""
    if len(rows) == 0:
        return pd.DataFrame(columns=EMPTY_RULES_COLS)
    ant_idx = np.concatenate([rows, cols])
    con_idx = np.concatenate([cols, rows])
    pair_cnt = np.concatenate([counts, counts]).astype(np.float64)
    ant_cnt = c1[ant_idx].astype(np.float64)
    con_cnt = c1[con_idx].astype(np.float64)

    support = pair_cnt / n_orders
    confidence = pair_cnt / ant_cnt
    lift = (pair_cnt * n_orders) / (ant_cnt * con_cnt)

    keep = (confidence >= min_confidence) & (lift >= min_lift)
    if not np.any(keep):
        return pd.DataFrame(columns=EMPTY_RULES_COLS)

    ant_idx = ant_idx[keep]
    con_idx = con_idx[keep]
    rules = pd.DataFrame(
        {
            "antecedents": [skus[i] for i in ant_idx],
            "consequents": [skus[i] for i in con_idx],
            "support": support[keep],
            "confidence": confidence[keep],
            "lift": lift[keep],
        }
    )
    return rules.sort_values(["lift", "confidence", "support"], ascending=False).reset_index(drop=True)


def _mine_triples(
    x_csr: csr_matrix,
    skus: list[str],
    rows2: np.ndarray,
    cols2: np.ndarray,
    min_count: int,
    n_orders: int,
) -> list[tuple[float, frozenset[str]]]:
    """Find frequent 3-itemsets by intersecting sparse columns on triangles of frequent pairs."""
    adj: dict[int, set[int]] = {}
    for r, c in zip(rows2, cols2):
        adj.setdefault(int(r), set()).add(int(c))

    triangles: list[tuple[int, int, int]] = []
    for u, nbrs in adj.items():
        nbr_list = sorted(nbrs)
        for idx_v, v in enumerate(nbr_list):
            v_nbrs = adj.get(v)
            if not v_nbrs:
                continue
            for w in nbr_list[idx_v + 1 :]:
                if w in v_nbrs:
                    triangles.append((u, v, w))

    if not triangles:
        return []

    x_csc = csc_matrix(x_csr)
    col_sets = [set(x_csc.indices[x_csc.indptr[i] : x_csc.indptr[i + 1]]) for i in range(len(skus))]
    triples: list[tuple[float, frozenset[str]]] = []
    for u, v, w in triangles:
        cnt = len(col_sets[u] & col_sets[v] & col_sets[w])
        if cnt >= min_count:
            triples.append((float(cnt) / n_orders, frozenset((skus[u], skus[v], skus[w]))))
    return triples


def mine_association_rules(
    df: pd.DataFrame,
    min_support: float = 0.01,
    min_confidence: float = 0.2,
    min_lift: float = 1.0,
    max_orders: int = 25000,
    max_len: int = 3,
    max_pair_candidates_for_triples: int = 3500,
):
    """Mine frequent itemsets (up to 3 items) and association rules using sparse co-occurrence."""
    basket = build_basket_matrix(df, max_orders=max_orders)
    if basket.empty or basket.shape[0] < 2 or basket.shape[1] < 2:
        return pd.DataFrame(columns=EMPTY_ITEMSETS_COLS), pd.DataFrame(columns=EMPTY_RULES_COLS), basket

    n_orders = basket.shape[0]
    min_count = max(2, int(math.ceil(min_support * n_orders)))

    x_full = basket.sparse.to_coo().tocsr().astype(np.int32)
    c1_full = np.asarray(x_full.sum(axis=0)).ravel()
    freq_idx = np.where(c1_full >= min_count)[0]
    if len(freq_idx) < 2:
        return pd.DataFrame(columns=EMPTY_ITEMSETS_COLS), pd.DataFrame(columns=EMPTY_RULES_COLS), basket

    x_freq = x_full[:, freq_idx]
    skus = [str(basket.columns[i]) for i in freq_idx]
    c1 = c1_full[freq_idx]

    records: list[tuple[float, frozenset[str]]] = [
        (float(c1[i]) / n_orders, frozenset((skus[i],))) for i in range(len(skus))
    ]

    co_matrix = triu(x_freq.T @ x_freq, k=1).tocoo()
    mask2 = co_matrix.data >= min_count
    rows2, cols2, vals2 = co_matrix.row[mask2], co_matrix.col[mask2], co_matrix.data[mask2]
    for r, c, v in zip(rows2, cols2, vals2):
        records.append((float(v) / n_orders, frozenset((skus[r], skus[c]))))

    if len(rows2) == 0:
        itemsets = pd.DataFrame(records, columns=EMPTY_ITEMSETS_COLS)
        return itemsets, pd.DataFrame(columns=EMPTY_RULES_COLS), basket

    # For very dense low-support regimes (>3500 frequent pairs), stay at pair rules to keep UI sub-2s.
    if max_len < 3 or len(rows2) > max_pair_candidates_for_triples:
        itemsets = pd.DataFrame(records, columns=EMPTY_ITEMSETS_COLS)
        rules = _pair_rules_frame(skus, c1, rows2, cols2, vals2, n_orders, min_confidence, min_lift)
        return itemsets, rules, basket

    records.extend(_mine_triples(x_freq, skus, rows2, cols2, min_count, n_orders))
    itemsets = pd.DataFrame(records, columns=EMPTY_ITEMSETS_COLS)
    rules = association_rules(itemsets, metric="confidence", min_threshold=min_confidence)
    if rules.empty:
        return itemsets, pd.DataFrame(columns=EMPTY_RULES_COLS), basket

    rules = rules[rules["lift"] >= min_lift].copy()
    if rules.empty:
        return itemsets, pd.DataFrame(columns=EMPTY_RULES_COLS), basket

    rules["antecedents"] = rules["antecedents"].apply(lambda x: ", ".join(map(str, sorted(x))))
    rules["consequents"] = rules["consequents"].apply(lambda x: ", ".join(map(str, sorted(x))))
    rules = rules.sort_values(["lift", "confidence", "support"], ascending=False).reset_index(drop=True)
    return itemsets, rules, basket
