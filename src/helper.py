from openai import OpenAI
from dotenv import load_dotenv
from datetime import datetime
import json
import re
import os

load_dotenv()  # Load environment variables from .env file
os.getenv("OPENAI_API_KEY")  # Access the API key from environment variables

def clean_text(text, model="gpt-5.1", temperature=0.2): #Clean text using OpenAI API and return structured output in JSON
    client = OpenAI()
    response = client.responses.create(
        model=model,
        input=f"Given the {text} clean the text and extract the information into a structured JSON format. If the county name is in short form make a wise guess and always return me the full city name. You can consider state for this. Also provide me real_amount_text derived from Amount field.",
        temperature=temperature,
    )
    output = response.output_text
    # print(output)
    return output

def parse_output(output): #Parse the output text to extract JSON data
    m = re.search(r"```json\s*(\{.*?\})\s*```", output, re.DOTALL)
    json_str = m.group(1) if m else output
    return json.loads(json_str)

def get_data_from_output(output): #Extract specific fields from the parsed JSON data
    data = parse_output(output)
    county = data.get("county")

    date_signed = data.get("date_signed")
    date_recorded = data.get("date_recorded")
    amount_numeric = data.get("amount_numeric", data.get("amount"))
    amount_text = data.get("amount_text")
    real_amount_text = data.get("real_amount_text")
    return county, date_signed, date_recorded, amount_numeric, amount_text, real_amount_text

def load_taxes(path): #Load taxes data from a JSON file
    with open(path, "r") as file:
        return json.load(file)
    
def get_tax_rate(county, taxes): #Get tax rate for a specific county
    for i in taxes:
        if i["name"].lower() == county.lower():
            return i["tax_rate"]
    return "not found"

def sanity_check(date_signed, date_recorded, amount, amount_in_text, real_amount_in_text, tax_rate): #Perform sanity checks and calculate closing costs
    date_signed_date = datetime.strptime(date_signed, "%Y-%m-%d")
    date_recorded_date = datetime.strptime(date_recorded, "%Y-%m-%d")
    difference = date_recorded_date - date_signed_date
    if difference.days >= 0: #Recorded date is on or after signed date
        if amount_in_text.lower() == real_amount_in_text.lower() and tax_rate != "not found": #Amount text and real amount match and tax rate is found
            closing_costs = amount * tax_rate
            return closing_costs
        else:
            return "Amount text and real amount do not match. There is some discrepancy. Please check and try again."
        
        
    else:
        return "Error in the sequence of signed and recorded dates. Recorded date cannot be before signed date. Please check and try again."

