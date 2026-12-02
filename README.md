# Brazil Central Bank (BCB) Macro & FX Intelligence Scraper

Apify Python Actor (`apify>=4.0.0`) that fetches official macroeconomic series and FX reference rates directly from **Banco Central do Brasil (SGS API)** with structured period-over-period comparisons.

## Supported Indicators
- `SELIC` (`432`): SELIC Target Interest Rate (`% a.a.`)
- `IPCA` (`433`): Broad National Consumer Price Index (`% a.m.`)
- `CDI` (`12`): Daily Interbank Deposit Rate (`% a.d.`)
- `USD_PTAX` (`1`): US Dollar Official PTAX Sell Rate (`BRL`)
- `EUR_PTAX` (`21619`): Euro Official PTAX Sell Rate (`BRL`)
- `IGPM` (`189`): General Market Price Index (`% a.m.`)

## Local Dry-Run & Tests
```bash
pip install -r requirements.txt
python -m src --dry-run
pytest -q
```
