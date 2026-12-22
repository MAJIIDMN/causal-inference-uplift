# Data

## The real file: `data/raw/hillstrom.csv` (not committed)

```bash
make data
```

| | |
|---|---|
| What | 64,000 customers who had bought in the last twelve months, randomly sent a men's email, a women's email or nothing. Outcomes cover the next two weeks |
| Source used | `http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv` |
| Accessed | 2026-12-22 |
| Fallback | The gzip copy that scikit-uplift's `fetch_hillstrom` downloads; used only when the first source fails |
| Check | The SHA-256 of either download is pinned in causalkit. A file that differs is refused, and nothing is written before the check. `make data` also counts the rows and prints which source it used |
| Terms | Published by Kevin Hillstrom for a public analysis challenge. The file has no license text, so this repository links to it and does not redistribute it |

| Column | Meaning | Used as |
|---|---|---|
| `recency` | Months since the last purchase | covariate |
| `history` | Dollars spent in the past year | covariate |
| `history_segment` | `history` cut into seven bands | not used |
| `mens`, `womens` | Bought men's / women's products in the past year | covariate |
| `zip_code` | Urban, suburban (spelled `Surburban` in the file) or rural | covariate |
| `newbie` | New customer in the past twelve months | covariate |
| `channel` | Phone, web or both | covariate |
| `segment` | Which email, or none | treatment |
| `visit`, `conversion`, `spend` | Visited the site, bought, dollars spent in the two weeks after | outcomes |

## The sample: `data/sample/hillstrom.csv` (committed)

6,000 invented customers with the same columns, made by [`src/promo_uplift/sample.py`](../src/promo_uplift/sample.py). No row comes from the real file. The planted effects are larger than the real ones, so results on the sample test the code and say nothing about email campaigns. `make sample` rebuilds the file, and a test compares the two.
