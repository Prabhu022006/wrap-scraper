import requests
from bs4 import BeautifulSoup
import json
import time

BASE_URL = "https://quotes.toscrape.com"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; StudentWebScraper/1.0)"
}


def scrape_quotes():

    url = BASE_URL + "/"
    quotes = []

    while url:

        try:
            response = requests.get(
                url,
                headers=HEADERS,
                timeout=10
            )

            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            quote_blocks = soup.select("div.quote")

            for block in quote_blocks:

                quote_text = block.select_one("span.text")
                author = block.select_one("small.author")

                if quote_text and author:

                    tags = [
                        tag.get_text(strip=True)
                        for tag in block.select("a.tag")
                    ]

                    quotes.append({
                        "text": quote_text.get_text(strip=True),
                        "author": author.get_text(strip=True),
                        "tags": tags
                    })

            next_page = soup.select_one("li.next a")

            if next_page:
                url = BASE_URL + next_page["href"]
                time.sleep(1)
            else:
                url = None

        except requests.RequestException as error:
            print("Website connection error:", error)
            break

    return quotes



def save_quotes(quotes):

    # Save data in JSON format
    with open("quotes.json", "w", encoding="utf-8") as file:
        json.dump(
            quotes,
            file,
            indent=2,
            ensure_ascii=False
        )

    # Save data in readable text format
    with open("quotes.txt", "w", encoding="utf-8") as file:

        for quote in quotes:
            file.write("Quote: " + quote["text"] + "\n")
            file.write("Author: " + quote["author"] + "\n")
            file.write("Tags: " + ", ".join(quote["tags"]) + "\n")
            file.write("-" * 60 + "\n")

    print("Quotes saved successfully!")




def main():

    print("===== WEB SCRAPER =====")
    print("Fetching quotes from website...")

    quotes = scrape_quotes()

    if quotes:

        save_quotes(quotes)

        print("\n===== SCRAPING SUMMARY =====")
        print("Total quotes collected:", len(quotes))

        author_count = {}
        tag_count = {}

        for quote in quotes:

            author = quote["author"]
            author_count[author] = author_count.get(author, 0) + 1

            for tag in quote["tags"]:
                tag_count[tag] = tag_count.get(tag, 0) + 1

        if author_count:
            most_quoted_author = max(
                author_count, key=author_count.get
            )
            print("Most quoted author:", most_quoted_author)

        if tag_count:
            common_tag = max(tag_count, key=tag_count.get)
            print("Most common tag:", common_tag)

    else:
        print("No quotes were collected.")


if __name__ == "__main__":
    main()