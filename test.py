import json
import requests
from PIL import Image
import pytesseract
import re


# isbn = "9780131103627"  # Example ISBN
isbn = "9789350022207"  # Example ISBN
url = f"https://www.googleapis.com/books/v1/volumes?q=isbn:{isbn}"
res = requests.get(url).json()

if 'items' in res and len(res['items']) > 0:
    book = res['items'][0]['volumeInfo']
    print(json.dumps(book, indent=2))
else:
    print(f"No book found for ISBN: {isbn}")




def extract_isbn_from_image(image_path):
    text = pytesseract.image_to_string(Image.open(image_path))
    print("OCR Output:", text)

    # Extract 10 or 13-digit ISBN
    match = re.search(r'\b(?:97[89])?\d{9}[\dX]\b', text)
    print(match)
    return match.group(0) if match else None
