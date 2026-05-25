[README.md](https://github.com/user-attachments/files/28203460/README.md)
# 🍁 TaxLeaf

**An interactive, educational Canadian tax calculator for Ontario residents — built to make tax math actually make sense.**

🌐 **Live app:** [taxleaf.streamlit.app](https://taxleaf.streamlit.app/)

---

## What it does

TaxLeaf walks you through the standard 7-step Canadian tax return process, showing exactly how your income gets converted into tax owing. Unlike most calculators that just spit out a number, TaxLeaf shows the work:

- **Live bracket visualizations** — watch your income fill up federal and Ontario brackets in real time
- **Step-by-step breakdowns** — every formula, every rate, every credit calculation displayed transparently
- **Marginal and average rates** — broken out federally and provincially, so you can directly answer questions like *"what's my marginal federal tax rate?"*
- **BPA toggle** — switch the Basic Personal Amount on or off to see how non-refundable credits change your final tax owing
- **"What if you earned more?" slider** — see how a raise or bonus would actually affect your take-home pay

## Why I built it

I'm a first-year university student studying both Computer Science and Finance. After learning the personal taxation unit, I noticed how confusing tax math can feel when it's just numbers in a textbook — brackets, gross-ups, credits, marginal vs average rates, all stacked on top of each other.

I wanted to see if I could turn it into something interactive — a tool where you actually *see* income filling up brackets, where credits visibly subtract from gross tax, where the relationship between income changes and tax owed becomes intuitive instead of abstract.

So I built TaxLeaf. It's my first deployed full-stack project, and the math is verified penny-perfect against multiple textbook practice questions.

## What's covered

**Income types:**
- Employment income
- Interest income
- Eligible dividends (38% gross-up)
- Ineligible dividends (15% gross-up)
- Capital gains (50% inclusion rate)

**Deductions:**
- RRSP contributions
- Union/professional dues
- Student loan interest
- Child care expenses
- Moving expenses

**Tax credits:**
- Basic Personal Amount (federal + Ontario)
- Dividend Tax Credit (eligible + ineligible, federal + Ontario)

**Rates (2025):**
- Federal brackets and lowest-bracket rate (14.5%)
- Ontario provincial brackets
- All CRA-published indexation values

## Tech stack

- **Python 3** — core math engine
- **Streamlit** — interactive web UI
- **Plotly** — bracket visualizations

## Disclaimer

TaxLeaf is an **educational tool**, not professional tax advice. Real-world tax filing involves credits, deductions, and edge cases beyond what's modeled here. If you're filing your actual return, use certified software or consult a tax professional.

## Author

**Shanay Thakkar** — first-year university student.

---

*Built with care to make a confusing topic clearer for everyone — students, first-time filers, anyone curious about how their tax bill actually adds up.*
