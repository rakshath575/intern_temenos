# intern_temenos

AI-style local analyzer for Temenos T24 Arrangement Architecture product JSON exports.

## Run the Web App

```powershell
cd t24-ai-explorer
python .\app.py
```

Open:

```text
http://127.0.0.1:8088
```

## Main Features

- Upload one ZIP containing T24 JSON product exports.
- Recursively analyze all valid JSON records inside the ZIP.
- Group records by T24 `product` or `idComp1`.
- Generate layman-friendly product explanations.
- Show feature cards with detailed setup conditions.
- Show relationship maps between product features.
- Compare detected products.

## Included Sample Data

The repository includes sample `currentaccount` and `savingsaccount` folders so the app can run immediately without an uploaded ZIP.
