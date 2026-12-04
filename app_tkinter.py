import time
import tkinter as tk
from tkinter import ttk, messagebox

import requests
from deep_translator import GoogleTranslator, MyMemoryTranslator

# Optional but recommended: paste your Google Cloud Translation API key here.
# With a key, the app uses the official Google Translate API (most accurate).
API_KEY = ""

root = tk.Tk()
root.title("Language Translator")

try:
    languages = GoogleTranslator().get_supported_languages(as_dict=True)
except Exception:
    messagebox.showerror("Error", "Could not load languages. Check your internet.")
    raise SystemExit

names = sorted(languages.keys())

tk.Label(root, text="Language Translation Tool",
         font=("Arial", 10, "bold")).pack(pady=8)

# Language selectors
row = tk.Frame(root)
row.pack(pady=4)

tk.Label(row, text="From:").grid(row=0, column=0, padx=4)
source_box = ttk.Combobox(row, values=["auto detect"] + names,
                          state="readonly", width=12)
source_box.set("auto detect")
source_box.grid(row=0, column=1, padx=4)

tk.Label(row, text="To:").grid(row=0, column=2, padx=4)
target_box = ttk.Combobox(row, values=names, state="readonly", width=12)
target_box.set("spanish")
target_box.grid(row=0, column=3, padx=4)

# Input
tk.Label(root, text="Enter text:").pack(anchor="w", padx=10)
input_text = tk.Text(root, height=6, width=40, wrap="word")
input_text.pack(padx=10, pady=4)

# Output
tk.Label(root, text="Translation:").pack(anchor="w", padx=10)
output_text = tk.Text(root, height=6, width=40, wrap="word",
                      state="disabled", bg="#f0f0f0")
output_text.pack(padx=10, pady=4)


def set_output(text):
    output_text.config(state="normal")
    output_text.delete("1.0", tk.END)
    output_text.insert(tk.END, text)
    output_text.config(state="disabled")


def google_official(text, source, target):
    """Official Google Cloud Translation API (needs API_KEY)."""
    params = {"q": text, "target": target, "format": "text", "key": API_KEY}
    if source != "auto":
        params["source"] = source
    r = requests.post("https://translation.googleapis.com/language/translate/v2",
                      data=params, timeout=15)
    r.raise_for_status()
    return r.json()["data"]["translations"][0]["translatedText"]


def google_free(text, source, target):
    """Free Google Translate via deep-translator (may be rate-limited)."""
    last_error = None
    for _ in range(3):
        try:
            return GoogleTranslator(source=source, target=target).translate(text)
        except Exception as e:
            last_error = e
            time.sleep(1.5)
    raise last_error


def mymemory(text, source, target):
    """Backup only: lower quality, can't auto-detect, so assume English."""
    src_name = "english" if source_box.get() == "auto detect" else source_box.get()
    result = MyMemoryTranslator(source=src_name, target=target_box.get()).translate(text)
    if "INVALID" in result.upper() and "LANGUAGE" in result.upper():
        raise ValueError(result)
    return result


def do_translate():
    text = input_text.get("1.0", tk.END).strip()
    if not text:
        messagebox.showwarning("Empty", "Please enter some text first.")
        return
    source = "auto" if source_box.get() == "auto detect" else languages[source_box.get()]
    target = languages[target_box.get()]

    engines = []
    if API_KEY:
        engines.append(("Google Cloud Translation API", google_official))
    engines.append(("Google Translate", google_free))
    engines.append(("MyMemory (backup)", mymemory))

    status.config(text="Translating...", fg="gray")
    root.update()

    for name, func in engines:
        try:
            result = func(text, source, target)
            set_output(result)
            is_backup = name.startswith("MyMemory")
            status.config(text="Translated by: " + name,
                          fg="orange" if is_backup else "green")
            return
        except Exception:
            continue

    status.config(text="", fg="gray")
    messagebox.showerror("Translation failed",
                         "All services are busy. Try Wi-Fi or wait a minute.")


def copy_result():
    result = output_text.get("1.0", tk.END).strip()
    if result:
        root.clipboard_clear()
        root.clipboard_append(result)
        messagebox.showinfo("Copied", "Translation copied to clipboard.")


buttons = tk.Frame(root)
buttons.pack(pady=8)
tk.Button(buttons, text="Translate", command=do_translate).grid(row=0, column=0, padx=6)
tk.Button(buttons, text="Copy", command=copy_result).grid(row=0, column=1, padx=6)

status = tk.Label(root, text="", font=("Arial", 9), wraplength=340)
status.pack()

root.mainloop()
