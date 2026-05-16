#federal tax brackets 2025
FEDERAL_BRACKETS_2025 = [
    (0,       57375,         0.145),
    (57375,   114750,        0.205),
    (114750,  177882,        0.26),
    (177882,  253414,        0.29),
    (253414,  float('inf'),  0.33),
]

#provincial tax brackets 2025
PROVINCIAL_BRACKETS_2025 = [
    (0,       52886,         0.0505),
    (52886,   105775,        0.0915),
    (105775,  150000,        0.1116),
    (150000,  220000,        0.1216),
    (220000,  float('inf'),  0.1316),
]

FEDERAL_BPA_2025 = 16129
PROVINCIAL_BPA_2025 = 12747
FEDERAL_DTC_ELIGIBLE_2025 = 0.1502
FEDERAL_DTC_INELIGIBLE_2025 = 0.0903
PROVINCIAL_DTC_ELIGIBLE_2025 = 0.10
PROVINCIAL_DTC_INELIGIBLE_2025 = 0.029863


def calc_tax_bracket(taxable_income, brackets):
    total_tax = 0
    for lower, upper, rate in brackets:
        if taxable_income < lower:
            continue
        elif lower <= taxable_income <= upper:
            total_tax = total_tax + ((taxable_income - lower) * rate)
        elif taxable_income > upper:
            total_tax = total_tax + ((upper - lower) * rate)
    return total_tax


def calc_tax(inputs: dict) -> dict:
    apply_bpa = inputs.get("apply_bpa", True)

    capital_gains = inputs.get("capital_gains", 0)
    eligible_dividends = inputs.get("eligible_dividends", 0)
    ineligible_dividends = inputs.get("ineligible_dividends", 0)
    employment_income = inputs.get("employment_income", 0)
    interest_income = inputs.get("interest_income", 0)

    taxable_capital_gains = capital_gains * 0.50
    grossed_up_eligible_dividends = (eligible_dividends * 0.38) + eligible_dividends
    grossed_up_ineligible_dividends = (ineligible_dividends * 0.15) + ineligible_dividends
    total_income = (employment_income + interest_income + taxable_capital_gains +
                    grossed_up_eligible_dividends + grossed_up_ineligible_dividends)

    rrsp_contribution = inputs.get("rrsp_contribution", 0)
    union_dues = inputs.get("union_dues", 0)
    student_loan_interest = inputs.get("student_loan_interest", 0)
    child_care_expenses = inputs.get("child_care_expenses", 0)
    moving_expenses = inputs.get("moving_expenses", 0)
    total_deductions = (rrsp_contribution + union_dues + student_loan_interest + child_care_expenses
                                 + moving_expenses)

    net_income = total_income - total_deductions
    taxable_income = net_income

    federal_tax = calc_tax_bracket(taxable_income, FEDERAL_BRACKETS_2025)
    provincial_tax = calc_tax_bracket(taxable_income, PROVINCIAL_BRACKETS_2025)

    if apply_bpa:
        federal_bpa_credit = FEDERAL_BPA_2025 * FEDERAL_BRACKETS_2025[0][2]
        provincial_bpa_credit = PROVINCIAL_BPA_2025 * PROVINCIAL_BRACKETS_2025[0][2]
    else:
        federal_bpa_credit = 0
        provincial_bpa_credit = 0

    federal_eligible_dtc = grossed_up_eligible_dividends * FEDERAL_DTC_ELIGIBLE_2025
    federal_ineligible_dtc = grossed_up_ineligible_dividends * FEDERAL_DTC_INELIGIBLE_2025
    federal_total_credits = federal_bpa_credit + federal_eligible_dtc + federal_ineligible_dtc
    federal_tax_payable = max(0, federal_tax - federal_total_credits)

    provincial_eligible_dtc = grossed_up_eligible_dividends * PROVINCIAL_DTC_ELIGIBLE_2025
    provincial_ineligible_dtc = grossed_up_ineligible_dividends * PROVINCIAL_DTC_INELIGIBLE_2025
    provincial_total_credits = provincial_bpa_credit + provincial_eligible_dtc + provincial_ineligible_dtc
    provincial_tax_payable = max(0, provincial_tax - provincial_total_credits)

    return {
        "step_2_total_income": {
            "Annual Employment Income": employment_income,
            "Interest Income": interest_income,
            "Capital Gains (50% taxable)": taxable_capital_gains,
            "Grossed Up Eligible Dividends": grossed_up_eligible_dividends,
            "Grossed Up Ineligible Dividends": grossed_up_ineligible_dividends,
            "Total Income": total_income,
        },
        "step_3_net_income": {
            "RRSP contribution": rrsp_contribution,
            "Union Dues": union_dues,
            "Student Loan Interest": student_loan_interest,
            "Child Care Expenses": child_care_expenses,
            "Moving Expenses": moving_expenses,
            "Total Deductions": total_deductions,
            "Net Income": net_income,
        },
        "step_4_taxable_income": {
            "Net Income": net_income,
            "Taxable Income": taxable_income,
        },
        "step_5_federal_tax": {
            "Federal Tax Before Credits": round(federal_tax, 3),
        },
        "step_6_provincial_tax": {
            "Provincial Tax Before Credits": round(provincial_tax, 3),
        },
        "step_7_federal_tax_payable": {
            "Federal Tax Before Credits": round(federal_tax, 3),
            "Federal BPA Amount": FEDERAL_BPA_2025,
            "Federal BPA Credit Rate": f"{FEDERAL_BRACKETS_2025[0][2]:.2%}",
            "Federal BPA Credit": round(federal_bpa_credit, 3),
            "Federal Eligible DTC Rate": f"{FEDERAL_DTC_ELIGIBLE_2025:.2%}",
            "Federal Eligible DTC": round(federal_eligible_dtc, 3),
            "Federal Ineligible DTC Rate": f"{FEDERAL_DTC_INELIGIBLE_2025:.2%}",
            "Federal Ineligible DTC": round(federal_ineligible_dtc, 3),
            "Total Federal Credits": round(federal_total_credits, 3),
            "Federal Tax Payable": round(federal_tax_payable, 3),
        },
        "step_8_provincial_tax_payable": {
            "Provincial Tax Before Credits": round(provincial_tax, 3),
            "Provincial BPA Amount": PROVINCIAL_BPA_2025,
            "Provincial BPA Credit Rate": f"{PROVINCIAL_BRACKETS_2025[0][2]:.2%}",
            "Provincial BPA Credit": round(provincial_bpa_credit, 3),
            "Provincial Eligible DTC Rate": f"{PROVINCIAL_DTC_ELIGIBLE_2025:.2%}",
            "Provincial Eligible DTC": round(provincial_eligible_dtc, 3),
            "Provincial Ineligible DTC Rate": f"{PROVINCIAL_DTC_INELIGIBLE_2025:.2%}",
            "Provincial Ineligible DTC": round(provincial_ineligible_dtc, 3),
            "Total Provincial Credits": round(provincial_total_credits, 3),
            "Provincial Tax Payable": round(provincial_tax_payable, 3),
        },
    }


if __name__ == "__main__":
    steve = {
        "employment_income": 55000,
        "rrsp_contribution": 5000,
        "union_dues": 345,
    }
    result = calc_tax(steve)
    print(result)
