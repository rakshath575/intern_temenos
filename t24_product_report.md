# T24 Product JSON Analysis Report

This report explains the JSON files in business language. The files define T24 Arrangement Architecture account products and their product properties.

## Executive Summary
- **CURRENT.ACCOUNT** (Current Account): 33 files, 42 configured product properties, 5 calculation rules, currencies: USD, GBP, EUR, SGD, CAD.
- **SAVINGS.ACCOUNT** (Savings Account): 19 files, 38 configured product properties, 3 calculation rules, currencies: USD.

## Product-by-Product Detail
### CURRENT.ACCOUNT

- Business name: Current Account
- Parent product: CURRENT.PARENT.STD
- Product group: CURRENT.ACCOUNTS
- Company code: GB0010001
- Supported currencies: USD, GBP, EUR, SGD, CAD

#### Main Features
- **ELIGIBILITY**: Defines who is allowed to open or use this product.
- **MGMTFEE**: Defines management or periodic maintenance fees.
- **SCHEDULE**: Defines scheduled processing such as interest or periodic charges.
- **FACILITY**: Defines linked facility behaviour, usually for current account credit services.
- **CARDISSUEFEE**: Defines fee handling for issuing a card.
- **ARRANGEMENT.RULES**: Product configuration section used by the T24 product setup.
- **PRODUCT.QUALIFIER.RULES**: Product configuration section used by the T24 product setup.
- **STATEMENT**: Defines account statement generation rules.
- **LIMITFEES**: Defines fees related to limits or overdrafts.
- **PAYFEES**: Defines payment-related fees.
- **RETURNFEES**: Product configuration section used by the T24 product setup.
- **NSFREVERSALFEES**: Product configuration section used by the T24 product setup.
- **BALANCE.AVAILABILITY**: Defines which balances are available for use.
- **CONSTRAINT**: Defines restrictions or controls on the product.
- **ACTIVITY.CHARGES**: Defines fees or charges linked to account activities.
- **PRESENTATION**: Product configuration section used by the T24 product setup.
- **PREFPRICING**: Defines preferential pricing rules.
- **DORCLOSEADVFEE**: Product configuration section used by the T24 product setup.
- **CLOSURE**: Defines how the account can be closed.
- **AGENT.COMMISSION**: Defines commission handling for agents or introducers.
- **BALANCE**: Product configuration section used by the T24 product setup.
- **CHEQUEWD**: Product configuration section used by the T24 product setup.
- **HIGHESTDEBIT**: Product configuration section used by the T24 product setup.
- **PERIODICCHARGES**: Product configuration section used by the T24 product setup.
- **REWARDS.POINTS**: Defines reward points handling.
- **TAX**: Defines tax handling for the product.
- **ALERTS**: Defines alert or notification behaviour.
- **BUNDLEINTEREST**: Product configuration section used by the T24 product setup.
- **CHARGE.OVERRIDE**: Defines whether normal charges can be overridden.
- **CRINTEREST**: Defines credit interest paid to the customer.
- **DRINTEREST**: Defines debit interest charged when the account is overdrawn.
- **LIMIT**: Defines overdraft or limit rules.
- **MESSAGING**: Product configuration section used by the T24 product setup.
- **DORMANCY**: Defines inactive or dormant account behaviour.
- **DORMANCYFEE**: Product configuration section used by the T24 product setup.
- **ACCOUNTING**: Defines accounting and posting behaviour for the account product.
- **ACTIVITY.MAPPING**: Maps business activities to product events or processing rules.
- **BALANCE.MAINTENANCE**: Defines balance maintenance rules, often currency-specific.
- **CUSTOMER**: Defines customer-related requirements for the account.
- **OFFICERS**: Defines officer or relationship manager assignment.
- **PAYOFF**: Defines payoff or settlement behaviour.
- **PRICINGADJUSTMENT**: Product configuration section used by the T24 product setup.

#### Calculation Rules
- **CHEQUEWD**: Counts cheque withdrawals. Source: COUNT.
- **HIGHESTDEBIT**: Tracks the highest debit balance. Source: DR.MAXIMUM, balance: CURBALANCE.
- **CRINTEREST**: Calculates credit interest on eligible balances. Source: CR.DAILY, balance: COMBINEDBAL.
- **DRINTEREST**: Calculates debit interest on overdrawn balances. Source: DR.DAILY, balance: COMBINEDBAL.
- **BUNDLEINTEREST**: Calculates interest for bundled balance behaviour. Source: CR.DAILY, balance: CURBALANCE.

#### JSON Files Belonging To This Product
- `currentaccount\AA.PRD.CAT.ACCOUNTING]62CURRENT.ACCOUNT-ACCOUNTING--20120614`: ACCOUNTING - Accounting Rule for Customer Accts.
- `currentaccount\AA.PRD.CAT.ACTIVITY.CHARGES]62CURRENT.ACCOUNT-ACTIVITY.CHARGES---20120614`: ACTIVITY.CHARGES - Current Account Charges.
- `currentaccount\AA.PRD.CAT.ACTIVITY.MAPPING]62CURRENT.ACCOUNT-ACTIVITY.MAPPING--20120614`: ACTIVITY.MAPPING - Accounts Transaction Mapping.
- `currentaccount\AA.PRD.CAT.AGENT.COMMISSION]62CURRENT.ACCOUNT-AGENT.COMMISSION--20120614`: AGENT.COMMISSION - Agent Commission.
- `currentaccount\AA.PRD.CAT.ALERTS]62CURRENT.ACCOUNT-ALERTS--20120614`: ALERTS - Account Alerts.
- `currentaccount\AA.PRD.CAT.BALANCE.AVAILABILITY]62CURRENT.ACCOUNT-BALANCE.AVAILABILITY--20120614`: BALANCE.AVAILABILITY - NSF Accounts Availability Param.
- `currentaccount\AA.PRD.CAT.BALANCE.MAINTENANCE]62CURRENT.ACCOUNT-BALANCE.MAINTENANCE-CAD--20120614`: BALANCE.MAINTENANCE - Fulle Negotiable, currency: CAD.
- `currentaccount\AA.PRD.CAT.BALANCE.MAINTENANCE]62CURRENT.ACCOUNT-BALANCE.MAINTENANCE-EUR--20120614`: BALANCE.MAINTENANCE - Fully Negotialbe, currency: EUR.
- `currentaccount\AA.PRD.CAT.BALANCE.MAINTENANCE]62CURRENT.ACCOUNT-BALANCE.MAINTENANCE-GBP--20120614`: BALANCE.MAINTENANCE - Fully Negotialbe, currency: GBP.
- `currentaccount\AA.PRD.CAT.BALANCE.MAINTENANCE]62CURRENT.ACCOUNT-BALANCE.MAINTENANCE-SGD--20120614`: BALANCE.MAINTENANCE - Fully Negotiable, currency: SGD.
- `currentaccount\AA.PRD.CAT.BALANCE.MAINTENANCE]62CURRENT.ACCOUNT-BALANCE.MAINTENANCE-USD--20120614`: BALANCE.MAINTENANCE - Fully Negotiable, currency: USD.
- `currentaccount\AA.PRD.CAT.CHARGE.OVERRIDE]62CURRENT.ACCOUNT-CHARGE.OVERRIDE--20120614`: CHARGE.OVERRIDE - Charge Override Record.
- `currentaccount\AA.PRD.CAT.CLOSURE]62CURRENT.ACCOUNT-CLOSURE--20120614`: CLOSURE - Closure for Current Accounts.
- `currentaccount\AA.PRD.CAT.CONSTRAINT]62CURRENT.ACCOUNT-CONSTRAINT--20120614`: CONSTRAINT - Constraint for Accounts.
- `currentaccount\AA.PRD.CAT.CUSTOMER]62CURRENT.ACCOUNT-CUSTOMER--20120614`: CUSTOMER - Negotiable.
- `currentaccount\AA.PRD.CAT.DORMANCY]62CURRENT.ACCOUNT-DORMANCY--20120614`: DORMANCY - Current Account Dormancy Condition.
- `currentaccount\AA.PRD.CAT.ELIGIBILITY]62CURRENT.ACCOUNT-ELIGIBILITY-CAD---20120614`: ELIGIBILITY - Age greater than 18 years, currency: CAD.
- `currentaccount\AA.PRD.CAT.ELIGIBILITY]62CURRENT.ACCOUNT-ELIGIBILITY-EUR---20120614`: ELIGIBILITY - Age greater than 18 years, currency: EUR.
- `currentaccount\AA.PRD.CAT.ELIGIBILITY]62CURRENT.ACCOUNT-ELIGIBILITY-GBP---20120614`: ELIGIBILITY - Age greater than 18 years, currency: GBP.
- `currentaccount\AA.PRD.CAT.ELIGIBILITY]62CURRENT.ACCOUNT-ELIGIBILITY-SGD---20120614`: ELIGIBILITY - Age greater than 18 years, currency: SGD.
- `currentaccount\AA.PRD.CAT.ELIGIBILITY]62CURRENT.ACCOUNT-ELIGIBILITY-USD---20120614`: ELIGIBILITY - Age greater than 18 years, currency: USD.
- `currentaccount\AA.PRD.CAT.FACILITY]62CURRENT.ACCOUNT-FACILITY---20120614`: FACILITY - Current Account Facilities.
- `currentaccount\AA.PRD.CAT.LIMIT]62CURRENT.ACCOUNT-LIMIT--20120614`: LIMIT - Default Overdraft Limit.
- `currentaccount\AA.PRD.CAT.OFFICERS]62CURRENT.ACCOUNT-OFFICERS---20120614`: OFFICERS - Retail Operations.
- `currentaccount\AA.PRD.CAT.PAYOFF]62CURRENT.ACCOUNT-PAYOFF--20120614`: PAYOFF - Accounts Payoff Condition.
- `currentaccount\AA.PRODUCT.CATALOG]62CURRENT.ACCOUNT`: PRODUCT.CATALOG - Current Account, currency: USD, GBP, EUR, SGD, CAD.
- `currentaccount\AA.PRD.CAT.AGENT.COMMISSION]62CURRENT.ACCOUNT-REWARDS.POINTS--20120614`: REWARDS.POINTS - Rewards Points.
- `currentaccount\AA.PRD.CAT.STATEMENT]62CURRENT.ACCOUNT-STATEMENT---20120614`: STATEMENT - Current Account Statement Condition.
- `currentaccount\AA.PRD.CAT.TAX]62CURRENT.ACCOUNT-TAX-CAD--20120614`: TAX - Tax on Account interest, currency: CAD.
- `currentaccount\AA.PRD.CAT.TAX]62CURRENT.ACCOUNT-TAX-EUR--20120614`: TAX - Tax on Account Interest, currency: EUR.
- `currentaccount\AA.PRD.CAT.TAX]62CURRENT.ACCOUNT-TAX-GBP--20120614`: TAX - Tax on Account Interest, currency: GBP.
- `currentaccount\AA.PRD.CAT.TAX]62CURRENT.ACCOUNT-TAX-SGD--20120614`: TAX - Tax on Account interest, currency: SGD.
- `currentaccount\AA.PRD.CAT.TAX]62CURRENT.ACCOUNT-TAX-USD--20120614`: TAX - Tax on Savings Account Interest, currency: USD.

### SAVINGS.ACCOUNT

- Business name: Savings Account
- Parent product: SAVINGS.PARENT.STD
- Product group: SAVINGS.ACCOUNTS
- Company code: GB0010001
- Supported currencies: USD

#### Main Features
- **ELIGIBILITY**: Defines who is allowed to open or use this product.
- **CRINTEREST**: Defines credit interest paid to the customer.
- **PREFPRICING**: Defines preferential pricing rules.
- **MGMTFEE**: Defines management or periodic maintenance fees.
- **SCHEDULE**: Defines scheduled processing such as interest or periodic charges.
- **STATEMENT**: Defines account statement generation rules.
- **LIMITFEES**: Defines fees related to limits or overdrafts.
- **PAYFEES**: Defines payment-related fees.
- **RETURNFEES**: Product configuration section used by the T24 product setup.
- **NSFREVERSALFEES**: Product configuration section used by the T24 product setup.
- **BALANCE.AVAILABILITY**: Defines which balances are available for use.
- **CONSTRAINT**: Defines restrictions or controls on the product.
- **ACTIVITY.CHARGES**: Defines fees or charges linked to account activities.
- **PRESENTATION**: Product configuration section used by the T24 product setup.
- **PRODUCT.QUALIFIER.RULES**: Product configuration section used by the T24 product setup.
- **DORCLOSEADVFEE**: Product configuration section used by the T24 product setup.
- **AGENT.COMMISSION**: Defines commission handling for agents or introducers.
- **ARRANGEMENT.RULES**: Product configuration section used by the T24 product setup.
- **MINBALFEE**: Product configuration section used by the T24 product setup.
- **TXNFEE**: Product configuration section used by the T24 product setup.
- **REWARDS.POINTS**: Defines reward points handling.
- **CLOSUREFEE**: Product configuration section used by the T24 product setup.
- **ACCOUNTING**: Defines accounting and posting behaviour for the account product.
- **ACTIVITY.MAPPING**: Maps business activities to product events or processing rules.
- **ALERTS**: Defines alert or notification behaviour.
- **BALANCE**: Product configuration section used by the T24 product setup.
- **BALANCE.MAINTENANCE**: Defines balance maintenance rules, often currency-specific.
- **CHARGE.OVERRIDE**: Defines whether normal charges can be overridden.
- **CLOSURE**: Defines how the account can be closed.
- **CUSTOMER**: Defines customer-related requirements for the account.
- **MESSAGING**: Product configuration section used by the T24 product setup.
- **OFFICERS**: Defines officer or relationship manager assignment.
- **TAX**: Defines tax handling for the product.
- **PAYOFF**: Defines payoff or settlement behaviour.
- **DORMANCY**: Defines inactive or dormant account behaviour.
- **DORMANCYFEE**: Product configuration section used by the T24 product setup.
- **ACCREPORTING**: Product configuration section used by the T24 product setup.
- **PRICINGADJUSTMENT**: Product configuration section used by the T24 product setup.

#### Calculation Rules
- **TXNFEE**: Calculates transaction fees from transaction amounts. Source: TXN.AMOUNT.
- **MINBALFEE**: Calculates a fee when minimum balance rules are not met. Source: TXN.AMOUNT.
- **CRINTEREST**: Calculates credit interest on eligible balances. Source: CR.DAILY, balance: CURBALANCE.

#### JSON Files Belonging To This Product
- `savingsaccount\AA.PRD.CAT.ACCOUNTING]62SAVINGS.ACCOUNT-ACCOUNTING--20120614`: ACCOUNTING - Accounting Rule for Customer Accts.
- `savingsaccount\AA.PRD.CAT.ACTIVITY.CHARGES]62SAVINGS.ACCOUNT-ACTIVITY.CHARGES---20120614`: ACTIVITY.CHARGES - Activity Chrgs - Savings Acct NSF.
- `savingsaccount\AA.PRD.CAT.ACTIVITY.MAPPING]62SAVINGS.ACCOUNT-ACTIVITY.MAPPING--20120614`: ACTIVITY.MAPPING - Accounts Transaction Mapping.
- `savingsaccount\AA.PRD.CAT.AGENT.COMMISSION]62SAVINGS.ACCOUNT-AGENT.COMMISSION--20120614`: AGENT.COMMISSION - Agent Commission.
- `savingsaccount\AA.PRD.CAT.ALERTS]62SAVINGS.ACCOUNT-ALERTS--20120614`: ALERTS - Account Alerts.
- `savingsaccount\AA.PRD.CAT.BALANCE.AVAILABILITY]62SAVINGS.ACCOUNT-BALANCE.AVAILABILITY--20120614`: BALANCE.AVAILABILITY - NSF Accounts Availability Param.
- `savingsaccount\AA.PRD.CAT.BALANCE.MAINTENANCE]62SAVINGS.ACCOUNT-BALANCE.MAINTENANCE-USD--20120614`: BALANCE.MAINTENANCE - Fully Negotiable, currency: USD.
- `savingsaccount\AA.PRD.CAT.CHARGE.OVERRIDE]62SAVINGS.ACCOUNT-CHARGE.OVERRIDE--20120614`: CHARGE.OVERRIDE - Charge Override Record.
- `savingsaccount\AA.PRD.CAT.CLOSURE]62SAVINGS.ACCOUNT-CLOSURE--20120614`: CLOSURE - Closure for Savings Accounts.
- `savingsaccount\AA.PRD.CAT.CONSTRAINT]62SAVINGS.ACCOUNT-CONSTRAINT--20120614`: CONSTRAINT - Constraint for Accounts.
- `savingsaccount\AA.PRD.CAT.CUSTOMER]62SAVINGS.ACCOUNT-CUSTOMER--20120614`: CUSTOMER - Negotiable.
- `savingsaccount\AA.PRD.CAT.DORMANCY]62SAVINGS.ACCOUNT-DORMANCY--20120614`: DORMANCY - Savings Accounts Dormancy Condition.
- `savingsaccount\AA.PRD.CAT.ELIGIBILITY]62SAVINGS.ACCOUNT-ELIGIBILITY-USD---20120614`: ELIGIBILITY - Resident at least 18 Years Old, currency: USD.
- `savingsaccount\AA.PRD.CAT.OFFICERS]62SAVINGS.ACCOUNT-OFFICERS---20120614`: OFFICERS - Retail Operations.
- `savingsaccount\AA.PRD.CAT.PAYOFF]62SAVINGS.ACCOUNT-PAYOFF--20120614`: PAYOFF - Accounts Payoff Condition.
- `savingsaccount\AA.PRODUCT.CATALOG]62SAVINGS.ACCOUNT`: PRODUCT.CATALOG - Savings Account, currency: USD.
- `savingsaccount\AA.PRD.CAT.AGENT.COMMISSION]62SAVINGS.ACCOUNT-REWARDS.POINTS--20120614`: REWARDS.POINTS - Rewards Points.
- `savingsaccount\AA.PRD.CAT.STATEMENT]62SAVINGS.ACCOUNT-STATEMENT---20120614`: STATEMENT - Savings Account Statement Condition.
- `savingsaccount\AA.PRD.CAT.TAX]62SAVINGS.ACCOUNT-TAX-USD--20120614`: TAX - Tax on Savings Account Interest, currency: USD.

## Comparison

- CURRENT.ACCOUNT has 42 catalog properties; SAVINGS.ACCOUNT has 38.
- Properties only in CURRENT.ACCOUNT: BUNDLEINTEREST, CARDISSUEFEE, CHEQUEWD, DRINTEREST, FACILITY, HIGHESTDEBIT, LIMIT, PERIODICCHARGES.
- Properties only in SAVINGS.ACCOUNT: ACCREPORTING, CLOSUREFEE, MINBALFEE, TXNFEE.
- File components only in CURRENT.ACCOUNT: FACILITY, LIMIT.
- File components only in SAVINGS.ACCOUNT: none.

## Layman Explanation

Think of each product folder as a rulebook for one bank account type. The catalog file says what the account product is. The other files define separate rules, such as tax, statements, customer eligibility, dormancy, account closure, balance rules, fees, interest, and accounting.

The current account setup is larger because it supports more currencies and includes limit/facility behaviour. The savings account setup is simpler and mainly focuses on savings behaviour such as credit interest, transaction fees, and minimum balance fees.
