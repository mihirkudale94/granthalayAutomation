import requests

def fetch_book_details(isbn):
    """
    Fetches book details using ISBN via Google Books API.
    """
    try:
        url = f"https://www.googleapis.com/books/v1/volumes?q=isbn:{isbn}"
        response = requests.get(url)
        data = response.json()

        if 'items' not in data:
            print("[WARN] No items found for ISBN.")
            return {}

        volume_info = data['items'][0]['volumeInfo']

        return {
            'title': volume_info.get('title'),
            'authors': volume_info.get('authors', []),
            'publisher': volume_info.get('publisher', 'Unknown'),
            'publishedDate': volume_info.get('publishedDate', 'Unknown'),
            'description': volume_info.get('description', ''),
            'categories': volume_info.get('categories', []),
            'thumbnail': volume_info.get('imageLinks', {}).get('thumbnail')
        }

    except Exception as e:
        print(f"[ERROR] Failed to fetch book by ISBN: {e}")
        return {}

def fetch_book_details_from_title(title_query):
    """
    Attempts to fetch book details from title or OCR text using Google Books API.
    Loops through results to find the first one with a non-empty description.
    """
    try:
        url = f"https://www.googleapis.com/books/v1/volumes?q={title_query}"
        response = requests.get(url)
        data = response.json()

        if 'items' not in data:
            print("[WARN] No items found for title query.")
            return {}

        for item in data['items']:
            volume_info = item.get('volumeInfo', {})
            if 'description' in volume_info and volume_info['description'].strip():
                return {
                    'title': volume_info.get('title'),
                    'authors': volume_info.get('authors', []),
                    'publisher': volume_info.get('publisher', 'Unknown'),
                    'publishedDate': volume_info.get('publishedDate', 'Unknown'),
                    'description': volume_info.get('description', ''),
                    'categories': volume_info.get('categories', []),
                    'thumbnail': volume_info.get('imageLinks', {}).get('thumbnail')
                }

        print("[INFO] No book with description found in results.")
        return {}

    except Exception as e:
        print(f"[ERROR] Failed to fetch book by title: {e}")
        return {}