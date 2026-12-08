from pathlib import Path
import unicodedata

def load_text_file(file_path: str) -> str:
    path = Path(file_path)
    with open(path, 'r', encoding='utf-8') as file:
        content = file.read()
        return unicodedata.normalize('NFC', content)