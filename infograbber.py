import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import socket
import ssl
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

try:
    import whois
except ImportError:
    whois = None


# =========================
# GET IP ADDRESS
# =========================
def get_ip(domain):
    try:
        return socket.gethostbyname(domain)
    except Exception:
        return "No data"


# =========================
# SSL CERTIFICATE
# =========================
def get_ssl(domain):
    try:
        context = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
        return cert
    except Exception:
        return "No SSL"


# =========================
# WHOIS
# =========================
def get_whois(domain):
    if whois is None:
        return "python-whois library is not installed"
    try:
        return whois.whois(domain)
    except Exception:
        return "No WHOIS data"


# =========================
# TECHNOLOGY DETECTION
# =========================
def detect_technologies(html):
    html = html.lower()
    tech = []

    checks = {
        "wordpress": "WordPress",
        "woocommerce": "WooCommerce",
        "shopify": "Shopify",
        "react": "React",
        "vue": "Vue.js",
        "jquery": "jQuery",
        "bootstrap": "Bootstrap",
        "cloudflare": "Cloudflare",
        "next": "Next.js",
        "nuxt": "Nuxt",
    }

    for key, name in checks.items():
        if key in html:
            tech.append(name)

    return tech


# =========================
# OUTPUT COLLECTOR
# =========================
class OutputCollector:
    """Collects text with color tags, safe for use from worker threads."""

    def __init__(self):
        self.items = []  # list of (text, tag) tuples

    def add(self, text, tag="normal"):
        self.items.append((text, tag))


# =========================
# ANALYSIS
# =========================
def analyze(url, out):
    out.add("\n")
    out.add("=" * 30 + "\n", "section")
    out.add("FULL WEBSITE ANALYSIS\n", "title")
    out.add("=" * 30 + "\n\n", "section")

    try:
        response = requests.get(url, timeout=15)
    except Exception as e:
        out.add(f"Connection error: {e}\n", "error")
        return

    soup = BeautifulSoup(response.text, "html.parser")
    parsed = urlparse(url)
    domain = parsed.netloc or parsed.path

    def section(nr, name):
        out.add(f"\n[{nr}] {name}\n", "section")
        out.add("-" * 50 + "\n", "dim")

    # =========================
    # BASIC INFO
    # =========================
    section(1, "BASIC INFO")
    out.add(f"URL:          {url}\n")
    out.add(f"Domain:       {domain}\n")
    out.add(f"HTTP status:  {response.status_code}\n")
    out.add(f"Encoding:     {response.encoding}\n")
    out.add(f"Server:       {response.headers.get('Server', 'none')}\n")

    # =========================
    # IP ADDRESS
    # =========================
    section(2, "IP ADDRESS")
    out.add(f"{get_ip(domain)}\n")

    # =========================
    # SSL
    # =========================
    section(3, "SSL")
    out.add(f"{get_ssl(domain)}\n")

    # =========================
    # WHOIS
    # =========================
    section(4, "WHOIS")
    out.add(f"{get_whois(domain)}\n")

    # =========================
    # TITLE
    # =========================
    section(5, "TITLE")
    title = soup.title.string if soup.title and soup.title.string else "None"
    out.add(f"{title}\n")

    # =========================
    # TECHNOLOGIES
    # =========================
    section(6, "TECHNOLOGIES")
    tech = detect_technologies(response.text)
    if tech:
        for t in tech:
            out.add(f"- {t}\n")
    else:
        out.add("None detected\n")

    # =========================
    # META TAGS
    # =========================
    section(7, "META TAGS")
    metas = soup.find_all("meta")
    for meta in metas[:10]:
        out.add(f"{meta}\n")
    if not metas:
        out.add("No meta tags\n")

    # =========================
    # LINKS
    # =========================
    section(8, "LINKS")
    links = soup.find_all("a")
    count = 0
    for link in links[:20]:
        href = link.get("href")
        if href:
            out.add(f"{href}\n")
            count += 1
    if count == 0:
        out.add("No links\n")

    # =========================
    # IMAGES
    # =========================
    section(9, "IMAGES")
    images = soup.find_all("img")
    count = 0
    for img in images[:10]:
        src = img.get("src")
        if src:
            out.add(f"{src}\n")
            count += 1
    if count == 0:
        out.add("No images\n")

    out.add("\n" + "=" * 30 + "\n", "section")
    out.add("END OF ANALYSIS\n", "title")
    out.add("=" * 30 + "\n", "section")


# =========================
# GRAPHICAL APPLICATION
# =========================
class AnalyzerApp:
    def __init__(self, root):
        self.root = root
        root.title("Website Analyzer")
        root.geometry("920x720")
        root.minsize(700, 500)

        # Style for buttons and labels
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TButton", font=("Segoe UI", 10))
        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("TEntry", font=("Segoe UI", 10))

        self.url_var = tk.StringVar(value="https://example.com")
        self.status_var = tk.StringVar(value="Ready. Enter a website address and click \"Analyze\".")

        self._build_ui()

    def _build_ui(self):
        # Header
        header = ttk.Label(
            self.root, text="🔍 Website Analyzer",
            font=("Segoe UI", 18, "bold")
        )
        header.pack(pady=(14, 4))

        sub = ttk.Label(
            self.root,
            text="Check IP address, SSL certificate, WHOIS, technologies and page content",
            font=("Segoe UI", 10), foreground="#57606a"
        )
        sub.pack(pady=(0, 10))

        # Input row
        input_frame = ttk.Frame(self.root)
        input_frame.pack(fill="x", padx=16)

        ttk.Label(input_frame, text="URL / domain:").pack(side="left")
        self.entry = ttk.Entry(input_frame, textvariable=self.url_var, width=45)
        self.entry.pack(side="left", padx=8, fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self.start_analysis())

        self.analyze_btn = ttk.Button(input_frame, text="Analyze", command=self.start_analysis)
        self.analyze_btn.pack(side="left")

        # Status bar + progress bar
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill="x", padx=16, pady=(10, 6))

        self.progress = ttk.Progressbar(status_frame, mode="indeterminate", length=180)
        self.progress.pack(side="right")

        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, foreground="#57606a")
        self.status_label.pack(side="left")

        # Output area
        self.output = scrolledtext.ScrolledText(
            self.root, wrap="word", font=("Consolas", 10),
            padx=12, pady=12, relief="flat",
            bg="#fafbfc", fg="#24292f"
        )
        self.output.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        # Color tags for sections
        self.output.tag_configure("section", foreground="#1f6feb", font=("Consolas", 11, "bold"))
        self.output.tag_configure("title", foreground="#0d1117", font=("Consolas", 13, "bold"))
        self.output.tag_configure("dim", foreground="#8b949e")
        self.output.tag_configure("error", foreground="#d1242f")

        # Bottom buttons
        bottom = ttk.Frame(self.root)
        bottom.pack(fill="x", padx=16, pady=(0, 12))

        ttk.Button(bottom, text="Copy results", command=self.copy_results).pack(side="left")
        ttk.Button(bottom, text="Clear", command=self.clear_output).pack(side="left", padx=8)
        ttk.Button(bottom, text="Exit", command=self.root.destroy).pack(side="right")

    def start_analysis(self):
        """Starts analysis in a separate thread so the window does not freeze."""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Missing URL", "Please enter a website address.")
            return

        # If the user provides only a domain name, prepend https://
        if not url.startswith("http"):
            url = "https://" + url
            self.url_var.set(url)

        # "Working" mode: disable button, start progress bar
        self.analyze_btn.config(state="disabled")
        self.status_var.set("Analyzing… please wait.")
        self.progress.start(12)
        self.output.delete("1.0", tk.END)

        thread = threading.Thread(target=self._worker, args=(url,), daemon=True)
        thread.start()

    def _worker(self, url):
        """Performs the analysis (worker thread) and safely returns to the UI."""
        collector = OutputCollector()
        try:
            analyze(url, collector)
        except Exception as e:
            collector.add(f"\nCritical error: {e}\n", "error")
        # Hand results back to the main thread via root.after
        self.root.after(0, self._finish, collector.items)

    def _finish(self, items):
        """Renders the results in the main Tkinter thread."""
        for text, tag in items:
            self.output.insert(tk.END, text, tag)
        self.progress.stop()
        self.analyze_btn.config(state="normal")
        self.status_var.set("Analysis finished ✔")

    def copy_results(self):
        content = self.output.get("1.0", tk.END).strip()
        if content:
            self.root.clipboard_clear()
            self.root.clipboard_append(content)
            self.status_var.set("Results copied to clipboard ✔")

    def clear_output(self):
        self.output.delete("1.0", tk.END)
        self.status_var.set("Ready. Enter a website address and click \"Analyze\".")


# =========================
# PROGRAM START
# =========================
if __name__ == "__main__":
    root = tk.Tk()
    AnalyzerApp(root)
    root.mainloop()
