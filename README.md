# Bank Marketing Analysis

![tests](https://github.com/MrMazen101/bank-marketing-analysis/actions/workflows/tests.yml/badge.svg)

A bank phoned 11,162 clients to offer a term deposit, and 47% said yes. This project looks at who they were.

![Comparing clients by job, earlier contact, month and age](docs/demo.gif)

## Findings

- **Earlier contact matters.** 67% of clients from an earlier campaign said yes, against 41% of new ones.
- **The youngest and oldest agree most often:** 77% of clients over 60 and 60% under 30, but only 40% in their forties.
- **Loans get in the way.** 37% of clients with a housing loan said yes, against 57% without one.
- **The busiest month was the worst.** May had the most calls (2,824) and the lowest success (33%). March, September,
  October and December were above 80%, with far fewer calls.
- **Long calls go with success, but do not explain it.** 85% of calls over 10 minutes ended in a deposit. Call length
  is only known afterwards, so it cannot help choose who to call.

These are patterns in the data, not proof of cause.

## Handling missing values

| Method | Clients kept | Deposit rate |
|---|---|---|
| Original data | 11,162 | 47.4% |
| Drop rows with missing values | 8,393 | 53.8% |
| **Fill with the median or most common value** | **11,162** | **47.4%** |

Dropping incomplete rows loses a quarter of the clients and makes the campaign look better than it was. Filling the
gaps avoids both.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py     # dashboard
python analysis.py       # print every table
```

## Tests

```bash
pip install pytest
pytest
```

## Data

A sample of the [Bank Marketing dataset](https://archive.ics.uci.edu/dataset/222/bank+marketing) (UCI), from a
Portuguese bank. The sample has about as many clients who said yes as no, so 47% is higher than in the real campaign.
