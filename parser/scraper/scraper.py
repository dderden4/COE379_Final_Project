import requests
from bs4 import BeautifulSoup

URL = "https://registrar.utexas.edu/schedules/272/print/front"

def fetch_page(url):
    response = requests.get(
        url,
        headers={"User-Agent": "UTCoursePlanner/1.0"},
        timeout=30
    )

    response.raise_for_status()

    return BeautifulSoup(response.text, "lxml")


if __name__ == "__main__":
    soup = fetch_page(URL)

    print(soup.title.text)
    print(soup.get_text()[:2000])