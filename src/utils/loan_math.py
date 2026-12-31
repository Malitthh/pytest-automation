def monthly_payment(loan_amount: float, yearly_rate_percent: float, months: int) -> str:
    """The standard loan formula, written the way the site shows money. Used to check the site independently."""
    rate = yearly_rate_percent / 100 / 12
    if rate == 0:
        payment = loan_amount / months
    else:
        payment = loan_amount * rate / (1 - (1 + rate) ** -months)
    return f"${payment:,.2f}"
