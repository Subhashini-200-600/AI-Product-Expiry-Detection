import easyocr
import re

reader = easyocr.Reader(['en'])

results = reader.readtext("label.jpg")

# Get detected text
texts = [result[1] for result in results]

full_text = "\n".join(texts)

print("\n--- OCR OUTPUT ---")
print(full_text)


# Manufacturing Date
mfd_match = re.search(
    r'MFD\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{4})',
    full_text,
    re.IGNORECASE
)


# Expiry Date
exp_match = re.search(
    r'EXP\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{4})',
    full_text,
    re.IGNORECASE
)


mfd = mfd_match.group(1) if mfd_match else "Not detected"

exp = exp_match.group(1) if exp_match else "Not detected"


print("\n--- EXTRACTED PRODUCT DETAILS ---")

print("Manufacturing :", mfd)

print("Expiry :", exp)