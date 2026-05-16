import streamlit as st
import plotly.graph_objects as go
from tax_calc import (
    calc_tax,
    FEDERAL_BRACKETS_2025,
    PROVINCIAL_BRACKETS_2025,
    FEDERAL_BPA_2025,
    PROVINCIAL_BPA_2025,
)

# ============================================================================
# PAGE CONFIG
# ============================================================================
st.set_page_config(
    page_title="Canadian Tax Calculator",
    page_icon="🍁",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for polish
st.markdown("""
<style>
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }
    h1 {
        font-weight: 700;
        letter-spacing: -1px;
    }
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        opacity: 0.7;
    }
    div[data-testid="stExpander"] {
        background: rgba(255,255,255,0.02);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        background: rgba(255,255,255,0.04);
        border-radius: 8px;
        padding: 8px 16px;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# SIDEBAR: INPUTS
# ============================================================================
with st.sidebar:
    st.markdown("### 🍁 Tax Calculator")
    st.caption("Canada · Ontario · 2025")
    st.divider()

    # MODE TOGGLE - prominent at top
    st.markdown("**Mode**")
    apply_bpa = st.toggle(
        "Apply Basic Personal Amount (BPA)",
        value=True,
        help="The Basic Personal Amount is a non-refundable tax credit every Canadian gets. "
             "ON = standard tax return with BPA applied. OFF = see what your tax would look like without it.",
    )
    if apply_bpa:
        st.success("With BPA")
    else:
        st.warning("Without BPA")

    with st.expander("What is BPA?"):
        st.markdown(
            "The **Basic Personal Amount** is the chunk of income every Canadian can earn tax-free. "
            "For 2025, it's **\\$16,129 federally** and **\\$12,747 in Ontario**.\n\n"
            "It works as a **non-refundable tax credit** — meaning it reduces the tax you owe "
            "but won't create a refund on its own. The actual dollar savings is the BPA × lowest "
            "bracket rate (so \\$16,129 × 14.5% = \\$2,338.71 federal savings for everyone).\n\n"
            "Toggling this off can be useful for comparing against textbook examples that "
            "show gross bracket-based tax without credits applied."
        )

    st.divider()

    # INCOME INPUTS
    st.markdown("**Income**")
    employment_income = st.number_input(
        "Employment Income",
        min_value=0, value=55000, step=1000,
        help="Your annual T4 salary, before any deductions."
    )
    eligible_dividends = st.number_input(
        "Eligible Dividends",
        min_value=0, value=0, step=500,
        help="Dividends from large Canadian corporations (38% gross-up applies)."
    )
    ineligible_dividends = st.number_input(
        "Ineligible Dividends",
        min_value=0, value=0, step=500,
        help="Dividends from small Canadian-controlled private corporations (15% gross-up)."
    )
    capital_gains = st.number_input(
        "Capital Gains (Raw)",
        min_value=0, value=0, step=500,
        help="Raw gain from selling assets. Only 50% is taxable per CRA rules."
    )
    interest_income = st.number_input(
        "Interest Income",
        min_value=0, value=0, step=100,
        help="Interest from savings, GICs, bonds. Fully taxable."
    )

    st.divider()

    # DEDUCTIONS
    st.markdown("**Deductions**")
    rrsp_contribution = st.number_input("RRSP Contribution", min_value=0, value=0, step=500)
    union_dues = st.number_input("Union Dues", min_value=0, value=0, step=50)
    student_loan_interest = st.number_input("Student Loan Interest", min_value=0, value=0, step=50)
    child_care_expenses = st.number_input("Child Care Expenses", min_value=0, value=0, step=500)
    moving_expenses = st.number_input("Moving Expenses", min_value=0, value=0, step=500)

# Build inputs dict
inputs = {
    "employment_income": employment_income,
    "eligible_dividends": eligible_dividends,
    "ineligible_dividends": ineligible_dividends,
    "capital_gains": capital_gains,
    "interest_income": interest_income,
    "rrsp_contribution": rrsp_contribution,
    "union_dues": union_dues,
    "student_loan_interest": student_loan_interest,
    "child_care_expenses": child_care_expenses,
    "moving_expenses": moving_expenses,
    "apply_bpa": apply_bpa,
}

# Run calc
result = calc_tax(inputs)

# Pull key numbers
total_income = result["step_2_total_income"]["Total Income"]
total_deductions = result["step_3_net_income"]["Total Deductions"]
taxable_income = result["step_4_taxable_income"]["Taxable Income"]
federal_tax_gross = result["step_5_federal_tax"]["Federal Tax Before Credits"]
provincial_tax_gross = result["step_6_provincial_tax"]["Provincial Tax Before Credits"]
federal_payable = result["step_7_federal_tax_payable"]["Federal Tax Payable"]
provincial_payable = result["step_8_provincial_tax_payable"]["Provincial Tax Payable"]
federal_total_credits = result["step_7_federal_tax_payable"]["Total Federal Credits"]
provincial_total_credits = result["step_8_provincial_tax_payable"]["Total Provincial Credits"]
total_tax = federal_payable + provincial_payable
take_home = total_income - total_tax
total_credits = federal_total_credits + provincial_total_credits

# Marginal rate: rate on the next dollar earned (still in current bracket)
def get_marginal_rate(income, brackets):
    for lower, upper, rate in brackets:
        if lower <= income < upper:
            return rate
    return brackets[-1][2]

federal_marginal = get_marginal_rate(taxable_income, FEDERAL_BRACKETS_2025)
provincial_marginal = get_marginal_rate(taxable_income, PROVINCIAL_BRACKETS_2025)
combined_marginal = federal_marginal + provincial_marginal

# Average rate: total tax for that jurisdiction / taxable income
# (Uses taxable income as denominator, matching textbook conventions)
federal_avg_rate = (federal_payable / taxable_income) if taxable_income > 0 else 0
provincial_avg_rate = (provincial_payable / taxable_income) if taxable_income > 0 else 0
combined_avg_rate = (total_tax / taxable_income) if taxable_income > 0 else 0

# ============================================================================
# MAIN PAGE
# ============================================================================
st.title("Canadian Tax Calculator")
st.caption("Live, educational, and built around the standard 7-step Canadian tax return process. Ontario · 2025.")

# --- INTRO HINT: shows when employment income is still the default ($55,000)
# and no other meaningful inputs have been entered. Auto-hides once user
# starts interacting so it doesn't get in the way.
has_user_interacted = (
    employment_income != 55000
    or eligible_dividends > 0
    or ineligible_dividends > 0
    or capital_gains > 0
    or interest_income > 0
    or rrsp_contribution > 0
    or union_dues > 0
    or student_loan_interest > 0
    or child_care_expenses > 0
    or moving_expenses > 0
    or apply_bpa is False
)

if not has_user_interacted:
    st.info(
        "👈 **Start here:** Enter your income and deductions in the sidebar on the left. "
        "Numbers below update live as you type. Toggle **BPA mode** on/off to see how the "
        "Basic Personal Amount affects your tax.",
        icon="ℹ️",
    )

# --- HERO METRICS ---
st.markdown("### Your numbers")
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Take-Home Pay", f"${take_home:,.2f}",
              delta=f"{(take_home/total_income*100):.1f}% of income" if total_income > 0 else None,
              delta_color="off")
with c2:
    st.metric("Total Tax", f"${total_tax:,.2f}",
              delta=f"{combined_avg_rate*100:.1f}% average" if taxable_income > 0 else None,
              delta_color="off")
with c3:
    st.metric("Federal Tax", f"${federal_payable:,.2f}")
with c4:
    st.metric("Provincial Tax", f"${provincial_payable:,.2f}")

# --- RATES ROW: federal first, then provincial ---
st.markdown("**Tax rates**")
rc1, rc2, rc3, rc4 = st.columns(4)
with rc1:
    st.metric("Federal Marginal", f"{federal_marginal*100:.2f}%",
              help="The federal rate on your NEXT dollar earned. Used when calculating "
                   "the federal portion of a raise. Your current bracket's rate.")
with rc2:
    st.metric("Federal Average", f"{federal_avg_rate*100:.2f}%",
              help="Federal tax paid ÷ taxable income. The 'average federal tax rate' "
                   "used in textbook calculations. Always lower than marginal in a progressive system.")
with rc3:
    st.metric("Provincial Marginal", f"{provincial_marginal*100:.2f}%",
              help="The Ontario rate on your NEXT dollar earned.")
with rc4:
    st.metric("Provincial Average", f"{provincial_avg_rate*100:.2f}%",
              help="Provincial tax paid ÷ taxable income.")

# --- COMBINED ROW ---
cc1, cc2, cc3 = st.columns(3)
with cc1:
    st.metric("Combined Marginal", f"{combined_marginal*100:.2f}%",
              help="Federal marginal + Provincial marginal. The TOTAL rate on your next dollar. "
                   "Use this when deciding on a raise or RRSP contribution.")
with cc2:
    st.metric("Combined Average", f"{combined_avg_rate*100:.2f}%",
              help="Total tax paid ÷ taxable income. Your true overall tax rate.")
with cc3:
    st.metric("Tax Credits Saved", f"${total_credits:,.2f}",
              help="How much less tax you owe thanks to BPA and dividend tax credits.")

st.divider()

# ============================================================================
# BRACKET VISUALIZATION
# ============================================================================
st.markdown("### How your income fills the brackets")
st.caption("Each bracket only taxes the portion of income inside it. This is what 'progressive taxation' means.")

def make_bracket_fill_chart(income, brackets, title, color_fill, color_empty):
    """Horizontal stacked bar showing each bracket's fill level."""
    bracket_labels = []
    filled_amounts = []
    empty_amounts = []
    fill_pcts = []

    for i, (lower, upper, rate) in enumerate(brackets):
        # Make label — use "X+" instead of "∞" for the top bracket
        if upper == float('inf'):
            label = f"B{i+1}: ${lower:,.0f}+<br>@ {rate*100:.2f}%"
        else:
            label = f"B{i+1}: ${lower:,.0f}–${upper:,.0f}<br>@ {rate*100:.2f}%"
        bracket_labels.append(label)

        # Calculate fill for THIS bracket
        if income <= lower:
            filled = 0
        elif income >= upper:
            filled = upper - lower if upper != float('inf') else 0  # don't fill infinite bracket
        else:
            filled = income - lower

        # Total bracket width (capped for infinity)
        if upper == float('inf'):
            width = max(50000, filled + 20000)  # show some width
        else:
            width = upper - lower

        empty = width - filled

        filled_amounts.append(filled)
        empty_amounts.append(empty)
        fill_pcts.append((filled / width * 100) if width > 0 else 0)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=bracket_labels,
        x=filled_amounts,
        orientation='h',
        marker=dict(color=color_fill, line=dict(color=color_fill, width=0)),
        name='Filled',
        hovertemplate='<b>%{y}</b><br>Income in bracket: $%{x:,.0f}<extra></extra>',
        text=[f"${f:,.0f}" if f > 0 else "" for f in filled_amounts],
        textposition='inside',
        textfont=dict(color='#0A0E1A', size=11, family='sans-serif'),
        insidetextanchor='start',
    ))
    fig.add_trace(go.Bar(
        y=bracket_labels,
        x=empty_amounts,
        orientation='h',
        marker=dict(color=color_empty, line=dict(color=color_empty, width=0)),
        name='Remaining',
        hoverinfo='skip',
    ))

    fig.update_layout(
        barmode='stack',
        title=dict(text=title, font=dict(size=15, color='#F5F5F7'), x=0),
        showlegend=False,
        height=320,
        margin=dict(l=10, r=10, t=40, b=10),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#F5F5F7', family='sans-serif'),
        xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        yaxis=dict(showgrid=False, autorange='reversed'),
        bargap=0.3,
    )
    return fig

bcol1, bcol2 = st.columns(2)
with bcol1:
    fig_fed = make_bracket_fill_chart(
        taxable_income, FEDERAL_BRACKETS_2025,
        "🇨🇦 Federal brackets", "#00D9B5", "rgba(0, 217, 181, 0.12)"
    )
    st.plotly_chart(fig_fed, use_container_width=True)
with bcol2:
    fig_prov = make_bracket_fill_chart(
        taxable_income, PROVINCIAL_BRACKETS_2025,
        "🏛️ Ontario brackets", "#FF6B9D", "rgba(255, 107, 157, 0.12)"
    )
    st.plotly_chart(fig_prov, use_container_width=True)

st.divider()

# ============================================================================
# PER-BRACKET TAX CONTRIBUTION
# ============================================================================
st.markdown("### How much tax came from each bracket")
st.caption("This is the actual dollar amount each bracket contributed to your total tax bill.")

def make_bracket_tax_chart(income, brackets, color):
    """Bar chart of dollars taxed per bracket."""
    labels = []
    amounts = []
    for i, (lower, upper, rate) in enumerate(brackets):
        if income <= lower:
            tax = 0
        elif income >= upper:
            tax = (upper - lower) * rate if upper != float('inf') else 0
        else:
            tax = (income - lower) * rate
        labels.append(f"B{i+1}<br>{rate*100:.2f}%")
        amounts.append(tax)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=labels,
        y=amounts,
        marker=dict(color=color, line=dict(color=color, width=0)),
        text=[f"${a:,.0f}" if a > 0 else "" for a in amounts],
        textposition='outside',
        textfont=dict(color='#F5F5F7', size=12),
        hovertemplate='<b>%{x}</b><br>Tax: $%{y:,.2f}<extra></extra>',
    ))
    fig.update_layout(
        height=300,
        margin=dict(l=10, r=10, t=20, b=20),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#F5F5F7', family='sans-serif'),
        xaxis=dict(showgrid=False, zeroline=False),
        yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.06)', zeroline=False,
                   tickformat=',', tickprefix='$'),
        showlegend=False,
    )
    return fig

tcol1, tcol2 = st.columns(2)
with tcol1:
    st.markdown("**Federal**")
    st.plotly_chart(make_bracket_tax_chart(taxable_income, FEDERAL_BRACKETS_2025, "#00D9B5"),
                    use_container_width=True)
with tcol2:
    st.markdown("**Provincial (Ontario)**")
    st.plotly_chart(make_bracket_tax_chart(taxable_income, PROVINCIAL_BRACKETS_2025, "#FF6B9D"),
                    use_container_width=True)

st.divider()

# ============================================================================
# "WHAT IF I EARNED MORE?" CALCULATOR
# ============================================================================
st.markdown("### What if you earned more?")
st.caption("Drag the slider to simulate a raise. See how much you'd actually keep after marginal tax.")

extra = st.slider("Extra income", min_value=0, max_value=20000, value=1000, step=500, format="$%d")

# Recompute with extra income
inputs_plus = dict(inputs)
inputs_plus["employment_income"] = employment_income + extra
result_plus = calc_tax(inputs_plus)
new_fed = result_plus["step_7_federal_tax_payable"]["Federal Tax Payable"]
new_prov = result_plus["step_8_provincial_tax_payable"]["Provincial Tax Payable"]
new_tax = new_fed + new_prov
extra_tax = new_tax - total_tax
extra_kept = extra - extra_tax

wc1, wc2, wc3 = st.columns(3)
with wc1:
    st.metric(f"Extra income", f"${extra:,.0f}")
with wc2:
    st.metric("Extra tax", f"${extra_tax:,.2f}",
              delta=f"-{(extra_tax/extra*100):.1f}% lost" if extra > 0 else None,
              delta_color="inverse")
with wc3:
    st.metric("You keep", f"${extra_kept:,.2f}",
              delta=f"{(extra_kept/extra*100):.1f}% kept" if extra > 0 else None)

st.divider()

# ============================================================================
# STEP-BY-STEP "SHOW YOUR WORK"
# ============================================================================
st.markdown("### Show your work")
st.caption("The standard 7-step Canadian tax return process, with every formula made visible.")

with st.expander("**Step 2: Total Income** — CRA conversions applied"):
    s2 = result["step_2_total_income"]
    st.write(f"**Employment Income:** \\${s2['Annual Employment Income']:,.2f}")
    st.write(f"**Interest Income:** \\${s2['Interest Income']:,.2f}")
    st.markdown(f"**Capital Gains (50% taxable):** \\${s2['Capital Gains (50% taxable)']:,.2f}")
    if capital_gains > 0:
        st.caption(f"↳ \\${capital_gains:,.2f} × 50% = \\${s2['Capital Gains (50% taxable)']:,.2f}")
    st.markdown(f"**Grossed-Up Eligible Dividends:** \\${s2['Grossed Up Eligible Dividends']:,.2f}")
    if eligible_dividends > 0:
        st.caption(f"↳ \\${eligible_dividends:,.2f} + (\\${eligible_dividends:,.2f} × 38%) = \\${s2['Grossed Up Eligible Dividends']:,.2f}")
    st.markdown(f"**Grossed-Up Ineligible Dividends:** \\${s2['Grossed Up Ineligible Dividends']:,.2f}")
    if ineligible_dividends > 0:
        st.caption(f"↳ \\${ineligible_dividends:,.2f} + (\\${ineligible_dividends:,.2f} × 15%) = \\${s2['Grossed Up Ineligible Dividends']:,.2f}")
    st.divider()
    st.markdown(f"**Total Income: \\${s2['Total Income']:,.2f}**")

with st.expander("**Step 3: Net Income** — Deductions subtracted"):
    s3 = result["step_3_net_income"]
    st.write(f"**Total Income:** \\${total_income:,.2f}")
    st.write(f"**RRSP Contribution:** −\\${s3['RRSP contribution']:,.2f}")
    st.write(f"**Union Dues:** −\\${s3['Union Dues']:,.2f}")
    st.write(f"**Student Loan Interest:** −\\${s3['Student Loan Interest']:,.2f}")
    st.write(f"**Child Care Expenses:** −\\${s3['Child Care Expenses']:,.2f}")
    st.write(f"**Moving Expenses:** −\\${s3['Moving Expenses']:,.2f}")
    st.write(f"**Total Deductions:** −\\${s3['Total Deductions']:,.2f}")
    st.divider()
    st.markdown(f"**Net Income: \\${s3['Net Income']:,.2f}**")

with st.expander("**Step 4: Taxable Income**"):
    st.write(f"Net Income = Taxable Income = **\\${taxable_income:,.2f}**")
    st.caption("(In this model — additional deductions like capital losses could differ here for more complex cases.)")

with st.expander("**Step 5: Federal Tax** — Bracket-by-bracket breakdown"):
    st.write(f"**Taxable Income:** \\${taxable_income:,.2f}")
    st.write("")
    running_total = 0
    for i, (lower, upper, rate) in enumerate(FEDERAL_BRACKETS_2025):
        if taxable_income <= lower:
            continue
        if taxable_income >= upper:
            amount_in_bracket = upper - lower
        else:
            amount_in_bracket = taxable_income - lower
        bracket_tax = amount_in_bracket * rate
        running_total += bracket_tax
        if upper == float('inf'):
            range_label = f"\\${lower:,.0f}+"
        else:
            range_label = f"\\${lower:,.0f} – \\${upper:,.0f}"
        st.markdown(f"**Bracket {i+1}** ({range_label} @ {rate*100:.2f}%)")
        st.caption(f"↳ \\${amount_in_bracket:,.2f} × {rate*100:.2f}% = \\${bracket_tax:,.2f}")
    st.divider()
    st.markdown(f"**Federal Tax Before Credits: \\${federal_tax_gross:,.2f}**")

with st.expander("**Step 6: Provincial Tax (Ontario)** — Bracket-by-bracket"):
    st.write(f"**Taxable Income:** \\${taxable_income:,.2f}")
    st.write("")
    for i, (lower, upper, rate) in enumerate(PROVINCIAL_BRACKETS_2025):
        if taxable_income <= lower:
            continue
        if taxable_income >= upper:
            amount_in_bracket = upper - lower
        else:
            amount_in_bracket = taxable_income - lower
        bracket_tax = amount_in_bracket * rate
        if upper == float('inf'):
            range_label = f"\\${lower:,.0f}+"
        else:
            range_label = f"\\${lower:,.0f} – \\${upper:,.0f}"
        st.markdown(f"**Bracket {i+1}** ({range_label} @ {rate*100:.2f}%)")
        st.caption(f"↳ \\${amount_in_bracket:,.2f} × {rate*100:.2f}% = \\${bracket_tax:,.2f}")
    st.divider()
    st.markdown(f"**Provincial Tax Before Credits: \\${provincial_tax_gross:,.2f}**")

with st.expander("**Step 7: Federal Tax Payable** — Credits applied"):
    s7 = result["step_7_federal_tax_payable"]
    st.markdown(f"**Federal Tax Before Credits:** \\${federal_tax_gross:,.2f}")
    st.write("")
    st.markdown("**Credits:**")
    if apply_bpa:
        st.caption(f"↳ BPA Credit: \\${FEDERAL_BPA_2025:,} × {FEDERAL_BRACKETS_2025[0][2]*100:.2f}% = \\${s7['Federal BPA Credit']:,.2f}")
    else:
        st.caption("↳ BPA Credit: disabled (without BPA mode)")
    if eligible_dividends > 0:
        st.caption(f"↳ Eligible DTC: \\${result['step_2_total_income']['Grossed Up Eligible Dividends']:,.2f} × 15.02% = \\${s7['Federal Eligible DTC']:,.2f}")
    if ineligible_dividends > 0:
        st.caption(f"↳ Ineligible DTC: \\${result['step_2_total_income']['Grossed Up Ineligible Dividends']:,.2f} × 9.03% = \\${s7['Federal Ineligible DTC']:,.2f}")
    st.write("")
    st.markdown(f"**Total Federal Credits:** −\\${s7['Total Federal Credits']:,.2f}")
    st.divider()
    st.markdown(f"**Federal Tax Payable: \\${federal_payable:,.2f}**")

with st.expander("**Step 8: Provincial Tax Payable** — Credits applied"):
    s8 = result["step_8_provincial_tax_payable"]
    st.markdown(f"**Provincial Tax Before Credits:** \\${provincial_tax_gross:,.2f}")
    st.write("")
    st.markdown("**Credits:**")
    if apply_bpa:
        st.caption(f"↳ BPA Credit: \\${PROVINCIAL_BPA_2025:,} × {PROVINCIAL_BRACKETS_2025[0][2]*100:.2f}% = \\${s8['Provincial BPA Credit']:,.2f}")
    else:
        st.caption("↳ BPA Credit: disabled (without BPA mode)")
    if eligible_dividends > 0:
        st.caption(f"↳ Eligible DTC: \\${result['step_2_total_income']['Grossed Up Eligible Dividends']:,.2f} × 10.00% = \\${s8['Provincial Eligible DTC']:,.2f}")
    if ineligible_dividends > 0:
        st.caption(f"↳ Ineligible DTC: \\${result['step_2_total_income']['Grossed Up Ineligible Dividends']:,.2f} × 2.99% = \\${s8['Provincial Ineligible DTC']:,.2f}")
    st.write("")
    st.markdown(f"**Total Provincial Credits:** −\\${s8['Total Provincial Credits']:,.2f}")
    st.divider()
    st.markdown(f"**Provincial Tax Payable: \\${provincial_payable:,.2f}**")

with st.expander("**Step 9: Total Tax Owing** — Final answer", expanded=True):
    st.markdown(f"**Federal Tax Payable:** \\${federal_payable:,.2f}")
    st.markdown(f"**Provincial Tax Payable:** \\${provincial_payable:,.2f}")
    st.divider()
    st.markdown(f"### Total Tax Owing: \\${total_tax:,.2f}")
    st.caption(f"Take-Home Pay: \\${take_home:,.2f}  ·  "
               f"Combined Average Rate: {combined_avg_rate*100:.2f}%  ·  "
               f"Combined Marginal Rate: {combined_marginal*100:.2f}%")

# Footer
st.divider()
st.caption(
    "Built by Shanay. "
    "All math follows CRA 2025 conventions for Ontario residents. "
    "Capital gains: 50% inclusion rate. Eligible dividends: 38% gross-up. Ineligible dividends: 15% gross-up. "
    "Toggle BPA on/off to see how the Basic Personal Amount affects your tax. "
    "This is an educational tool — not a substitute for filing your actual return."
)
