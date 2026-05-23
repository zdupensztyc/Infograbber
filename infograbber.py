import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import socket
import ssl
import whois

# =========================
# POBIERANIE IP
# =========================
def get_ip(domain):
    try:
        return socket.gethostbyname(domain)
    except:
        return "Brak danych"


# =========================
# SSL
# =========================
def get_ssl(domain):
    try:
        context = ssl.create_default_context()

        with socket.create_connection((domain, 443)) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()

        return cert

    except:
        return "Brak SSL"


# =========================
# WHOIS
# =========================
def get_whois(domain):
    try:
        data = whois.whois(domain)
        return data
    except:
        return "Brak danych WHOIS"


# =========================
# TECHNOLOGIE
# =========================
def detect_technologies(html):

    html = html.lower()

    tech = []

    if "wordpress" in html:
        tech.append("WordPress")

    if "woocommerce" in html:
        tech.append("WooCommerce")

    if "shopify" in html:
        tech.append("Shopify")

    if "react" in html:
        tech.append("React")

    if "vue" in html:
        tech.append("Vue.js")

    if "jquery" in html:
        tech.append("jQuery")

    if "bootstrap" in html:
        tech.append("Bootstrap")

    if "cloudflare" in html:
        tech.append("Cloudflare")

    return tech


# =========================
# ANALIZA
# =========================
def analyze(url):

    print("\n==============================")
    print("PEŁNA ANALIZA STRONY")
    print("==============================")

    try:
        response = requests.get(url, timeout=10)

    except Exception as e:
        print("Błąd:", e)
        return

    soup = BeautifulSoup(response.text, "html.parser")

    parsed = urlparse(url)

    domain = parsed.netloc

    # =========================
    # PODSTAWOWE
    # =========================
    print("\n[1] PODSTAWOWE INFO")
    print("URL:", url)
    print("Domena:", domain)
    print("Status HTTP:", response.status_code)
    print("Kodowanie:", response.encoding)
    print("Serwer:", response.headers.get("Server"))

    # =========================
    # IP
    # =========================
    print("\n[2] ADRES IP")
    print(get_ip(domain))

    # =========================
    # SSL
    # =========================
    print("\n[3] SSL")
    print(get_ssl(domain))

    # =========================
    # WHOIS
    # =========================
    print("\n[4] WHOIS")
    print(get_whois(domain))

    # =========================
    # TYTUŁ
    # =========================
    print("\n[5] TYTUŁ")

    if soup.title:
        print(soup.title.string)
    else:
        print("Brak")

    # =========================
    # TECHNOLOGIE
    # =========================
    print("\n[6] TECHNOLOGIE")

    tech = detect_technologies(response.text)

    if tech:
        for t in tech:
            print("-", t)
    else:
        print("Nie wykryto")

    # =========================
    # META
    # =========================
    print("\n[7] META TAGI")

    metas = soup.find_all("meta")

    for meta in metas[:10]:
        print(meta)

    # =========================
    # LINKI
    # =========================
    print("\n[8] LINKI")

    links = soup.find_all("a")

    for link in links[:20]:

        href = link.get("href")

        if href:
            print(href)

    # =========================
    # OBRAZY
    # =========================
    print("\n[9] OBRAZY")

    images = soup.find_all("img")

    for img in images[:10]:

        src = img.get("src")

        if src:
            print(src)


# =========================
# START PROGRAMU
# =========================

domain = input("Podaj domenę lub URL: ")

# jeśli użytkownik poda tylko domenę
if not domain.startswith("http"):
    domain = "https://" + domain

analyze(domain)