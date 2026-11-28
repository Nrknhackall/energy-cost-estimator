# Energy Cost Estimator

Estimate an energy bill from local tiered electricity rates using decimal arithmetic. Provide rates and limits from your own plan; this program does not fetch current tariffs and is not a utility bill or quote.

Tariff JSON example:

```json
{"fixed_charge":"5.00","tiers":[{"up_to_kwh":"120","rate":"0.10"},{"up_to_kwh":null,"rate":"0.20"}]}
```

```powershell
py -3.12 .\energy_cost_estimator.py .\tariff.json 180
py -3.12 -m unittest discover -s tests -v
```

Tiers are marginal bands in kWh. Limits must increase, with a final `null` limit for usage above the previous band. Enter charges in one currency; taxes and other adjustments are excluded.
