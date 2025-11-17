# BP Tender SQM Calculator (Streamlit)

This Streamlit app loads a BP tender Excel file, calculates square metre usage,
applies pricing, and provides a final preview before exporting the priced Excel.

---

## Features

- Reads Excel columns:
  - **Dimensions** (mm × mm → automatic m² calculation)
  - **Print/Stock Specifications** (detects Single/Double Sided + stock name)
  - **Total Annual Volume** (quantity)
- Automatic:
  - Area per item (m²)
  - Total area (m²)
  - Pricing per m² based on stock
  - Custom double-sided loading percentage
- Shows **3 previews** before download:
  1. Extracted tender data  
  2. Calculated pricing  
  3. Final Excel sheet  
- Exports formatted Excel file

---

## How to Install

```bash
pip install -r requirements.txt
```

---

## How to Run

```bash
streamlit run app.py
```

---

## Excel Format Requirements

The Excel must contain at least these columns:

- `Dimensions`  
- `Print/Stock Specifications`  
- `Total Annual Volume`

Other columns will be preserved in output.

---

## Output

Produces:

`bp_tender_priced.xlsx`

Containing all calculated values and pricing.
