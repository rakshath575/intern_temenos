# T24 AI Product Brief

This document is written as source context for an AI model that needs to explain the two T24 Arrangement Architecture account products in the `currentaccount` and `savingsaccount` folders.

## What The Folders Represent

Each folder is a product rulebook. The `AA.PRODUCT.CATALOG` file identifies the product and links the product to many product properties. The `AA.PRD.CAT.*` files define the detailed behavior for each property, such as eligibility, balance availability, statements, tax, closure, dormancy, accounting, activity charges, and currency-specific setup.

- `currentaccount`: T24 product `CURRENT.ACCOUNT`, business name `Current Account`.
- `savingsaccount`: T24 product `SAVINGS.ACCOUNT`, business name `Savings Account`.

## Executive Brief

`CURRENT.ACCOUNT` is a multi-currency transactional account. It supports USD, GBP, EUR, SGD, and CAD. It is broader than the savings product because it includes current-account services such as facilities, cheque/card-related behavior, overdraft or limit handling, debit interest, highest debit tracking, and bundled interest.

`SAVINGS.ACCOUNT` is a USD savings product. It is focused on customer eligibility, credit interest, transaction fees, minimum balance fee behavior, statements, withholding tax on credit interest, dormancy, and closure.

## Current Account

### Product Identity

- Product code: `CURRENT.ACCOUNT`
- Business name: Current Account
- Parent product: `CURRENT.PARENT.STD`
- Product group: `CURRENT.ACCOUNTS`
- Company code in files: `GB0010001`
- Effective date in catalog: `20120614`
- Supported currencies: USD, GBP, EUR, SGD, CAD
- File count: 33
- Catalog properties: 42
- Calculation rules: 5

### Business Meaning

The current account is an everyday operating account for customers who need transactional banking. It is configured for multiple currencies and includes operational banking services such as card issue, cheque issue, cash pool, funding, liquidation, direct debit, standing order, stop-payment setup/amendment, and CASS.

The product is not only a deposit account. It also supports credit/borrowing-style behavior through limit and facility setup, debit interest, highest debit tracking, and overdraft processing.

### Eligibility

Eligibility is configured separately for CAD, EUR, GBP, SGD, and USD. Each currency-specific eligibility file says the customer must be older than 18 years.

Key fields:

- `custStaticReview`: `YES`
- `periodicReview`: `YES`
- `reviewFrequency`: yearly
- Rule: `CUSTOMER.AGE.LT.18`
- Failure action: `CHANGE.PRODUCT`
- Default fallback product: `CURRENT.DEFAULT`

AI explanation: the account is intended for adult customers. T24 periodically reviews eligibility. If the customer fails the age rule, the system is configured to move/change them to the default current product.

### Currency Setup

The catalog supports five currencies: USD, GBP, EUR, SGD, and CAD. The product also has currency-specific records for:

- Eligibility: one record per supported currency.
- Balance maintenance: one record per supported currency.
- Tax: one record per supported currency.

AI explanation: the product has a multi-currency design. The same current-account product can operate across the listed currencies, but some controls are repeated at currency level so the bank can maintain currency-specific behavior.

### Balance And Overdraft Behavior

The balance availability component is named `NSF Accounts Availability Param`. It controls how the usable balance and overdrawn behavior work.

Important fields:

- `creditCheck`: `COMPONENT`
- `overdraftProcessing`: `YES`
- `overdraftGrace`: `1D`
- `availBalUpd`: `DEBITS`
- `odChargeRevAction`: `REVERSE`
- Tolerance amounts: USD 5.00 and JPY 500.00

AI explanation: the account has component-level credit checking and supports overdraft processing. Available balance is affected by debit activity. Some activities may settle or reject based on credit check and usable balance rules.

### Facilities And Limits

The current account has a `FACILITY` component and a `LIMIT` component.

Facility services include:

- Card issue
- Cash pool
- Cheque issue
- Funding
- Liquidate
- Main sweep
- Surplus sweep
- Direct debit
- Standing order
- Stop-payment setup and amendment
- CASS

Facility description: `First Debit Card Free - Add-on Card 10USD - Unlimited Cheque`

Limit setup:

- `limitReference`: `100`
- `singleLimit`: `Y`
- `allowNetting`: `YES`
- `limitAmount`: `0.00`
- `limitSerial`: `NEW`
- `defaultNegotiable`: `YES`

AI explanation: the account is designed for richer current-account operations. It can be linked to account limits and facilities, and some limit attributes may be negotiable while tolerance and overdraft status attributes are non-negotiable.

### Interest And Calculations

The catalog defines five calculation rules:

- `CHEQUEWD`: count-based cheque withdrawal calculation.
- `HIGHESTDEBIT`: tracks the highest debit balance using `DR.MAXIMUM` on `CURBALANCE`.
- `CRINTEREST`: calculates credit interest daily using `CR.DAILY` on `COMBINEDBAL`.
- `DRINTEREST`: calculates debit interest daily using `DR.DAILY` on `COMBINEDBAL`.
- `BUNDLEINTEREST`: calculates bundled credit interest daily using `CR.DAILY` on `CURBALANCE`.

AI explanation: the account pays or calculates credit interest, charges debit interest when the customer owes money, tracks maximum debit exposure, and supports cheque withdrawal counting and bundled interest behavior.

### Fees And Charges

The current account catalog includes multiple fee-related properties, including management fees, payment fees, limit fees, return fees, NSF reversal fees, card issue fee, dormancy fee, periodic charges, and dormant closure advice fee.

The activity charges file maps charges to account events such as:

- Dormancy schedule charges for inactive, dormant, and unclaimed statuses.
- Limit-related charges.
- Payment outside limit.
- Return outside/within limit.
- Reversal activity.

AI explanation: charges are event-driven. T24 can apply charges when the customer performs certain activities or when the account reaches lifecycle states such as dormancy.

### Statements And Customer Communication

Statement setup:

- Statement condition: `Current Account Statement Condition`
- Interest statement name: `MONTHLY`
- Debit interest and credit interest statement frequency: monthly
- Statement info properties: `DRINTEREST`, `CRINTEREST`, `MGMTFEE`
- Detailed statement: `YES`
- Closing advice: `Y`
- Tax advice: `NO`
- Statement add-ons: balance summary and rate change
- Statement output type: `AR.STATEMENT`

AI explanation: current-account statements are monthly and include interest and management-fee information. Customers receive detailed statements with balance summary and rate-change add-ons.

### Tax

Tax setup exists for CAD, EUR, GBP, SGD, and USD. Each tax record links withholding tax condition `WHT` to `CRINTEREST`.

AI explanation: when credit interest is paid, withholding tax treatment can apply per currency.

### Dormancy

Dormancy setup:

- `INACTIVE` after 12 months, with 10 days notice, monthly charge and notice frequency, auto reset enabled.
- `DORMANT` after 24 months, monthly charge and notice frequency, auto reset enabled.
- `CLOSEREADY` after 31 months.
- `UNCLAIMED` after 5 months.

Exceptions include customer-private checks, account restriction checks, working balance greater/equal local-currency 100, and working balance less than 0.

AI explanation: inactive accounts move through a dormancy lifecycle. Customer or account activity can reset statuses, while certain exception rules can stop or alter dormancy handling.

### Closure

Closure setup:

- Closure type: `BALANCE`
- Closure method: `AUTOMATIC`
- Closure activity: `ACCOUNTS-SETTLE-PAYOFF`
- Posting restriction: `90`
- Closure period: 5 days
- Default negotiable: `YES`
- Waivable classes: interest property `CRINTEREST`, charge property `MGMTFEE`, and periodic charges

AI explanation: the current account can close automatically based on balance/payoff behavior. The setup allows some closure-related interest or charge items to be waived.

### Operational Accounting

Accounting setup is shared in style with the savings product:

- Default credit movement: `890`
- Default debit movement: `891`
- Reverse credit/debit movement type: `MVT`
- Adjustment option: `NEXT.CAP`
- Charge consolidation: net
- Tax consolidation: itemized

AI explanation: this tells T24 how to post account movements, charges, interest, and tax into the bank's internal accounting books.

## Savings Account

### Product Identity

- Product code: `SAVINGS.ACCOUNT`
- Business name: Savings Account
- Parent product: `SAVINGS.PARENT.STD`
- Product group: `SAVINGS.ACCOUNTS`
- Company code in files: `GB0010001`
- Effective date in catalog: `20120614`
- Supported currency: USD
- File count: 19
- Catalog properties: 38
- Calculation rules: 3

### Business Meaning

The savings account is a USD deposit product focused on holding customer funds and paying credit interest. Compared with the current account, it has fewer operational facility/limit files and no debit-interest calculation. Its distinctive savings behavior includes transaction fee and minimum-balance fee calculations.

### Eligibility

The savings eligibility file is USD-specific and says the customer must be resident and at least 18 years old.

Key fields:

- `custStaticReview`: `YES`
- `periodicReview`: `YES`
- `reviewFrequency`: yearly
- Rules: `CUSTOMER.AGE.LT.18`, `IS.CUSTOMER.FOREIGNER`
- Failure action: `CHANGE.PRODUCT`
- Default fallback product: `SAVINGS.DEFAULT`

AI explanation: the savings account is intended for adult resident customers. If a customer is under 18 or treated as foreign by the configured rule, T24 changes the customer/product setup to the default savings product.

### Currency Setup

The product supports USD only. The supporting files have USD-specific eligibility, balance maintenance, and tax setup.

AI explanation: this is a single-currency product, so the AI should not describe it as multi-currency.

### Balance Behavior

The savings product uses the same balance availability style as the current account:

- `creditCheck`: `COMPONENT`
- `overdraftProcessing`: `YES`
- `overdraftGrace`: `1D`
- `availBalUpd`: `DEBITS`
- Tolerance amounts: USD 5.00 and JPY 500.00

AI explanation: even though this is a savings product, the configuration still includes insufficient-funds/available-balance controls.

### Interest And Calculations

The catalog defines three calculation rules:

- `TXNFEE`: transaction fee calculation based on `TXN.AMOUNT`.
- `MINBALFEE`: minimum balance fee calculation based on `TXN.AMOUNT`.
- `CRINTEREST`: credit interest calculation using `CR.DAILY` on `CURBALANCE`.

AI explanation: the savings account pays credit interest on eligible current balance and can calculate fees from transactions and minimum-balance behavior.

### Fees And Charges

The savings catalog includes management fees, transaction fees, minimum balance fees, payment fees, limit fees, return fees, NSF reversal fees, closure fee, dormancy fee, and dormant closure advice fee.

The activity charges file has `autoSettle` set to `YES` and maps charges to events such as:

- Internal cashback arrangement charged with `TXNFEE`.
- Payoff settlement charged with `CLOSUREFEE`.
- Dormancy schedule charges for inactive, dormant, and unclaimed statuses.
- Limit/payment/return/reversal events.

AI explanation: fees are triggered by customer actions and lifecycle events. The product can automatically settle relevant charges.

### Statements And Customer Communication

Statement setup:

- Statement condition: `Savings Account Statement Condition`
- Interest statement name: `QUATERLY` in the source file
- Credit interest statement frequency: every 3 months
- Statement info properties: `CRINTEREST`, `MGMTFEE`
- Detailed statement: `YES`
- Closing advice: `Y`
- Tax advice: `NO`
- Statement add-ons: balance summary and rate change
- Statement output type: `AR.STATEMENT`

AI explanation: the savings account produces detailed quarterly-style statements focused on credit interest and management fee information.

### Tax

The USD tax record links withholding tax condition `WHT` to `CRINTEREST`.

AI explanation: tax applies to savings account credit interest through the withholding tax condition.

### Dormancy

Dormancy setup matches the current account:

- `INACTIVE` after 12 months, with 10 days notice, monthly charge and notice frequency, auto reset enabled.
- `DORMANT` after 24 months, monthly charge and notice frequency, auto reset enabled.
- `CLOSEREADY` after 31 months.
- `UNCLAIMED` after 5 months.

AI explanation: the savings account also moves through inactive, dormant, close-ready, and unclaimed states when there is no qualifying activity.

### Closure

Closure setup:

- Closure type: `BALANCE`
- Closure method: `AUTOMATIC`
- Closure activity: `ACCOUNTS-SETTLE-PAYOFF`
- Posting restriction: `90`
- Online closure: `YES`
- Default negotiable: `YES`

AI explanation: the savings account can be closed automatically through payoff/settlement behavior, and online closure is allowed by the configuration.

### Operational Accounting

Accounting setup:

- Default credit movement: `890`
- Default debit movement: `891`
- Reverse credit/debit movement type: `MVT`
- Adjustment option: `NEXT.CAP`
- Charge consolidation: net
- Tax consolidation: itemized

AI explanation: the product has accounting rules for posting movements, interest, charges, and tax to the correct internal bank accounts.

## Product Comparison

Current Account is broader and more operationally complex:

- Supports five currencies: USD, GBP, EUR, SGD, CAD.
- Has currency-specific eligibility, tax, and balance-maintenance files for each supported currency.
- Includes `FACILITY` and `LIMIT` component files.
- Includes debit interest, highest debit, cheque withdrawal, and bundled interest calculations.
- Has current-account services such as card issue, cheque issue, direct debit, standing order, sweeps, stop payments, and CASS.

Savings Account is narrower and savings-focused:

- Supports USD only.
- Has adult resident eligibility.
- Includes transaction fee and minimum balance fee calculations.
- Has credit interest but no debit interest calculation in the catalog.
- Allows online closure.

Shared behavior:

- Both are T24 Arrangement Architecture account products.
- Both have accounting, activity mapping, activity charges, alerts, balance availability, balance maintenance, charge override, closure, constraint, customer, dormancy, eligibility, officers, payoff, rewards, statement, and tax setup.
- Both link withholding tax `WHT` to credit interest.
- Both use detailed statements with balance summary and rate change add-ons.
- Both use dormancy states: inactive, dormant, close-ready, and unclaimed.

## AI Model Guidance

When the model briefs these products, it should answer in business language first and technical T24 language second.

For `CURRENT.ACCOUNT`, the model should say:

> This is a multi-currency current account for daily banking and operating-account activity. It supports customer eligibility checks, facilities, overdraft/limit controls, credit and debit interest, cheque/card-related behavior, statements, tax, dormancy, closure, charges, and accounting.

For `SAVINGS.ACCOUNT`, the model should say:

> This is a USD savings account for eligible resident adult customers. It focuses on holding balances, paying credit interest, applying transaction/minimum-balance and other product charges, producing statements, handling tax on credit interest, and managing dormancy and closure.

The model should avoid saying the savings account is multi-currency. It should avoid saying the current account is only a deposit product, because the current-account configuration includes limit, facility, overdraft, debit-interest, and highest-debit behavior.
