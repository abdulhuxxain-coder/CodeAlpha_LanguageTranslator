# CodeAlpha_LanguageTranslator

Language Translation Tool built for the **CodeAlpha AI Internship (Task 1)**.

## Features
- Enter text and choose source and target languages (100+ supported)
- Auto-detect source language
- Translation through the Google Translate service
- Optional official Google Cloud Translation API support (add your key to `API_KEY`)
- Backup translator (MyMemory) if the main service is unavailable
- Copy button for the translated text
- Shows which translation engine produced the result

## How to run
Works on a PC or on a phone with Pydroid 3.

    pip install -r requirements.txt
    python app_tkinter.py

## Notes
- The free Google service can rate-limit shared connections (such as mobile data). When this happens, the app falls back to MyMemory, which is lower quality. Wi-Fi or an official API key gives the best results.
- Never commit your API key to GitHub.

## Built with
Python, Tkinter, deep-translator, requests
