# Propy Assessment - Simple Walkthrough

## What this does
This small project takes a raw recording request text, cleans it with an OpenAI prompt, pulls out key fields, matches the county to a local tax table, and then computes a closing cost (amount * tax rate) after basic sanity checks.

## How it works
- **Clean + extract**: `clean_text()` sends the raw text to the model and asks for a JSON response with fields like county, dates, and amount.
- **Parse JSON**: `parse_output()` handles the model output, even if it is wrapped in a ```json code block.
- **Select fields + load taxes**: `get_data_from_output()` pulls the needed fields (county, dates, amount, amount text) from the parsed JSON. `load_taxes()` reads `counties.json` into memory so the tax rate can be looked up.
- **Find tax rate**: `get_tax_rate()` compares the county name (case-insensitive) against `counties.json`.
- **Sanity checks**:
  - Dates are validated so `date_recorded` is not before `date_signed`.
  - The written amount text is compared to the "real" amount text from the model.
  - If checks pass, closing cost = amount * tax rate.

## Prompt used at the start
```
Given the {text} clean the text and extract the information into a structured JSON format. If the county name is in short form make a wise guess and always return me the full city name . You can consider state for this. Also provide me real_amount_text derived from Amount field.
```
Output from the model:

![alt text](image.png)

As you can see above we get clean text in JSON format. It returns county name in full form by making wise guess taking the state name into account. I have also added real_amount_text derived from the Amount field for further sanity check.
## Handling 'S. Clara'
The prompt asks the model to expand short county names by taking the state name into the account. Example: `S. Clara` is returned as `Santa Clara`. That value is then matched against `counties.json`.

## How the date error is caught
I have not used AI to check the dates. Instead I use a simple check. Dates are parsed with `datetime.strptime` and compared directly. If `date_recorded` is earlier than `date_signed`, the sanity check returns an explicit error message instead of computing costs.

## How the money check is done
The model returns both `amount_text` and a derived `real_amount_text`. The sanity check compares these strings (case-insensitive). If they do not match, it returns an error instead of calculating costs.

## Files to look at
- `main.py`: the simple runner (calls helper functions in order).
- `src/helper.py`: all the helper functions for extraction, parsing, lookup, and sanity checking.
- `counties.json`: local tax table.

## Output
![alt text](image-1.png)
As you can see, the output throwed an error because recorded date was earlier than signed date. If the sequence was correct then in have checked whether the amount and the amount text written are same or not. 
If everything is fine then closing cost is calculated.
## How to run
1) Create and activate a virtual environment:
```bash
python -m venv venv
```
```bash
# Windows (PowerShell)
.\venv\Scripts\Activate.ps1
# macOS/Linux
source venv/bin/activate
```
2) Install dependencies:
```bash
python -m pip install -r requirements.txt
```
3) Add your API key to `.env` as `OPENAI_API_KEY=...`
4) Run:
```bash
python main.py
```

## Notes
- If the county is not found in the tax table, it returns `"not found"` and the sanity check fails. So I am assuming there is always a county match in counties.json
