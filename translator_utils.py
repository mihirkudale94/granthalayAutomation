from transformers import pipeline

# Load translation pipeline (you can also cache this globally)
translation_pipeline = pipeline("translation", model="Helsinki-NLP/opus-mt-en-hi")

def translate_text(text, target_lang='hi'):
    try:
        if target_lang == 'hi':
            model_name = "Helsinki-NLP/opus-mt-en-hi"
        elif target_lang == 'mr':
            model_name = "Helsinki-NLP/opus-mt-en-mr"
        else:
            return text  # No translation needed

        translator = pipeline("translation", model=model_name)
        result = translator(text, max_length=512)
        return result[0]['translation_text']

    except Exception as e:
        print(f"[ERROR] Translation failed: {e}")
        return text