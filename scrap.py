import requests
from bs4 import BeautifulSoup


class Scrapper:
    def __init__(self):
        self.max_words = 2000
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
    def scrapper(self, url):
        response = requests.get(url, headers=self.headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, "html.parser")

            # Strip unnecessary scripts, styles, and headers
            for element in soup(["script", "style", "nav", "footer", "aside"]):
                element.extract()

            # Grab the text body paragraphs
            paragraphs = soup.find_all("p")
            full_body = "\n\n".join(p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 40)

            # ✂️ Shorten text if it exceeds the maximum word limit
            word_list = full_body.split()
            original_length = len(word_list)

            if original_length > self.max_words:
                print(f"⚠️ Article is too long ({original_length} words). Shortening to {self.max_words} words...")
                full_body = " ".join(word_list[:self.max_words]) + "\n\n... [Truncated to fit token limits] ..."

            print("=== SUCCESSFUL BODY EXTRACTION ===")
            print(f"Final Text Length: {len(full_body.split())} words.\n")
            print("📝 Text Preview:")
            return full_body
        else:
            print(f"❌ Failed to fetch page. Status code: {response.status_code}")
            return None
