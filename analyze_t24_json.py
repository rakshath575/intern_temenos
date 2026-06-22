import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
REPORT_PATH = ROOT / "t24_product_report.md"


PROPERTY_DESCRIPTIONS = {
    "ACCOUNTING": "Defines accounting and posting behaviour for the account product.",
    "ACTIVITY.CHARGES": "Defines fees or charges linked to account activities.",
    "ACTIVITY.MAPPING": "Maps business activities to product events or processing rules.",
    "AGENT.COMMISSION": "Defines commission handling for agents or introducers.",
    "ALERTS": "Defines alert or notification behaviour.",
    "BALANCE.AVAILABILITY": "Defines which balances are available for use.",
    "BALANCE.MAINTENANCE": "Defines balance maintenance rules, often currency-specific.",
    "CARDISSUEFEE": "Defines fee handling for issuing a card.",
    "CHARGE.OVERRIDE": "Defines whether normal charges can be overridden.",
    "CLOSURE": "Defines how the account can be closed.",
    "CONSTRAINT": "Defines restrictions or controls on the product.",
    "CRINTEREST": "Defines credit interest paid to the customer.",
    "CUSTOMER": "Defines customer-related requirements for the account.",
    "DORMANCY": "Defines inactive or dormant account behaviour.",
    "DRINTEREST": "Defines debit interest charged when the account is overdrawn.",
    "ELIGIBILITY": "Defines who is allowed to open or use this product.",
    "FACILITY": "Defines linked facility behaviour, usually for current account credit services.",
    "LIMIT": "Defines overdraft or limit rules.",
    "LIMITFEES": "Defines fees related to limits or overdrafts.",
    "MGMTFEE": "Defines management or periodic maintenance fees.",
    "OFFICERS": "Defines officer or relationship manager assignment.",
    "PAYFEES": "Defines payment-related fees.",
    "PAYOFF": "Defines payoff or settlement behaviour.",
    "PREFPRICING": "Defines preferential pricing rules.",
    "REWARDS.POINTS": "Defines reward points handling.",
    "SCHEDULE": "Defines scheduled processing such as interest or periodic charges.",
    "STATEMENT": "Defines account statement generation rules.",
    "TAX": "Defines tax handling for the product.",
}


CALC_DESCRIPTIONS = {
    "BUNDLEINTEREST": "Calculates interest for bundled balance behaviour.",
    "CHEQUEWD": "Counts cheque withdrawals.",
    "CRINTEREST": "Calculates credit interest on eligible balances.",
    "DRINTEREST": "Calculates debit interest on overdrawn balances.",
    "HIGHESTDEBIT": "Tracks the highest debit balance.",
    "MINBALFEE": "Calculates a fee when minimum balance rules are not met.",
    "TXNFEE": "Calculates transaction fees from transaction amounts.",
}


@dataclass
class Record:
    folder: str
    path: Path
    data: dict[str, Any]

    @property
    def is_catalog(self) -> bool:
        return "product" in self.data

    @property
    def component(self) -> str:
        return str(self.data.get("idComp2") or "PRODUCT.CATALOG")

    @property
    def currency(self) -> str:
        value = self.data.get("idComp3")
        if value:
            return str(value)
        currencies = self.data.get("currency") or []
        if isinstance(currencies, list):
            return ", ".join(str(item) for item in currencies)
        return str(currencies) if currencies else ""


def load_records() -> list[Record]:
    records: list[Record] = []
    for path in sorted(ROOT.glob("*/*")):
        if not path.is_file():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise SystemExit(f"Could not parse JSON in {path}: {exc}") from exc
        records.append(Record(path.parent.name, path, data))
    return records


def list_value(data: dict[str, Any], key: str) -> list[Any]:
    value = data.get(key)
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def catalog_properties(catalog: dict[str, Any]) -> list[str]:
    names = []
    for item in list_value(catalog, "Property"):
        if isinstance(item, dict) and item.get("property"):
            names.append(str(item["property"]))
    return names


def calc_properties(catalog: dict[str, Any]) -> list[dict[str, str]]:
    rows = []
    for item in list_value(catalog, "CalcProperty"):
        if isinstance(item, dict):
            rows.append({key: str(value) for key, value in item.items()})
    return rows


def describe_property(name: str) -> str:
    return PROPERTY_DESCRIPTIONS.get(name, "Product configuration section used by the T24 product setup.")


def describe_calc(name: str) -> str:
    return CALC_DESCRIPTIONS.get(name, "Calculation rule used by the product.")


def product_name(folder: str, records: list[Record]) -> str:
    for record in records:
        if record.folder == folder and record.is_catalog:
            return str(record.data.get("product", folder))
    return folder


def write_report(records: list[Record]) -> None:
    by_folder: dict[str, list[Record]] = defaultdict(list)
    for record in records:
        by_folder[record.folder].append(record)

    lines: list[str] = []
    lines.append("# T24 Product JSON Analysis Report")
    lines.append("")
    lines.append("This report explains the JSON files in business language. The files define T24 Arrangement Architecture account products and their product properties.")
    lines.append("")

    lines.append("## Executive Summary")
    for folder, folder_records in sorted(by_folder.items()):
        catalog = next((record for record in folder_records if record.is_catalog), None)
        product = str(catalog.data.get("product")) if catalog else folder
        description = ", ".join(str(item) for item in list_value(catalog.data, "description")) if catalog else ""
        currencies = ", ".join(str(item) for item in list_value(catalog.data, "currency")) if catalog else ""
        properties = catalog_properties(catalog.data) if catalog else []
        calcs = calc_properties(catalog.data) if catalog else []
        lines.append(f"- **{product}** ({description}): {len(folder_records)} files, {len(properties)} configured product properties, {len(calcs)} calculation rules, currencies: {currencies or 'not specified'}.")
    lines.append("")

    lines.append("## Product-by-Product Detail")
    for folder, folder_records in sorted(by_folder.items()):
        catalog = next((record for record in folder_records if record.is_catalog), None)
        if not catalog:
            continue
        data = catalog.data
        product = str(data.get("product"))
        lines.append(f"### {product}")
        lines.append("")
        lines.append(f"- Business name: {', '.join(str(item) for item in list_value(data, 'description'))}")
        lines.append(f"- Parent product: {data.get('parentProduct', 'not specified')}")
        lines.append(f"- Product group: {data.get('productGroup', 'not specified')}")
        lines.append(f"- Company code: {data.get('coCode', 'not specified')}")
        lines.append(f"- Supported currencies: {', '.join(str(item) for item in list_value(data, 'currency')) or 'not specified'}")
        lines.append("")

        lines.append("#### Main Features")
        for prop in catalog_properties(data):
            lines.append(f"- **{prop}**: {describe_property(prop)}")
        lines.append("")

        lines.append("#### Calculation Rules")
        for calc in calc_properties(data):
            calc_name = calc.get("calcProperty", "")
            source = calc.get("sourceType", "not specified")
            balance = calc.get("sourceBalance")
            balance_text = f", balance: {balance}" if balance else ""
            lines.append(f"- **{calc_name}**: {describe_calc(calc_name)} Source: {source}{balance_text}.")
        lines.append("")

        lines.append("#### JSON Files Belonging To This Product")
        for record in sorted(folder_records, key=lambda item: (item.component, item.path.name)):
            desc = ", ".join(str(item) for item in list_value(record.data, "description")) or "No description in file"
            currency = record.currency
            suffix = f", currency: {currency}" if currency else ""
            lines.append(f"- `{record.path.relative_to(ROOT)}`: {record.component} - {desc}{suffix}.")
        lines.append("")

    folders = sorted(by_folder)
    if len(folders) >= 2:
        lines.append("## Comparison")
        first, second = folders[:2]
        first_catalog = next(record for record in by_folder[first] if record.is_catalog)
        second_catalog = next(record for record in by_folder[second] if record.is_catalog)
        first_product = product_name(first, records)
        second_product = product_name(second, records)
        first_props = set(catalog_properties(first_catalog.data))
        second_props = set(catalog_properties(second_catalog.data))
        first_components = Counter(record.component for record in by_folder[first] if not record.is_catalog)
        second_components = Counter(record.component for record in by_folder[second] if not record.is_catalog)

        lines.append("")
        lines.append(f"- {first_product} has {len(first_props)} catalog properties; {second_product} has {len(second_props)}.")
        lines.append(f"- Properties only in {first_product}: {', '.join(sorted(first_props - second_props)) or 'none'}.")
        lines.append(f"- Properties only in {second_product}: {', '.join(sorted(second_props - first_props)) or 'none'}.")
        lines.append(f"- File components only in {first_product}: {', '.join(sorted(set(first_components) - set(second_components))) or 'none'}.")
        lines.append(f"- File components only in {second_product}: {', '.join(sorted(set(second_components) - set(first_components))) or 'none'}.")
        lines.append("")

    lines.append("## Layman Explanation")
    lines.append("")
    lines.append("Think of each product folder as a rulebook for one bank account type. The catalog file says what the account product is. The other files define separate rules, such as tax, statements, customer eligibility, dormancy, account closure, balance rules, fees, interest, and accounting.")
    lines.append("")
    lines.append("The current account setup is larger because it supports more currencies and includes limit/facility behaviour. The savings account setup is simpler and mainly focuses on savings behaviour such as credit interest, transaction fees, and minimum balance fees.")
    lines.append("")

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    records = load_records()
    write_report(records)
    print(f"Analyzed {len(records)} files")
    print(f"Report written to {REPORT_PATH}")


if __name__ == "__main__":
    main()
