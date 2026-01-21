from src.helper import clean_text, get_data_from_output, get_tax_rate, load_taxes, sanity_check
RECORD_TEXT = '''
*** RECORDING REQ ***
Doc: DEED-TRUST-0042
County: S. Clara  |  State: CA
Date Signed: 2024-01-15
Date Recorded: 2024-01-10
Grantor:  T.E.S.L.A. Holdings LLC
Grantee:  John  &  Sarah  Connor
Amount: $1,250,000.00 (One Million Two Hundred Thousand Dollars)
APN: 992-001-XA
Status: PRELIMINARY
*** END ***
'''

def run(record_text, taxes_path="counties.json"):
    output = clean_text(record_text)
    county, date_signed, date_recorded, amount_numeric, amount_text, real_amount_text = get_data_from_output(output)
    taxes = load_taxes(taxes_path)
    tax_rate = get_tax_rate(county, taxes)
    closing_costs = sanity_check(
        date_signed,
        date_recorded,
        amount_numeric,
        amount_text,
        real_amount_text,
        tax_rate,
    )
    return closing_costs


if __name__ == "__main__":
    print(run(RECORD_TEXT))

