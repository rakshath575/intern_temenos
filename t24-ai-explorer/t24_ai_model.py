import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any


APP_FOLDER_NAME = "t24-ai-explorer"


PROPERTY_EXPLANATIONS = {
    "ACCOUNTING": ("Accounting", "Tells the bank system which internal accounts and posting rules to use when money moves."),
    "ACCREPORTING": ("Account reporting", "Controls extra reporting information for the account."),
    "ACTIVITY.CHARGES": ("Activity charges", "Defines charges for actions such as payments, withdrawals, or account events."),
    "ACTIVITY.MAPPING": ("Transaction mapping", "Connects customer actions to the correct system activity."),
    "AGENT.COMMISSION": ("Agent commission", "Defines commission rules if an agent or introducer is involved."),
    "ALERTS": ("Alerts", "Controls notifications or alerts linked to the account."),
    "ARRANGEMENT.RULES": ("Arrangement rules", "Controls general account arrangement behaviour."),
    "BALANCE": ("Balance rules", "Defines how balances are handled by the product."),
    "BALANCE.AVAILABILITY": ("Available balance", "Defines what money is available for the customer to use."),
    "BALANCE.MAINTENANCE": ("Balance maintenance", "Controls balance setup and balance behaviour, often separately for each currency."),
    "BUNDLEINTEREST": ("Bundle interest", "Calculates interest for bundled or combined balance behaviour."),
    "CARDISSUEFEE": ("Card issue fee", "Defines fees for issuing a card."),
    "CHARGE.OVERRIDE": ("Charge override", "Controls whether normal charges can be changed or waived."),
    "CHEQUEWD": ("Cheque withdrawals", "Counts or controls cheque withdrawals."),
    "CLOSURE": ("Account closure", "Defines what happens when the account is closed."),
    "CLOSUREFEE": ("Closure fee", "Defines charges applied when closing the account."),
    "CONSTRAINT": ("Restrictions", "Defines product restrictions and controls."),
    "CRINTEREST": ("Credit interest", "Defines interest paid to the customer when the account has money."),
    "CUSTOMER": ("Customer rules", "Defines customer details or customer checks needed for the account."),
    "DORCLOSEADVFEE": ("Dormant closure advice fee", "Defines fee behaviour around dormant account closure advice."),
    "DORMANCY": ("Dormancy", "Defines when an inactive account becomes dormant and how it is handled."),
    "DORMANCYFEE": ("Dormancy fee", "Defines fees for inactive or dormant accounts."),
    "DRINTEREST": ("Debit interest", "Defines interest charged when the account goes negative or uses overdraft."),
    "ELIGIBILITY": ("Eligibility", "Defines who is allowed to open or use the account."),
    "FACILITY": ("Facility", "Defines extra banking facilities, usually linked to current account credit or overdraft services."),
    "HIGHESTDEBIT": ("Highest debit", "Tracks the highest negative balance for charging or monitoring."),
    "INFCRINTEREST": ("Informational credit interest", "Tracks credit interest information used for posting or reporting."),
    "INFDRINTEREST": ("Informational debit interest", "Tracks debit interest information used for posting or reporting."),
    "LIMIT": ("Overdraft limit", "Defines account limit or overdraft rules."),
    "LIMITFEES": ("Limit fees", "Defines fees related to account limits or overdrafts."),
    "MESSAGING": ("Messaging", "Controls product messages and communication behaviour."),
    "MGMTFEE": ("Management fee", "Defines periodic account maintenance or management fees."),
    "MINBALFEE": ("Minimum balance fee", "Defines charges when the customer does not keep enough balance."),
    "NSFREVERSALFEES": ("NSF reversal fees", "Defines charges for reversing insufficient-funds events."),
    "OFFICERS": ("Officer assignment", "Defines officer or relationship manager information."),
    "PAYFEES": ("Payment fees", "Defines charges for payments."),
    "PAYOFF": ("Payoff", "Defines settlement or payoff behaviour."),
    "PENALINT": ("Penalty interest", "Defines penalty interest posting behaviour."),
    "PERIODICCHARGES": ("Periodic charges", "Defines repeating charges applied on a schedule."),
    "PREFPRICING": ("Preferential pricing", "Defines special pricing rules for selected customers or conditions."),
    "PRESENTATION": ("Presentation", "Controls display or presentation-related product behaviour."),
    "PRICINGADJUSTMENT": ("Pricing adjustment", "Defines adjustments to standard pricing."),
    "PRODUCT.QUALIFIER.RULES": ("Product qualifier rules", "Defines conditions that qualify the account for product rules."),
    "REWARDS.POINTS": ("Rewards", "Defines reward points behaviour."),
    "RETURNFEES": ("Return fees", "Defines charges for returned payments or failed items."),
    "SCHEDULE": ("Schedule", "Defines scheduled processing such as monthly fees or interest runs."),
    "STATEMENT": ("Statements", "Defines account statement rules."),
    "TAX": ("Tax", "Defines tax handling for the account."),
    "TXNFEE": ("Transaction fee", "Defines charges based on transactions."),
    "OVDLIMITFEES": ("Overdrawn limit fees", "Defines posting behaviour for overdrawn-limit fees."),
    "UTLLIMITFEES": ("Utilised limit fees", "Defines posting behaviour for used-limit fees."),
}

FEATURE_CATEGORIES = {
    "Who can use it": {"ELIGIBILITY", "CUSTOMER", "OFFICERS", "PRODUCT.QUALIFIER.RULES"},
    "Money and balance": {"BALANCE", "BALANCE.AVAILABILITY", "BALANCE.MAINTENANCE", "CRINTEREST", "DRINTEREST", "BUNDLEINTEREST", "HIGHESTDEBIT"},
    "Fees and charges": {"MGMTFEE", "TXNFEE", "MINBALFEE", "PAYFEES", "LIMITFEES", "CARDISSUEFEE", "PERIODICCHARGES", "CLOSUREFEE", "DORMANCYFEE", "RETURNFEES", "NSFREVERSALFEES", "DORCLOSEADVFEE"},
    "Customer services": {"STATEMENT", "ALERTS", "MESSAGING", "REWARDS.POINTS", "CHEQUEWD", "FACILITY", "LIMIT"},
    "Controls and closing": {"TAX", "CONSTRAINT", "CHARGE.OVERRIDE", "DORMANCY", "CLOSURE", "PAYOFF", "ACCOUNTING", "ACTIVITY.MAPPING", "ACTIVITY.CHARGES"},
}

IMPACT_TEXT = {
    "ELIGIBILITY": "This decides whether the customer can open or use the product.",
    "CUSTOMER": "This keeps the customer information the bank needs before the product can run properly.",
    "OFFICERS": "This decides which bank officer or relationship manager is connected to the customer.",
    "CRINTEREST": "This can give the customer interest when they keep money in the product.",
    "DRINTEREST": "This can charge the customer interest when the balance is negative or credit is used.",
    "BUNDLEINTEREST": "This handles interest when more than one balance is considered together.",
    "HIGHESTDEBIT": "This helps the bank monitor the largest amount owed during a period.",
    "BALANCE.AVAILABILITY": "This decides how much money the customer is allowed to use.",
    "BALANCE.MAINTENANCE": "This keeps balance rules correct for each supported currency.",
    "MGMTFEE": "This can apply a regular maintenance fee.",
    "TXNFEE": "This can apply charges when the customer performs transactions.",
    "MINBALFEE": "This can charge the customer if the required minimum balance is not maintained.",
    "PAYFEES": "This can apply payment-related charges.",
    "LIMITFEES": "This can apply fees linked to an overdraft or account limit.",
    "CARDISSUEFEE": "This can charge for issuing a card.",
    "STATEMENT": "This controls the account statement the customer receives.",
    "ALERTS": "This controls alerts or notifications for the customer.",
    "REWARDS.POINTS": "This can give reward points based on product behaviour.",
    "LIMIT": "This allows an overdraft or limit-style setup.",
    "FACILITY": "This supports extra banking facilities, usually for current account credit services.",
    "TAX": "This makes sure taxes are handled when the product needs them.",
    "DORMANCY": "This controls what happens when the customer stops using the product.",
    "CLOSURE": "This controls the steps to close the product.",
    "PAYOFF": "This controls final settlement when the product is paid off or closed.",
    "ACCOUNTING": "This sends money movements to the right internal bank books.",
}


CALC_EXPLANATIONS = {
    "BUNDLEINTEREST": "Calculates interest using bundled balance behaviour.",
    "CHEQUEWD": "Counts cheque withdrawals.",
    "CRINTEREST": "Calculates credit interest paid to the customer.",
    "DRINTEREST": "Calculates debit interest charged to the customer.",
    "HIGHESTDEBIT": "Finds the highest negative balance.",
    "MINBALFEE": "Calculates minimum balance charges.",
    "TXNFEE": "Calculates transaction fees.",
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
        if self.data.get("idComp3"):
            return str(self.data["idComp3"])
        currency = self.data.get("currency")
        if isinstance(currency, list):
            return ", ".join(str(item) for item in currency)
        return str(currency or "")


class T24JsonModel:
    """Deterministic analysis model for T24 AA product JSON records."""

    def __init__(self, data_root: Path):
        self.data_root = data_root.resolve()

    def analyze(self) -> dict[str, Any]:
        records = self._load_records()
        return self._analyze_records(records)

    def analyze_uploaded_files(self, files: list[dict[str, Any]]) -> dict[str, Any]:
        records = []
        for index, item in enumerate(files, 1):
            data = item.get("data")
            if not isinstance(data, dict):
                continue
            path_text = str(item.get("path") or item.get("name") or f"uploaded-{index}.json")
            folder = self._product_key(path_text, data)
            records.append(Record(folder, Path(path_text), data))
        return self._analyze_records(records)

    def _analyze_records(self, records: list[Record]) -> dict[str, Any]:
        products = self._products(records)
        return {
            "summary": self._summary(records, products),
            "products": products,
            "comparison": self._comparison(products),
            "dictionary": self._dictionary(products),
        }

    def _load_records(self) -> list[Record]:
        records = []
        for path in sorted(self.data_root.rglob("*")):
            if not path.is_file() or APP_FOLDER_NAME in path.parts:
                continue
            if path.suffix.lower() in {".py", ".md", ".html", ".css", ".js"}:
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8-sig"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                continue
            if not isinstance(data, dict):
                continue
            records.append(Record(self._product_key(str(path), data), path, data))
        return records

    def _product_key(self, path_text: str, data: dict[str, Any]) -> str:
        if data.get("product"):
            return str(data["product"]).strip().upper()
        if data.get("idComp1"):
            return str(data["idComp1"]).strip().upper()
        normalized = path_text.replace("\\", "/").strip("/")
        parts = [part for part in normalized.split("/") if part]
        if len(parts) > 1:
            return parts[-2].upper()
        return "UPLOADED"

    def _products(self, records: list[Record]) -> list[dict[str, Any]]:
        by_folder: dict[str, list[Record]] = defaultdict(list)
        for record in records:
            by_folder[record.folder].append(record)

        products = []
        for folder, folder_records in sorted(by_folder.items()):
            catalog = next((record for record in folder_records if record.is_catalog), None)
            if not catalog:
                continue
            data = catalog.data
            properties = self._catalog_properties(data)
            calculations = self._catalog_calculations(data)
            components = Counter(record.component for record in folder_records if not record.is_catalog)
            currencies = self._list_value(data, "currency")
            features = [self._feature(prop) for prop in properties]
            feature_cards = self._feature_cards(data, properties, folder_records)
            files = [self._file_detail(record) for record in sorted(folder_records, key=lambda item: (item.component, item.path.name))]

            products.append({
                "folder": folder,
                "product": str(data.get("product", folder)),
                "simpleName": self._simple_name(str(data.get("product", folder))),
                "businessName": self._join(data, "description") or folder,
                "parentProduct": data.get("parentProduct", ""),
                "productGroup": data.get("productGroup", ""),
                "companyCode": data.get("coCode", ""),
                "currencies": currencies,
                "fileCount": len(folder_records),
                "propertyCount": len(properties),
                "calculationCount": len(calculations),
                "plainSummary": self._plain_product_summary(data, properties, calculations, currencies),
                "customerStory": self._customer_story(str(data.get("product", folder)), properties, calculations, currencies),
                "productBrief": self._product_brief(data, properties, calculations, currencies, folder_records),
                "laymanSections": self._layman_sections(properties),
                "features": features,
                "featureCards": feature_cards,
                "calculations": calculations,
                "componentCounts": dict(sorted(components.items())),
                "files": files,
            })
        return products

    def _summary(self, records: list[Record], products: list[dict[str, Any]]) -> dict[str, Any]:
        total_features = sum(product["propertyCount"] for product in products)
        total_calcs = sum(product["calculationCount"] for product in products)
        return {
            "totalFiles": len(records),
            "totalProducts": len(products),
            "totalFeatures": total_features,
            "totalCalculations": total_calcs,
            "plain": (
                f"The tool found {len(products)} banking products and turned their setup into simple business explanations. "
                f"It recognized {total_features} product rules and {total_calcs} automatic calculations."
            ),
        }

    def _comparison(self, products: list[dict[str, Any]]) -> dict[str, Any]:
        if len(products) < 2:
            return {"available": False}

        left, right = products[0], products[1]
        left_features = {feature["code"] for feature in left["features"]}
        right_features = {feature["code"] for feature in right["features"]}
        left_files = set(left["componentCounts"])
        right_files = set(right["componentCounts"])

        return {
            "available": True,
            "leftProduct": left["product"],
            "rightProduct": right["product"],
            "leftOnlyFeatures": sorted(left_features - right_features),
            "rightOnlyFeatures": sorted(right_features - left_features),
            "sharedFeatures": sorted(left_features & right_features),
            "leftOnlyFileTypes": sorted(left_files - right_files),
            "rightOnlyFileTypes": sorted(right_files - left_files),
            "plain": self._comparison_plain(left, right, left_features, right_features),
        }

    def _dictionary(self, products: list[dict[str, Any]]) -> list[dict[str, str]]:
        seen = set()
        rows = []
        for product in products:
            for feature in product["features"]:
                if feature["code"] in seen:
                    continue
                seen.add(feature["code"])
                rows.append(feature)
        return sorted(rows, key=lambda item: item["code"])

    def _catalog_properties(self, data: dict[str, Any]) -> list[str]:
        properties = []
        for item in self._list_value(data, "Property"):
            if isinstance(item, dict) and item.get("property"):
                properties.append(str(item["property"]))
        return properties

    def _catalog_calculations(self, data: dict[str, Any]) -> list[dict[str, str]]:
        calculations = []
        for item in self._list_value(data, "CalcProperty"):
            if not isinstance(item, dict):
                continue
            name = str(item.get("calcProperty", "UNKNOWN"))
            source = str(item.get("sourceType", "not specified"))
            balance = str(item.get("sourceBalance", ""))
            calculations.append({
                "code": name,
                "title": PROPERTY_EXPLANATIONS.get(name, (self._humanize(name), ""))[0],
                "sourceType": source,
                "sourceBalance": balance,
                "explanation": CALC_EXPLANATIONS.get(name, "Calculation rule used by the banking product."),
            })
        return calculations

    def _feature(self, code: str) -> dict[str, str]:
        title, explanation = PROPERTY_EXPLANATIONS.get(code, (self._humanize(code), "Product rule used by the T24 account setup."))
        return {"code": code, "title": title, "explanation": explanation}

    def _feature_cards(
        self,
        catalog: dict[str, Any],
        properties: list[str],
        folder_records: list[Record],
    ) -> list[dict[str, Any]]:
        catalog_rules = self._catalog_property_rules(catalog)
        records_by_component: dict[str, list[Record]] = defaultdict(list)
        for record in folder_records:
            if not record.is_catalog:
                records_by_component[record.component].append(record)

        cards = []
        for code in properties:
            feature = self._feature(code)
            related_records = records_by_component.get(code, [])
            currencies = sorted({record.currency for record in related_records if record.currency})
            notes = self._setup_notes(related_records)
            cards.append({
                "code": code,
                "title": feature["title"],
                "category": self._feature_category(code),
                "meaning": feature["explanation"],
                "customerImpact": IMPACT_TEXT.get(code, f"This is part of how the product behaves for customers and bank operations."),
                "condition": self._condition_text(code, catalog_rules.get(code, [])),
                "currencyText": ", ".join(currencies) if currencies else "Applies at product level",
                "setupNotes": notes,
                "deepDetails": self._deep_details(code, related_records),
            })
        return sorted(cards, key=lambda item: (item["category"], item["title"]))

    def _catalog_property_rules(self, catalog: dict[str, Any]) -> dict[str, list[dict[str, str]]]:
        rules: dict[str, list[dict[str, str]]] = defaultdict(list)
        for item in self._list_value(catalog, "Property"):
            if not isinstance(item, dict) or not item.get("property"):
                continue
            prop = str(item["property"])
            for linked in self._list_value(item, "PrdProperty"):
                if isinstance(linked, dict):
                    extra = {
                        str(key): str(value)
                        for key, value in linked.items()
                        if key not in {"prdProperty", "arrLink"}
                    }
                    rules[prop].append({
                        "rule": str(linked.get("prdProperty", "")),
                        "tracking": str(linked.get("arrLink", "")),
                        "extra": extra,
                    })
        return rules

    def _condition_text(self, code: str, rules: list[dict[str, str]]) -> str:
        if not rules:
            return "This feature is enabled as part of the product setup."
        phrases = []
        for rule in rules[:3]:
            rule_name = self._friendly_rule_name(rule["rule"])
            tracking = rule["tracking"]
            timing = self._rule_timing_text(rule)
            extra = self._rule_extra_text(rule)
            if tracking == "TRACKING":
                phrases.append(f"{timing} customer-level changes are allowed using the '{rule_name}' rule{extra}.")
            elif tracking == "NON.TRACKING":
                phrases.append(f"{timing} this product uses the standard '{rule_name}' rule{extra}.")
            else:
                phrases.append(f"{timing} this product uses the '{rule_name}' rule{extra}.")
        if len(rules) > 3:
            phrases.append(f"{len(rules) - 3} more linked rules are also configured.")
        return " ".join(phrases)

    def _rule_timing_text(self, rule: dict[str, Any]) -> str:
        extra = rule.get("extra")
        if not isinstance(extra, dict):
            return "From account opening,"
        effective = extra.get("effective")
        if effective:
            return f"After {self._period_text(str(effective))},"
        start = extra.get("start") or extra.get("from") or extra.get("effectiveFrom")
        if start:
            return f"From {self._value_text(start)},"
        return "From account opening,"

    def _rule_extra_text(self, rule: dict[str, Any]) -> str:
        extra = rule.get("extra")
        if not isinstance(extra, dict) or not extra:
            return ""
        ignored = {"effective", "start", "from", "effectiveFrom"}
        parts = []
        for key, value in extra.items():
            if key in ignored:
                continue
            parts.append(f"{self._business_field_name(key).lower()} is {self._value_text(value)}")
        return f" where {', '.join(parts)}" if parts else ""

    def _setup_notes(self, records: list[Record]) -> list[str]:
        notes = []
        descriptions = []
        for record in records:
            desc = self._join(record.data, "description")
            if desc and desc not in descriptions:
                descriptions.append(desc)
            if record.currency:
                notes.append(f"Currency setup: {record.currency}.")
        for desc in descriptions[:3]:
            notes.insert(0, f"Setup says: {desc}.")
        if not notes:
            notes.append("This feature is enabled from the product catalog.")
        return notes[:5]

    def _deep_details(self, code: str, records: list[Record]) -> list[dict[str, str]]:
        if code == "TAX":
            return self._tax_details([record.data for record in records])

        details = []
        for record in records:
            if code == "DORMANCY":
                details.extend(self._dormancy_details(record.data))
            elif code == "CLOSURE":
                details.extend(self._closure_details(record.data))
            elif code == "STATEMENT":
                details.extend(self._statement_details(record.data))
            elif code == "LIMIT":
                details.extend(self._limit_details(record.data))
            elif code == "BALANCE.MAINTENANCE":
                details.extend(self._balance_maintenance_details(record.data))
            elif code == "ELIGIBILITY":
                details.extend(self._eligibility_details(record.data))
            elif code == "ACTIVITY.CHARGES":
                details.extend(self._activity_charge_details(record.data))
            elif code == "ACCOUNTING":
                details.extend(self._accounting_details(record.data))
            elif code == "FACILITY":
                details.extend(self._facility_details(record.data))
            elif code == "ACTIVITY.MAPPING":
                details.extend(self._activity_mapping_details(record.data))
            elif code == "ALERTS":
                details.extend(self._alerts_details(record.data))
            else:
                details.extend(self._generic_details(record.data))
        return details[:18] if details else [{"label": "Setup summary", "value": "This feature is enabled from the product catalog. No separate setup file was found for it."}]

    def _tax_details(self, records: list[dict[str, Any]]) -> list[dict[str, str]]:
        currencies = sorted({str(data.get("idComp3")) for data in records if data.get("idComp3")})
        tax_conditions = []
        properties = []
        negotiable = []
        for data in records:
            if data.get("defaultNegotiable"):
                negotiable.append(self._yes_no(str(data["defaultNegotiable"])))
            for item in self._list_value(data, "Property"):
                if not isinstance(item, dict):
                    continue
                if item.get("property"):
                    properties.append(str(item["property"]))
                for condition in self._list_value(item, "propTaxCond"):
                    tax_conditions.append(str(condition))

        prop_text = self._plain_property_list(properties) if properties else "customer interest"
        condition_text = self._tax_condition_text(sorted(set(tax_conditions)))
        currency_text = ", ".join(currencies) if currencies else "product-level setup"
        change_text = "Yes" if "Yes" in negotiable else "No"
        return [
            {
                "label": "What tax means here",
                "value": f"When {prop_text.lower()} is paid, the bank applies the configured tax treatment.",
            },
            {
                "label": "Tax type",
                "value": condition_text,
            },
            {
                "label": "Currency setup",
                "value": f"This tax rule is configured for {currency_text}.",
            },
            {
                "label": "Can it be changed for the account?",
                "value": change_text,
            },
        ]

    def _activity_charge_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        rows = []
        if data.get("defaultNegotiable"):
            rows.append({
                "label": "Can branch/user change this setup?",
                "value": self._yes_no(str(data["defaultNegotiable"])),
            })
        if data.get("autoSettle"):
            rows.append({
                "label": "Automatic settlement",
                "value": f"{self._yes_no(str(data['autoSettle']))}. Charges can be settled automatically when the configured event happens.",
            })
        for attribute in self._list_value(data, "NrAttribute"):
            if isinstance(attribute, dict):
                opts = ", ".join(self._friendly_rule_name(str(item)) for item in self._list_value(attribute, "nrOptions"))
                rows.append({
                    "label": self._business_field_name(str(attribute.get("nrAttribute", "Attribute"))),
                    "value": f"Allowed option: {opts}.",
                })
        for activity in self._list_value(data, "ActivityId"):
            if not isinstance(activity, dict):
                continue
            event = self._activity_text(str(activity.get("activityId", "")))
            charges = []
            for charge in self._list_value(activity, "Charge"):
                if isinstance(charge, dict):
                    charge_name = str(charge.get("charge", "configured charge"))
                    app_method = self._action_text(str(charge.get("appMethod", "")))
                    charge_title = PROPERTY_EXPLANATIONS.get(charge_name, (self._friendly_rule_name(charge_name), ""))[0]
                    verb = "are" if charge_title.lower().endswith("fees") else "is"
                    charges.append(f"{charge_title} {verb} {app_method.lower()}")
            rows.append({
                "label": event,
                "value": "; ".join(charges) if charges else "A charge is configured for this event.",
            })
        return rows

    def _accounting_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        rows = []
        rows.append({
            "label": "What this setup controls",
            "value": "It tells the bank how to record interest, fees, tax, account movements, and settlement in the internal books.",
        })
        if data.get("defMvmtDr") or data.get("defMvmtCr"):
            rows.append({
                "label": "Money movement direction",
                "value": "The account has separate posting routes for money going out and money coming in.",
            })
        if data.get("adjustmentOption"):
            rows.append({
                "label": "Corrections",
                "value": "If a correction is needed, it is picked up in the next balance update cycle.",
            })
        rows.append({
            "label": "Charges and tax",
            "value": "Charges are grouped for summary posting, while tax is kept itemised so it can be reported separately.",
        })

        class_names = {
            str(item.get("propertyClass"))
            for item in self._list_value(data, "PropertyClass")
            if isinstance(item, dict) and item.get("propertyClass")
        }
        if class_names:
            rows.append({
                "label": "Posting groups",
                "value": self._plain_posting_groups(class_names),
            })

        properties = [
            str(item.get("property"))
            for item in self._list_value(data, "Property")
            if isinstance(item, dict) and item.get("property")
        ]
        interest = [prop for prop in properties if "INTEREST" in prop or prop in {"PENALINT"}]
        fees = [prop for prop in properties if "FEE" in prop or prop in {"MGMTFEE"}]
        if interest:
            rows.append({
                "label": "Interest posting",
                "value": f"{self._plain_property_list(interest)} can be accrued, added to balance, collected, paid, adjusted, suspended, or resumed depending on the account event.",
            })
        if fees:
            rows.append({
                "label": "Fee posting",
                "value": f"{self._plain_property_list(fees)} can be charged to the customer, added to the balance, deferred, paid, reversed, or adjusted.",
            })
        if "LIMIT" in properties:
            rows.append({
                "label": "Limit posting",
                "value": "Limit-related postings update the account or limit balance and close the limit record when required.",
            })
        return rows

    def _facility_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        available = []
        optional = []
        for service in self._list_value(data, "Service"):
            if not isinstance(service, dict):
                continue
            name = self._service_text(str(service.get("service", "")))
            availability = str(service.get("serviceAvailability", ""))
            customer_option = str(service.get("customerOption", ""))
            if availability == "AVAILABLE":
                available.append(name)
            elif availability == "OPTIONAL":
                option = self._customer_option_text(customer_option)
                optional.append(f"{name} ({option})" if option else name)

        rows = []
        if available:
            rows.append({
                "label": "Always available services",
                "value": self._join_english(available),
            })
        if optional:
            rows.append({
                "label": "Optional customer services",
                "value": self._join_english(optional),
            })
        if data.get("fullDescription"):
            rows.append({
                "label": "Customer-facing note",
                "value": str(data["fullDescription"]),
            })
        if data.get("defaultNegotiable"):
            rows.append({
                "label": "Can branch/user change this setup?",
                "value": self._yes_no(str(data["defaultNegotiable"])),
            })
        return rows or self._generic_details(data)

    def _activity_mapping_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        rows = [{
            "label": "What this controls",
            "value": "It connects customer transactions and system events to the correct account-processing activity.",
        }]
        if data.get("defDbActivity"):
            rows.append({
                "label": "Default debit activity",
                "value": self._friendly_rule_name(str(data["defDbActivity"])),
            })
        if data.get("defCrActivity"):
            rows.append({
                "label": "Default credit activity",
                "value": self._friendly_rule_name(str(data["defCrActivity"])),
            })
        transactions = []
        for transaction in self._list_value(data, "Transaction"):
            if isinstance(transaction, dict):
                name = transaction.get("transaction") or transaction.get("transactionCode")
                activity = transaction.get("activity") or transaction.get("activityName")
                if name and activity:
                    transactions.append(f"{self._friendly_rule_name(str(name))} goes to {self._friendly_rule_name(str(activity))}")
        if transactions:
            rows.append({
                "label": "Transaction mapping",
                "value": self._join_english(transactions[:6]),
            })
        if data.get("defaultNegotiable"):
            rows.append({
                "label": "Can branch/user change this setup?",
                "value": self._yes_no(str(data["defaultNegotiable"])),
            })
        return rows

    def _alerts_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        events = []
        for event in self._list_value(data, "Event"):
            if isinstance(event, dict):
                label = event.get("event") or event.get("eventName") or event.get("activity")
                if label:
                    events.append(self._friendly_rule_name(str(label)))
        rows = [{
            "label": "What alerts mean",
            "value": "The account can notify or alert the customer/bank when configured account events happen.",
        }]
        if events:
            rows.append({
                "label": "Alert events",
                "value": self._join_english(events[:8]),
            })
        if data.get("defaultNegotiable"):
            rows.append({
                "label": "Can branch/user change this setup?",
                "value": self._yes_no(str(data["defaultNegotiable"])),
            })
        return rows

    def _dormancy_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        rows = []
        for status in self._list_value(data, "Status"):
            if not isinstance(status, dict):
                continue
            name = self._humanize(str(status.get("status", "Status")))
            period = self._period_text(str(status.get("period", "")))
            parts = []
            if period:
                parts.append(f"after {period}")
            if status.get("noticeDays"):
                parts.append(f"{status['noticeDays']} days notice")
            if status.get("autoResetStatus"):
                parts.append(f"auto reset: {self._yes_no(status['autoResetStatus'])}")
            if status.get("chargeFrequency"):
                parts.append(f"charge frequency {self._frequency_text(str(status['chargeFrequency']))}")
            rows.append({"label": name, "value": ", ".join(parts) or "Configured with no period details."})
            exceptions = []
            for exception in self._list_value(status, "ExceptionApi"):
                if isinstance(exception, dict):
                    exceptions.extend(str(value) for value in exception.values())
            if exceptions:
                rows.append({"label": f"{name} exceptions", "value": "; ".join(self._friendly_rule_name(item) for item in exceptions)})

        included = []
        excluded = []
        for activity in self._list_value(data, "ActivityInitiation"):
            if not isinstance(activity, dict):
                continue
            label = activity.get("activityInitiation") or activity.get("activityClass") or activity.get("activityName")
            if not label:
                continue
            text = self._friendly_rule_name(str(label))
            if activity.get("autoResetActivity") == "YES":
                text += " resets status"
            if activity.get("includeIndicator") == "INCLUDE":
                included.append(text)
            elif activity.get("includeIndicator") == "EXCLUDE":
                excluded.append(text)
        if included:
            rows.append({"label": "Activities included", "value": "; ".join(included)})
        if excluded:
            rows.append({"label": "Activities excluded", "value": "; ".join(excluded)})
        return rows

    def _closure_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        rows = []
        mapping = {
            "closureType": "Closure type",
            "closureMethod": "Closure method",
            "closurePeriod": "Closure waiting period",
            "postingRestrict": "Posting restriction",
            "closureActivity": "Closure activity",
            "defaultNegotiable": "Can be changed for customer",
        }
        for key, label in mapping.items():
            value = data.get(key)
            if value:
                text = ", ".join(str(item) for item in value) if isinstance(value, list) else str(value)
                if key == "closurePeriod":
                    text = self._period_text(text)
                if key == "defaultNegotiable":
                    text = self._yes_no(text)
                rows.append({"label": label, "value": self._friendly_rule_name(text) if key == "closureActivity" else text})
        for waiver in self._list_value(data, "ClosureWaiveClass"):
            if isinstance(waiver, dict):
                waiver_class = self._friendly_rule_name(str(waiver.get("closureWaiveClass", "Waiver")))
                props = self._list_value(waiver, "closureWaiveProperty")
                prop_text = ", ".join(self._friendly_rule_name(str(prop)) for prop in props) if props else "whole class"
                rows.append({"label": f"{waiver_class} can be waived", "value": prop_text})
        return rows

    def _statement_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        rows = []
        statement_names = []
        statement_properties = []
        frequencies = []
        for item in self._list_value(data, "IntStmtName"):
            if not isinstance(item, dict):
                continue
            if item.get("intStmtName"):
                statement_names.append(self._friendly_rule_name(str(item["intStmtName"])))
            for prop in self._list_value(item, "IntStmtProperty"):
                if isinstance(prop, dict):
                    if prop.get("intStmtProperty"):
                        statement_properties.append(str(prop["intStmtProperty"]))
                    if prop.get("intStmtFreq"):
                        frequencies.append(self._frequency_text(str(prop["intStmtFreq"])))

        if statement_names:
            rows.append({"label": "Statement cycle", "value": self._join_english(statement_names)})
        if frequencies:
            rows.append({"label": "How often statements are prepared", "value": self._join_english(sorted(set(frequencies)))})
        if statement_properties:
            rows.append({"label": "What appears on statements", "value": self._plain_property_list(statement_properties)})
        if data.get("fqu1DetailedStatement"):
            rows.append({"label": "Detailed statement", "value": self._yes_no(str(data["fqu1DetailedStatement"]))})
        addons = []
        for addon in self._list_value(data, "Fqu1StmtAddOn"):
            if isinstance(addon, dict) and addon.get("fqu1StmtAddOn"):
                addons.append(self._friendly_rule_name(str(addon["fqu1StmtAddOn"])))
        if addons:
            rows.append({"label": "Statement extras", "value": self._join_english(addons)})
        if data.get("intClosingAdvice"):
            rows.append({"label": "Closing advice", "value": self._yes_no(str(data["intClosingAdvice"]))})
        if data.get("taxAdvice"):
            rows.append({"label": "Tax advice", "value": self._yes_no(str(data["taxAdvice"]))})
        if data.get("ifNoMovement"):
            rows.append({"label": "Statement when no account movement", "value": self._yes_no(str(data["ifNoMovement"]))})
        if data.get("defaultNegotiable"):
            rows.append({"label": "Can branch/user change this setup?", "value": self._yes_no(str(data["defaultNegotiable"]))})
        return rows or self._generic_details(data)

    def _limit_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        rows = []
        rows.append({
            "label": "What this controls",
            "value": "It lets the account use an overdraft or account limit under the bank's control rules.",
        })
        if data.get("limitAmount"):
            amount = str(data["limitAmount"])
            rows.append({
                "label": "Starting limit amount",
                "value": f"{amount}. This is the default setup amount; the approved customer amount can be handled separately.",
            })
        if data.get("singleLimit"):
            rows.append({
                "label": "One main limit",
                "value": self._yes_no(str(data["singleLimit"])),
            })
        if data.get("allowNetting"):
            rows.append({
                "label": "Can combine balances for limit checks",
                "value": self._yes_no(str(data["allowNetting"])),
            })
        if data.get("defaultNegotiable"):
            rows.append({
                "label": "Can branch/user change this setup?",
                "value": self._yes_no(str(data["defaultNegotiable"])),
            })
        negotiable = []
        fixed = []
        for attribute in self._list_value(data, "NrAttribute"):
            if isinstance(attribute, dict):
                label = self._business_field_name(str(attribute.get("nrAttribute", "Attribute")))
                options = {str(item) for item in self._list_value(attribute, "nrOptions")}
                if "NEGOTIABLE" in options:
                    negotiable.append(label)
                elif "NON-NEGOTIABLE" in options:
                    fixed.append(label)
        if negotiable:
            rows.append({"label": "Can be changed", "value": self._join_english(negotiable)})
        if fixed:
            rows.append({"label": "Kept fixed by product setup", "value": self._join_english(fixed)})
        return rows

    def _balance_maintenance_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        rows = self._generic_details(data)
        if data.get("idComp3"):
            rows.insert(0, {"label": "Currency", "value": str(data["idComp3"])})
        return rows

    def _eligibility_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        rows = self._generic_details(data)
        if data.get("idComp3"):
            rows.insert(0, {"label": "Currency checked", "value": str(data["idComp3"])})
        return rows

    def _generic_details(self, data: dict[str, Any]) -> list[dict[str, str]]:
        skip = {"dateTime", "currNo", "authoriser", "inputter", "coCode", "idComp1", "idComp2", "idComp3", "idComp4", "idComp5", "idComp6", "deptCode", "override"}
        rows = []
        for key, value in data.items():
            if key in skip:
                continue
            rows.extend(self._field_rows(key, value))
        return rows

    def _field_rows(self, key: str, value: Any) -> list[dict[str, str]]:
        label = self._business_field_name(key)
        if isinstance(value, list):
            rows = []
            for index, item in enumerate(value, 1):
                if isinstance(item, dict):
                    summary = self._dict_summary(item)
                    rows.append({"label": f"{label} {index}", "value": summary})
                else:
                    rows.append({"label": label, "value": self._value_text(item)})
            return rows
        if isinstance(value, dict):
            return [{"label": label, "value": self._dict_summary(value)}]
        return [{"label": label, "value": self._value_text(value)}]

    def _dict_summary(self, data: dict[str, Any]) -> str:
        parts = []
        for key, value in data.items():
            if isinstance(value, list):
                rendered = ", ".join(self._value_text(item) if not isinstance(item, dict) else self._dict_summary(item) for item in value)
            elif isinstance(value, dict):
                rendered = self._dict_summary(value)
            else:
                rendered = self._value_text(value)
            parts.append(f"{self._business_field_name(key)}: {rendered}")
        return "; ".join(parts)

    def _business_field_name(self, value: str) -> str:
        mapping = {
            "APP.METHOD": "How the fee is applied",
            "APP.PERIOD": "When the fee is applied",
            "LIMIT.REFERENCE": "Limit reference",
            "TOLERANCE.CCY": "Tolerance currency",
            "TOLERANCE.AMT": "Tolerance amount",
            "CUSTOMER.OD.STATUS": "Customer overdraft status",
            "OD.PERIOD": "Overdraft period",
            "OD.STATUS": "Overdraft status",
            "description": "Description",
            "defaultNegotiable": "Can branch/user change this setup?",
            "fullDescription": "Customer-facing note",
            "NrAttribute": "Changeable setting",
            "nrOptions": "Allowed option",
            "nrAttribute": "Setting",
            "Property": "Product behavior",
            "property": "Product behavior",
            "propTaxCond": "Tax type",
            "Service": "Service",
            "service": "Service",
            "serviceAvailability": "Availability",
            "customerOption": "Customer choice",
            "limitReference": "Limit reference",
            "singleLimit": "One main limit",
            "allowNetting": "Can combine balances",
            "limitAmount": "Limit amount",
            "limitSerial": "Limit setup",
            "defaultAttrOption": "Default change behavior",
        }
        return mapping.get(value, self._friendly_rule_name(value))

    def _tax_condition_text(self, conditions: list[str]) -> str:
        mapping = {
            "WHT": "Withholding tax. In simple terms, tax can be deducted or recorded when interest is paid.",
        }
        if not conditions:
            return "Standard configured tax treatment."
        return self._join_english([mapping.get(condition, self._friendly_rule_name(condition)) for condition in conditions])

    def _service_text(self, value: str) -> str:
        mapping = {
            "CARD.ISSUE": "debit/card issue",
            "CASH.POOL": "cash pooling",
            "ISSUE.CHQ": "cheque book issue",
            "FUNDING": "funding service",
            "LIQUIDATE": "liquidation/settlement service",
            "MAIN.SWEEP": "main balance sweep",
            "SURP.SWEEP": "surplus balance sweep",
            "DIR.DEBIT": "direct debit",
            "STO": "standing order",
            "SETUP.STOP": "set up stop payment",
            "AMEND.STOP": "change stop payment",
            "CASS": "account switching service",
        }
        return mapping.get(value, self._friendly_rule_name(value).lower())

    def _customer_option_text(self, value: str) -> str:
        mapping = {
            "OPT-IN": "customer can opt in",
            "OPT-OUT": "customer can opt out",
        }
        return mapping.get(value, self._friendly_rule_name(value).lower() if value else "")

    def _activity_text(self, value: str) -> str:
        if not value:
            return "Configured account event"
        specific = value.split("*", 1)[1] if "*" in value else ""
        base = value.split("*", 1)[0]
        base = base.replace("ACCOUNTS-", "")
        mapping = {
            "SCHEDULE.CHARGE-DORMANCY": "When the account reaches a dormancy charging stage",
            "COLLECT.CHARGE-ARRANGEMENT": "When the account collects an arrangement charge",
            "RECORD.EVENT-DORMANCY.CLOSURE": "When a dormancy closure advice event is recorded",
            "INTLCASHBACK-ARRANGEMENT": "When an internal cashback transaction is processed",
            "SETTLE-PAYOFF": "When the account is settled or paid off",
        }
        text = mapping.get(base, f"When {self._friendly_rule_name(base).lower()} happens")
        if specific:
            text += f" ({self._friendly_rule_name(specific)})"
        return text

    def _action_text(self, value: str) -> str:
        mapping = {
            "CAPITALISE": "Added to the account balance instead of collected separately",
            "MAKE.DUE": "Made due for collection from the customer",
            "REPAY": "Repaid or reversed back",
            "PAY": "Paid from the account or settlement source",
            "ADJUST": "Adjusted by an accounting correction",
            "ADJUST.BILL": "Adjusted on a bill",
            "ADJUST.INFO.BILL": "Adjusted on informational billing",
            "CAPTURE.BILL": "Captured into a bill",
            "DEF.MAKE.DUE": "Deferred first, then made due later",
            "ACT.CAPITALISE": "Capitalised because of an account activity",
            "ACT.MAKE.DUE": "Made due because of an account activity",
            "CHECK.SETTLE": "Checked during settlement",
            "DEFER.MAKEDUE": "Deferred before becoming due",
            "DEFER.CAPITALISE": "Deferred before being added to balance",
            "PAYOFF.CAPITALISE": "Added to the payoff balance at account settlement",
            "CREDIT": "Posted as a credit",
            "DEBIT": "Posted as a debit",
            "ACCRUE": "Accrued over time before posting",
            "SUSPEND": "Suspended from normal processing",
            "RESUME": "Resumed after suspension",
            "DR.MOVEMENT": "Posted as a debit movement",
            "CR.MOVEMENT": "Posted as a credit movement",
            "SETTLE.SUSP": "Settled from suspended amounts",
            "FORCECREDIT": "Forced credit posting",
            "FORCEDEBIT": "Forced debit posting",
            "FUTURECREDIT": "Future-dated credit posting",
            "FUTUREDEBIT": "Future-dated debit posting",
            "RESERVEFUNDS": "Funds are reserved before use",
            "CREDITPRENOTE": "Credit prenote is recorded before final posting",
            "BALANCE.TRANSFORM": "Balance is transformed for product/account processing",
            "TRANSFORM": "Transformed for product/account processing",
            "RESTRUCTURE": "Restructured as part of account processing",
            "CONSOLIDATE": "Consolidated for posting or reporting",
            "BALANCE.MOVEMENT": "Posted as a balance movement",
            "CREATE.INVOICE.BALANCE": "Creates an invoice balance",
            "OFFSET.INVOICE.BALANCE": "Offsets an invoice balance",
            "DUE.NOTICE": "Creates a due notice",
            "CHANGE.NOTICE": "Creates a change notice",
            "EXPIRE.BILL": "Expires a bill",
            "ISSUE.BILL": "Issues a bill",
            "DEF.CHARGE": "Defers the charge",
            "UPDATE": "Updates the configured balance or property",
            "ADVANCE.PAY": "Allows advance payment",
            "DEBIT.SUSPPAY": "Debits a suspended payment",
            "SETTLE": "Settles the amount",
            "UPDATE.BALANCE": "Updates the limit or account balance",
            "UPDATE.HIS.BALANCE": "Updates historical balance information",
            "CLOSE": "Closes the related limit or account record",
            "NEXT.CAP": "The next capitalisation run picks up the adjustment",
        }
        return mapping.get(value, self._friendly_rule_name(value))

    def _action_list(self, data: dict[str, Any], list_key: str, action_key: str, limit: int) -> list[str]:
        actions = []
        for item in self._list_value(data, list_key):
            if isinstance(item, dict) and item.get(action_key):
                text = self._action_text(str(item[action_key]))
                if text not in actions:
                    actions.append(text)
        if len(actions) > limit:
            shown = actions[:limit]
            shown.append(f"{len(actions) - limit} more posting actions")
            return shown
        return actions

    def _posting_codes(self, data: dict[str, Any], prefix: str) -> list[str]:
        fields = [
            (f"{prefix}BookingCm", "current-month booking"),
            (f"{prefix}BookingPm", "previous-month booking"),
            (f"{prefix}BookingPy", "previous-year booking"),
            (f"{prefix}AdjustCm", "current-month adjustment"),
            ("bookingCm", "current-month booking"),
            ("bookingPm", "previous-month booking"),
            ("bookingPy", "previous-year booking"),
            ("adjustCm", "current-month adjustment"),
            ("negBookingCm", "negative current-month booking"),
            ("negBookingPm", "negative previous-month booking"),
            ("negBookingPy", "negative previous-year booking"),
        ]
        codes = []
        seen = set()
        for key, label in fields:
            value = data.get(key)
            if value and (key, value) not in seen:
                seen.add((key, value))
                codes.append(f"{label}: {value}")
        return codes

    def _class_explanation(self, class_name: str, actions: list[str], codes: list[str]) -> str:
        class_text = {
            "CHARGE": "This group controls how fees and charges are posted.",
            "INTEREST": "This group controls how interest is accrued, charged, paid, or adjusted.",
            "ACCOUNT": "This group controls normal account money movements and balance updates.",
            "PERIODIC.CHARGES": "This group controls recurring scheduled charges.",
            "TAX": "This group controls how tax entries are posted and billed.",
            "SETTLEMENT": "This group controls settlement and payoff postings.",
        }.get(class_name, f"This group controls {self._friendly_rule_name(class_name).lower()} postings.")
        action_text = f" Allowed business actions: {', '.join(actions)}." if actions else ""
        code_text = f" Internal posting codes: {', '.join(codes)}." if codes else ""
        return class_text + action_text + code_text

    def _property_posting_explanation(self, property_name: str, actions: list[str], codes: list[str]) -> str:
        title = PROPERTY_EXPLANATIONS.get(property_name, (self._friendly_rule_name(property_name), ""))[0]
        action_text = f"It can be handled through: {', '.join(actions)}." if actions else "No specific posting actions were listed."
        code_text = f" Internal posting codes: {', '.join(codes)}." if codes else ""
        return f"This tells T24 how to post {title.lower()} amounts. {action_text}{code_text}"

    def _plain_posting_groups(self, class_names: set[str]) -> str:
        explanations = {
            "CHARGE": "fees and charges",
            "INTEREST": "interest",
            "ACCOUNT": "normal account movements",
            "PERIODIC.CHARGES": "recurring charges",
            "TAX": "tax",
            "SETTLEMENT": "settlement and payoff",
        }
        names = [explanations[name] for name in ["CHARGE", "INTEREST", "ACCOUNT", "PERIODIC.CHARGES", "TAX", "SETTLEMENT"] if name in class_names]
        if not names:
            names = [self._friendly_rule_name(name).lower() for name in sorted(class_names)]
        return f"The setup is organised into {self._join_english(names)}. Each group keeps similar postings together."

    def _plain_property_list(self, properties: list[str]) -> str:
        names = []
        for prop in properties:
            title = PROPERTY_EXPLANATIONS.get(prop, (self._friendly_rule_name(prop), ""))[0]
            if title not in names:
                names.append(title)
        return self._join_english(names)

    def _join_english(self, items: list[str]) -> str:
        if not items:
            return ""
        if len(items) == 1:
            return items[0]
        if len(items) == 2:
            return f"{items[0]} and {items[1]}"
        return f"{', '.join(items[:-1])}, and {items[-1]}"

    def _value_text(self, value: Any) -> str:
        text = str(value)
        value_map = {
            "WHT": "Withholding tax",
            "NEGOTIABLE": "Can be changed",
            "NON-NEGOTIABLE": "Fixed by product setup",
            "AVAILABLE": "Available",
            "OPTIONAL": "Optional",
            "OPT-IN": "Customer can opt in",
            "OPT-OUT": "Customer can opt out",
        }
        if text in value_map:
            return value_map[text]
        if text in PROPERTY_EXPLANATIONS:
            return PROPERTY_EXPLANATIONS[text][0]
        if re.fullmatch(r"\d+[DWMY]", text):
            return self._period_text(text)
        return self._yes_no(text)

    def _period_text(self, value: str) -> str:
        match = re.fullmatch(r"(\d+)([DWMY])", value.strip())
        if not match:
            return value
        amount = int(match.group(1))
        unit = {"D": "day", "W": "week", "M": "month", "Y": "year"}[match.group(2)]
        suffix = "" if amount == 1 else "s"
        return f"{amount} {unit}{suffix}"

    def _frequency_text(self, value: str) -> str:
        matches = re.findall(r"e(\d+)([YMWDF])", value)
        parts = []
        for amount, unit_code in matches:
            amount_int = int(amount)
            if amount_int == 0:
                continue
            unit = {"Y": "year", "M": "month", "W": "week", "D": "day", "F": "frequency"}[unit_code]
            parts.append(f"{amount_int} {unit}{'' if amount_int == 1 else 's'}")
        return ", ".join(parts) if parts else value

    def _yes_no(self, value: str) -> str:
        if value == "YES":
            return "Yes"
        if value == "NO":
            return "No"
        if value == "Y":
            return "Yes"
        if value == "N":
            return "No"
        return value

    def _feature_category(self, code: str) -> str:
        for category, codes in FEATURE_CATEGORIES.items():
            if code in codes:
                return category
        return "Other product rules"

    def _friendly_rule_name(self, value: str) -> str:
        if not value:
            return "standard product"
        if value.isdigit():
            return f"rule {value}"
        replacements = {
            "CLOSEREADY": "Close Ready",
        }
        if value in replacements:
            return replacements[value]
        cleaned = value.replace("AR.", "").replace(".", " ").replace("_", " ").replace("-", " ")
        words = []
        for word in cleaned.split():
            percent = re.fullmatch(r"(\d+)PCT", word, flags=re.IGNORECASE)
            if percent:
                words.append(f"{percent.group(1)} Percent")
            else:
                words.append(word.capitalize())
        return " ".join(words)

    def _file_detail(self, record: Record) -> dict[str, str]:
        feature = self._feature(record.component)
        try:
            name = str(record.path.relative_to(self.data_root))
        except ValueError:
            name = str(record.path)
        return {
            "name": name,
            "component": record.component,
            "title": feature["title"],
            "description": self._join(record.data, "description") or "No description in this file",
            "currency": record.currency,
            "meaning": feature["explanation"],
        }

    def _plain_product_summary(
        self,
        data: dict[str, Any],
        properties: list[str],
        calculations: list[dict[str, str]],
        currencies: list[str],
    ) -> str:
        product = str(data.get("product", "This product"))
        currency_text = ", ".join(currencies) if currencies else "the configured currencies"
        important = []
        for key in ["ELIGIBILITY", "CRINTEREST", "DRINTEREST", "LIMIT", "FACILITY", "TXNFEE", "MINBALFEE", "STATEMENT", "TAX"]:
            if key in properties:
                important.append(PROPERTY_EXPLANATIONS[key][0].lower())
        important_text = ", ".join(important[:6]) if important else "standard account rules"
        return (
            f"{self._simple_name(product)} is set up for {currency_text}. "
            f"In everyday words, it covers {important_text}."
        )

    def _product_brief(
        self,
        data: dict[str, Any],
        properties: list[str],
        calculations: list[dict[str, str]],
        currencies: list[str],
        folder_records: list[Record],
    ) -> dict[str, Any]:
        product = str(data.get("product", ""))
        simple_name = self._simple_name(product)
        component_records: dict[str, list[Record]] = defaultdict(list)
        for record in folder_records:
            component_records[record.component].append(record)

        sections = [
            {"title": "Product purpose", "body": self._brief_purpose(product, properties, currencies)},
            {"title": "Customer eligibility", "body": self._brief_eligibility(component_records.get("ELIGIBILITY", []))},
            {"title": "Currency coverage", "body": self._brief_currency(currencies, component_records)},
            {"title": "Money and balance behavior", "body": self._brief_money_behavior(properties, calculations, component_records)},
            {"title": "Fees, charges, and interest", "body": self._brief_pricing(properties, calculations, component_records)},
            {"title": "Customer communication", "body": self._brief_communication(properties, component_records)},
            {"title": "Lifecycle controls", "body": self._brief_lifecycle(component_records)},
            {"title": "Operations and accounting", "body": self._brief_operations(properties, component_records)},
        ]

        return {
            "headline": self._brief_headline(product, properties, currencies),
            "aiSummary": self._brief_ai_summary(simple_name, properties, calculations, currencies, component_records),
            "sections": sections,
        }

    def _brief_headline(self, product: str, properties: list[str], currencies: list[str]) -> str:
        name = self._simple_name(product)
        currency_text = ", ".join(currencies) if currencies else "configured currencies"
        if "LIMIT" in properties or "FACILITY" in properties:
            return f"{name} is a transactional account for {currency_text} with overdraft-style controls, customer facilities, statements, tax, dormancy, and closure rules."
        return f"{name} is a deposit account for {currency_text} focused on eligibility, credit interest, transaction/minimum-balance charges, statements, tax, dormancy, and closure rules."

    def _brief_purpose(self, product: str, properties: list[str], currencies: list[str]) -> str:
        name = self._simple_name(product)
        if "LIMIT" in properties or "FACILITY" in properties:
            return (
                f"{name} is designed as an everyday operating account. It supports payments, cash/cheque/card-related services, "
                "overdraft or limit handling, and both credit and debit interest calculations."
            )
        return (
            f"{name} is designed as a customer savings product. It supports holding customer funds, paying credit interest, "
            "charging product fees, and managing the account lifecycle from opening through dormancy and closure."
        )

    def _brief_eligibility(self, records: list[Record]) -> str:
        if not records:
            return "No separate eligibility file was found, so eligibility is only known from the catalog links."
        currencies = ", ".join(sorted({record.currency for record in records if record.currency}))
        rule_names = []
        default_products = []
        review = []
        for record in records:
            data = record.data
            if data.get("eligibileDefaultPrd"):
                default_products.append(str(data["eligibileDefaultPrd"]))
            for rule in self._list_value(data, "Rule"):
                if isinstance(rule, dict) and rule.get("rule"):
                    rule_names.append(self._friendly_rule_name(str(rule["rule"])))
            if data.get("periodicReview") == "YES":
                review.append(self._frequency_text(str(data.get("reviewFrequency", ""))) or "periodically")
        rule_text = ", ".join(dict.fromkeys(rule_names)) or "configured eligibility rules"
        default_text = ", ".join(dict.fromkeys(default_products)) or "a default fallback product"
        review_text = ", ".join(dict.fromkeys(review)) or "not specified"
        scope = f" for {currencies}" if currencies else ""
        return f"Eligibility is checked{scope}. The rules include {rule_text}; failures change the customer to {default_text}. Static customer review is enabled and periodic review runs {review_text}."

    def _brief_currency(self, currencies: list[str], component_records: dict[str, list[Record]]) -> str:
        currency_text = ", ".join(currencies) if currencies else "not specified"
        balance_count = len(component_records.get("BALANCE.MAINTENANCE", []))
        tax_count = len(component_records.get("TAX", []))
        eligibility_count = len(component_records.get("ELIGIBILITY", []))
        return (
            f"The catalog supports {currency_text}. There are {balance_count} balance-maintenance setup file(s), "
            f"{tax_count} tax setup file(s), and {eligibility_count} eligibility setup file(s), which shows how much of the product is currency-specific."
        )

    def _brief_money_behavior(
        self,
        properties: list[str],
        calculations: list[dict[str, str]],
        component_records: dict[str, list[Record]],
    ) -> str:
        parts = []
        calc_codes = {calc["code"] for calc in calculations}
        if "CRINTEREST" in properties or "CRINTEREST" in calc_codes:
            parts.append("credit interest is calculated for positive eligible balances")
        if "DRINTEREST" in properties or "DRINTEREST" in calc_codes:
            parts.append("debit interest is calculated when the account is overdrawn")
        if "BUNDLEINTEREST" in calc_codes:
            parts.append("bundle interest is calculated using current balance")
        if "HIGHESTDEBIT" in calc_codes:
            parts.append("highest debit balance is tracked")
        if "TXNFEE" in calc_codes:
            parts.append("transaction-fee calculation is based on transaction amount")
        if "MINBALFEE" in calc_codes:
            parts.append("minimum-balance-fee calculation is based on transaction amount")

        availability = component_records.get("BALANCE.AVAILABILITY", [])
        if availability:
            data = availability[0].data
            parts.append(
                f"available balance is updated for {str(data.get('availBalUpd', 'configured movements')).lower()}, "
                f"overdraft processing is {self._yes_no(str(data.get('overdraftProcessing', ''))).lower()}, "
                f"and overdraft grace is {self._period_text(str(data.get('overdraftGrace', '')))}"
            )
        return "; ".join(parts) + "." if parts else "The balance behavior is defined through the product catalog and balance component files."

    def _brief_pricing(
        self,
        properties: list[str],
        calculations: list[dict[str, str]],
        component_records: dict[str, list[Record]],
    ) -> str:
        fee_names = [PROPERTY_EXPLANATIONS[code][0] for code in [
            "MGMTFEE", "TXNFEE", "MINBALFEE", "PAYFEES", "LIMITFEES", "RETURNFEES",
            "NSFREVERSALFEES", "CARDISSUEFEE", "CLOSUREFEE", "DORMANCYFEE", "PERIODICCHARGES",
        ] if code in properties]
        calc_names = [calc["title"] for calc in calculations]
        tax_records = component_records.get("TAX", [])
        tax_text = "withholding tax is attached to credit interest" if tax_records else "no tax component file was found"
        fees = ", ".join(fee_names) if fee_names else "standard configured charges"
        calcs = ", ".join(calc_names) if calc_names else "no calculation rules"
        return f"The product includes {fees}. Automatic calculation rules include {calcs}. Tax setup says {tax_text}."

    def _brief_communication(self, properties: list[str], component_records: dict[str, list[Record]]) -> str:
        statement = component_records.get("STATEMENT", [])
        alert_text = "alerts are configured" if "ALERTS" in properties else "alerts are not listed in the catalog"
        if not statement:
            return f"No statement component file was found; {alert_text}."
        data = statement[0].data
        names = []
        for item in self._list_value(data, "IntStmtName"):
            if isinstance(item, dict) and item.get("intStmtName"):
                names.append(self._friendly_rule_name(str(item["intStmtName"])))
        statement_text = ", ".join(names) or "configured statement frequency"
        details = self._yes_no(str(data.get("fqu1DetailedStatement", ""))).lower()
        addons = []
        for addon in self._list_value(data, "Fqu1StmtAddOn"):
            if isinstance(addon, dict) and addon.get("fqu1StmtAddOn"):
                addons.append(self._friendly_rule_name(str(addon["fqu1StmtAddOn"])))
        addon_text = ", ".join(addons) if addons else "no listed add-ons"
        return f"Statements use {statement_text}; detailed statement output is {details}. Statement add-ons include {addon_text}; {alert_text}."

    def _brief_lifecycle(self, component_records: dict[str, list[Record]]) -> str:
        dormancy_records = component_records.get("DORMANCY", [])
        closure_records = component_records.get("CLOSURE", [])
        parts = []
        if dormancy_records:
            statuses = []
            for status in self._list_value(dormancy_records[0].data, "Status"):
                if isinstance(status, dict) and status.get("status"):
                    period = self._period_text(str(status.get("period", "")))
                    statuses.append(f"{self._friendly_rule_name(str(status['status']))} after {period}")
            parts.append("dormancy path is " + ", ".join(statuses))
        if closure_records:
            data = closure_records[0].data
            method = self._friendly_rule_name(str(data.get("closureMethod", "configured method")))
            closure_type = self._friendly_rule_name(str(data.get("closureType", "configured type")))
            period = self._period_text(str(data.get("closurePeriod", "")))
            period_text = f" after {period}" if period else ""
            parts.append(f"closure is {method} using {closure_type}{period_text}")
            if data.get("closeOnline"):
                parts.append(f"online closure is {self._yes_no(str(data['closeOnline'])).lower()}")
        return "; ".join(parts) + "." if parts else "Dormancy and closure behavior are not available in separate component files."

    def _brief_operations(self, properties: list[str], component_records: dict[str, list[Record]]) -> str:
        parts = []
        if "ACCOUNTING" in properties:
            accounting = component_records.get("ACCOUNTING", [])
            if accounting:
                data = accounting[0].data
                parts.append(f"accounting uses default debit movement {data.get('defMvmtDr')} and credit movement {data.get('defMvmtCr')}")
            else:
                parts.append("accounting rules are linked from the catalog")
        if "ACTIVITY.MAPPING" in properties:
            parts.append("activity mapping connects customer transactions and system events to T24 account activities")
        if "ACTIVITY.CHARGES" in properties:
            parts.append("activity charges attach fee properties to events such as payments, returns, payoff, and dormancy")
        facility = component_records.get("FACILITY", [])
        if facility:
            services = []
            for service in self._list_value(facility[0].data, "Service"):
                if isinstance(service, dict) and service.get("service"):
                    services.append(self._friendly_rule_name(str(service["service"])))
            parts.append("facilities include " + ", ".join(services[:8]))
        return "; ".join(parts) + "." if parts else "Operational setup is defined by the standard T24 product-property records."

    def _brief_ai_summary(
        self,
        simple_name: str,
        properties: list[str],
        calculations: list[dict[str, str]],
        currencies: list[str],
        component_records: dict[str, list[Record]],
    ) -> str:
        feature_count = len(properties)
        calc_count = len(calculations)
        currency_text = ", ".join(currencies) if currencies else "configured currencies"
        differentiator = (
            "Its key differentiator is multi-currency current-account behavior with facility and overdraft/limit controls."
            if "LIMIT" in properties or "FACILITY" in properties
            else "Its key differentiator is a simpler savings setup with resident/adult eligibility, credit interest, minimum-balance and transaction-fee behavior."
        )
        lifecycle = self._brief_lifecycle(component_records).rstrip(".")
        lifecycle = lifecycle[:1].upper() + lifecycle[1:] if lifecycle else lifecycle
        return (
            f"{simple_name} is a T24 Arrangement Architecture account product covering {feature_count} product properties, "
            f"{calc_count} calculation rules, and {currency_text}. {differentiator} {lifecycle}."
        )

    def _customer_story(
        self,
        product: str,
        properties: list[str],
        calculations: list[dict[str, str]],
        currencies: list[str],
    ) -> str:
        name = self._simple_name(product)
        currency_text = ", ".join(currencies) if currencies else "the selected currencies"
        parts = [f"{name} works in {currency_text}."]
        if "CRINTEREST" in properties:
            parts.append("It can pay interest when money is kept in it.")
        if "DRINTEREST" in properties or "LIMIT" in properties or "FACILITY" in properties:
            parts.append("It can also handle borrowing-style features such as limits, overdraft, or debit interest.")
        if "TXNFEE" in properties or "PAYFEES" in properties or "MGMTFEE" in properties or "MINBALFEE" in properties:
            parts.append("It has rules for fees and charges.")
        if "STATEMENT" in properties:
            parts.append("It can produce statements for customers.")
        if "DORMANCY" in properties:
            parts.append("It has rules for inactive customers.")
        if calculations:
            parts.append("The system also knows which amounts need to be calculated automatically.")
        return " ".join(parts)

    def _layman_sections(self, properties: list[str]) -> list[dict[str, Any]]:
        sections = [
            {
                "title": "Who can use it",
                "items": self._section_items(properties, {
                    "ELIGIBILITY": "Checks whether a person is allowed to use the product.",
                    "CUSTOMER": "Keeps the customer information needed to run the product.",
                    "OFFICERS": "Links the customer to the right bank officer or relationship manager.",
                }),
            },
            {
                "title": "Money and balance",
                "items": self._section_items(properties, {
                    "BALANCE": "Controls how the balance is handled.",
                    "BALANCE.AVAILABILITY": "Decides what money is available to spend.",
                    "BALANCE.MAINTENANCE": "Keeps balance rules correct for each currency.",
                    "CRINTEREST": "Pays interest when there is eligible money.",
                    "DRINTEREST": "Charges interest when money is owed.",
                    "BUNDLEINTEREST": "Handles interest when balances are grouped together.",
                    "HIGHESTDEBIT": "Tracks the highest owed amount.",
                }),
            },
            {
                "title": "Fees and charges",
                "items": self._section_items(properties, {
                    "MGMTFEE": "Applies regular maintenance fees.",
                    "TXNFEE": "Applies transaction fees.",
                    "MINBALFEE": "Applies a charge if minimum balance rules are not met.",
                    "PAYFEES": "Applies payment fees.",
                    "LIMITFEES": "Applies limit or overdraft fees.",
                    "CARDISSUEFEE": "Applies card issue fees.",
                    "PERIODICCHARGES": "Applies repeating charges.",
                    "CLOSUREFEE": "Applies closure charges.",
                    "DORMANCYFEE": "Applies charges for inactive products.",
                    "RETURNFEES": "Applies charges for returned items.",
                    "NSFREVERSALFEES": "Applies charges linked to insufficient-funds reversals.",
                }),
            },
            {
                "title": "Services for the customer",
                "items": self._section_items(properties, {
                    "STATEMENT": "Creates customer statements.",
                    "ALERTS": "Sends or controls alerts.",
                    "MESSAGING": "Controls customer messages.",
                    "REWARDS.POINTS": "Handles reward points.",
                    "CHEQUEWD": "Handles cheque withdrawal behaviour.",
                    "FACILITY": "Provides extra banking facilities.",
                    "LIMIT": "Allows a limit or overdraft setup.",
                }),
            },
            {
                "title": "Controls and closing",
                "items": self._section_items(properties, {
                    "TAX": "Handles tax rules.",
                    "CONSTRAINT": "Applies restrictions.",
                    "CHARGE.OVERRIDE": "Allows approved fee changes or waivers.",
                    "DORMANCY": "Handles inactive products.",
                    "CLOSURE": "Handles closing steps.",
                    "PAYOFF": "Handles final settlement.",
                    "ACCOUNTING": "Sends money movements to the right internal books.",
                }),
            },
        ]
        return [section for section in sections if section["items"]]

    def _section_items(self, properties: list[str], mapping: dict[str, str]) -> list[str]:
        present = set(properties)
        return [text for code, text in mapping.items() if code in present]

    def _comparison_plain(
        self,
        left: dict[str, Any],
        right: dict[str, Any],
        left_features: set[str],
        right_features: set[str],
    ) -> str:
        more_complex = left if left["fileCount"] >= right["fileCount"] else right
        unique_left = sorted(left_features - right_features)
        unique_right = sorted(right_features - left_features)
        return (
            f"{more_complex['simpleName']} has the broader setup. "
            f"{left['simpleName']} has {len(unique_left)} special rules not found in {right['simpleName']}. "
            f"{right['simpleName']} has {len(unique_right)} special rules not found in {left['simpleName']}."
        )

    def _list_value(self, data: dict[str, Any], key: str) -> list[Any]:
        value = data.get(key)
        if value is None:
            return []
        return value if isinstance(value, list) else [value]

    def _join(self, data: dict[str, Any], key: str) -> str:
        return ", ".join(str(item) for item in self._list_value(data, key))

    def _humanize(self, value: str) -> str:
        words = re.split(r"[._-]+", value.lower())
        return " ".join(word.capitalize() for word in words if word)

    def _simple_name(self, product: str) -> str:
        name = product.replace(".", " ").strip().title()
        return name or product
