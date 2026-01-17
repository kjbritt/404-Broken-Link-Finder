import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import csv

def extract_links(base_url):
    #Extracts all valid http/https links from a web page
    try:
        response = requests.get(base_url, timeout=10) #You can set the timeout to be longer or shorter
        response.raise_for_status()
    except requests.RequestException:
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    links = set()

    for tag in soup.find_all("a", href=True):
        href = tag.get("href")
        full_url = urljoin(base_url, href)

        parsed = urlparse(full_url)
        if parsed.scheme in ("http", "https"):
            links.add(full_url)

    return list(links)

def check_links(base_url, links, csv_writer):
    #Checks each link and write 4xx/5xx results to CSV.
    for link in links:
        try:
            response = requests.get(link, timeout=10) #You can set timeout to be longer or shorter
            status = response.status_code
        except requests.RequestException:
            status = "Error"

        if isinstance(status, int) and status == 404:
        #You can change this to look for codes other than 404
        #See the commented-out line of code below
        #if isinstance(status, int) and 400 <= status < 600:
            csv_writer.writerow([base_url, link, status])

def main():
    txt_file = input("Enter path to TXT file containing URLs: ").strip()

    with open(txt_file, "r", encoding="utf-8") as file:
        base_urls = [line.strip() for line in file if line.strip()]

    with open("broken_links.csv", mode="w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)

        for base_url in base_urls:
            print(f"Processing: {base_url}")
            links = extract_links(base_url)
            check_links(base_url, links, writer)

    print("CSV file created: broken_links.csv")

if __name__ == "__main__":
    main()
