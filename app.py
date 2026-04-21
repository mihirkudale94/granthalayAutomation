from flask import Flask, render_template, request
import os
from google_books import fetch_book_details, fetch_book_details_from_title
from ocr_utils import extract_text_from_image, extract_isbn_from_barcode, guess_title_from_text
from summarizer import summarize_text
from translator_utils import translate_text
from langdetect import detect
from scraper_utils import scrape_marathi_summary_if_available

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/BookImages/BooksUploads'

@app.route('/', methods=['GET'])
def landingPage():
    return render_template('landingPage.html')

@app.route('/isbnPage', methods=['GET', 'POST'])
def isbnPage():
    if request.method == 'POST':
        isbn = request.form.get('isbn')
        upload_file = request.files.get('upload_file')

        book_data = {}
        text_to_summarize = ""

        # --- Step 1: Try fetching via ISBN ---
        if isbn:
            book_data = fetch_book_details(isbn)
            if book_data.get("description"):
                text_to_summarize = book_data["description"]
                print("[INFO] Found book description from manual ISBN.")
            else:
                scraped = scrape_marathi_summary_if_available(isbn)
                if scraped:
                    print("[INFO] Found Marathi summary from scraper.")
                    text_to_summarize = scraped

        # --- Step 2: Handle uploaded image ---
        if not text_to_summarize and upload_file:
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], upload_file.filename)
            upload_file.save(file_path)

            # Try extracting ISBN from image barcode
            isbn_from_barcode = extract_isbn_from_barcode(file_path)
            if isbn_from_barcode:
                book_data = fetch_book_details(isbn_from_barcode)
                if book_data.get("description"):
                    text_to_summarize = book_data["description"]
                    print("[INFO] Found book description from barcode ISBN.")
                else:
                    scraped = scrape_marathi_summary_if_available(isbn_from_barcode)
                    if scraped:
                        print("[INFO] Found Marathi summary from barcode fallback.")
                        text_to_summarize = scraped

            # OCR fallback
            if not text_to_summarize:
                ocr_text = extract_text_from_image(file_path)
                print("[INFO] OCR Extracted Text Preview:", ocr_text[:300])
                text_to_summarize = ocr_text

                # Title guess fallback
                if len(ocr_text.split()) < 15:
                    guessed_title = guess_title_from_text(ocr_text)
                    if guessed_title:
                        fallback_book_data = fetch_book_details_from_title(guessed_title)
                        if fallback_book_data.get("description"):
                            print(f"[INFO] Found book via guessed title: {guessed_title}")
                            book_data = fallback_book_data
                            text_to_summarize = fallback_book_data["description"]

        # --- Step 3: Final validation ---
        if not text_to_summarize or len(text_to_summarize.strip().split()) < 5:
            return render_template('result.html', error="Could not extract enough meaningful text from ISBN or image.")

        # --- Step 4: Summarize in English ---
        short_summary, medium_summary, detailed_summary = summarize_text(text_to_summarize)

        # --- Step 5: Language detection & conditional translation ---
        try:
            detected_lang = detect(text_to_summarize)
            print(f"[INFO] Detected language: {detected_lang}")
        except Exception as e:
            print(f"[WARN] Language detection failed: {e}")
            detected_lang = "en"

        translations = {}

        if detected_lang == 'mr':
            # Marathi input → translate summary to Hindi
            translations['hindi'] = {
                'short': translate_text(short_summary, 'hi'),
                'medium': translate_text(medium_summary, 'hi'),
                'detailed': translate_text(detailed_summary, 'hi')
            }

        elif detected_lang == 'hi':
            # Hindi input → translate summary to Marathi
            translations['marathi'] = {
                'short': translate_text(short_summary, 'mr'),
                'medium': translate_text(medium_summary, 'mr'),
                'detailed': translate_text(detailed_summary, 'mr')
            }

        return render_template('result.html',
                               book=book_data,
                               short_summary=short_summary,
                               medium_summary=medium_summary,
                               detailed_summary=detailed_summary,
                               translations=translations)

    return render_template('isbnPage.html')

if __name__ == '__main__':
    app.run(debug=True)