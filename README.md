# OpenPricing · 0.1.0

**[Try the live demo →](https://jessiemjmj.github.io/openpricing/)** · No sign-in. Move the AI mix slider to 25% to see when the quote turns unprofitable. Three fictional scenarios run in your browser.

Stress-test a flat price before you sign. [中文指南](README.zh-CN.md)

A synthetic AI workload shifts ten percentage points from a $1 tier to a $10 tier.
At the same $3.58 price, gross margin falls from **30.17% to 5.03%**.

## Run locally
Use Python 3.11+ in a virtual environment.

    python -m pip install -r requirements.txt
    python -m unittest
    python -m uvicorn api:app --port 8091

Or run `docker compose up --build`. Open http://127.0.0.1:8091 for Studio (Chinese UI)
or /docs for interactive API examples. Trusted local use only. No login or persistent storage.

## Try POST /quote or POST /export (XLSX)

```json
{"data":"segment,cost,usage,scenario\nA,1,600,500\nB,3,300,300\nC,10,100,200","mode":"margin","value":"30","group":""}
```

Use one currency and unit per UTF-8 CSV. Up to 5000 rows, 40 columns and 200000 characters.
Use nonnegative decimal inputs. Set group to any column name to quote groups independently.
Each group's usage and scenario totals must both be positive.
Weighted cost = sum(cost × usage) / sum(usage). Use margin (percent of sales),
markup (percent of cost), or fixed (positive unit price in cents or larger).
Calculated prices round up to cents. Scenario margin holds that price constant.
The pure Python entry point is engine.quote(list_of_row_dicts, mode, value, group).

All examples are fictional. Apache-2.0.
