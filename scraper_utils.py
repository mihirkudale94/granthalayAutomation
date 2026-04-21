# scraper_utils.py
def scrape_marathi_summary_if_available(isbn):
    """
    Dummy fallback for known Marathi ISBNs (can expand to scrape from BookGanga etc.).
    """
    summaries = {
        "9780333938010": """
        'यश तुमच्या हातात' ही शिव खेऱांची प्रेरणादायक पुस्तक आहे. हे पुस्तक वैयक्तिक विकास, सकारात्मक विचारसरणी,
        स्वप्नपूर्ती, आणि नेहमी यशस्वी होण्यासाठी लागणाऱ्या सवयींबाबत मार्गदर्शन करते. लेखकाचे उद्दिष्ट वाचकांना
        त्यांच्या आयुष्यात सकारात्मक बदल घडवून आणण्यासाठी प्रेरित करणे आहे.
        """
    }
    return summaries.get(isbn.strip())