# T24 AI Explorer

This is a local web app for deeply analyzing Temenos T24 Arrangement Architecture product exports and explaining them in simple business language.

## Run

```powershell
cd C:\Users\raksh\Desktop\Savings+Current\t24-ai-explorer
python .\app.py
```

Then open:

```text
http://127.0.0.1:8088
```

## What It Does

- Accepts one ZIP containing multiple products and nested folders.
- Recursively reads every valid JSON object in the archive.
- Groups records by the actual T24 `product` or `idComp1` value.
- Detects products such as `CURRENT.ACCOUNT` and `SAVINGS.ACCOUNT`.
- Analyzes catalog properties and every available property-condition file.
- Explains detailed rules such as dormancy periods, statuses, exceptions, closure rules, eligibility, statements, limits, tax, accounting, and balance handling.
- Shows feature cards, product briefs, comparisons, and a relationship explorer.
- Keeps uploaded ZIP contents in memory and does not extract them onto disk.

## ZIP Limits

- Maximum ZIP upload: 50 MB
- Maximum expanded content: 200 MB
- Maximum archive entries: 5,000
- Maximum individual entry: 5 MB
- Password-protected ZIP files are not supported

## Analysis Model

The local deterministic model in `t24_ai_model.py` parses, classifies, relates, and explains T24 product records. It provides structured facts suitable for a future LLM layer without depending on external services.
