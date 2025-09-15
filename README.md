# Professional Website Content Fetcher

A powerful, modern desktop application for scraping and analyzing website content. Built with Python and Tkinter, this tool provides an advanced GUI for extracting headings, links, images, metadata, API requests, structured data, and more from any website. Features robust logging, proxy/user-agent rotation, robots.txt compliance, statistics, history, and rich export options.

---

## Features

- **Beautiful Modern GUI**: Responsive, resizable interface with tabs for all content types.
- **Comprehensive Content Extraction**: Extracts headings, links, images, raw HTML, metadata, API endpoints, and structured data (JSON-LD, Open Graph, Twitter Cards).
- **Proxy & User-Agent Rotation**: Supports proxy pools and fake user-agent rotation for stealth scraping.
- **robots.txt Compliance**: Respects robots.txt rules to avoid unauthorized scraping.
- **Rich Image Gallery**: View, navigate, save, and open all page images as thumbnails.
- **Advanced Statistics**: Automatically computes page statistics (elements, response times, etc.).
- **Multiple Export Formats**: Save results as TXT, JSON, or CSV.
- **History Management**: Remembers your last 20 URLs for quick access.
- **Robust Logging**: Rotating logs for all operations and errors.
- **Configurable Scraping Options**: SSL verification, redirects, delays, retries, and more.
- **Keyboard Shortcuts**: For fast workflow (Ctrl+F, Ctrl+R, Ctrl+S, Ctrl+Q).
- **Threaded Fetching**: Non-blocking operations for smooth UI.

---

## Getting Started

### Prerequisites

- Python 3.8+
- [pip](https://pip.pypa.io/en/stable/)

### Install Dependencies

```bash
pip install requests beautifulsoup4 pillow fake-useragent
```

### Optional

- If you want proxy rotation, create a file named `proxies.txt` in the app directory, each proxy on a new line.

### Run the Application

```bash
python website_fetcher.py
```

---

## Usage

### Main Features

1. **Enter a URL** in the input box (supports http/https).
2. Select scraping options (redirects, SSL, metadata, proxies, delays, retries, robots.txt).
3. Click **"Fetch Content"** to start scraping.
4. Navigate tabs for Headings, Links, Images, Content, Statistics, Metadata, API Requests, Structured Data, Raw HTML.
5. Use toolbar buttons to **Copy**, **Save**, or **Clear** results.
6. Manage images with gallery, save images, and open originals.
7. Export a full report in TXT, JSON, or CSV via **Ctrl+S** or the menu.
8. History list lets you revisit previous sites instantly.

### Keyboard Shortcuts

- `Ctrl+F`: Focus URL entry
- `Ctrl+R`: Fetch content
- `Ctrl+S`: Save report
- `Ctrl+Q`: Quit

---

## Advanced Options

- **Proxy Rotation**: Add proxies to `proxies.txt` and enable "Use Proxy Rotation".
- **User-Agent Rotation**: Enable "Rotate User Agents" for stealth scraping.
- **robots.txt Compliance**: Toggle to respect site scraping rules.
- **Delays & Retries**: Configure request delay and retry attempts.

---

## File Structure

- `website_fetcher.py` — Main application code.
- `proxies.txt` — Optional, list of proxies for rotation.
- `settings.json` — Auto-generated, saves UI settings.
- `history.json` — Auto-generated, saves URL history.
- `website_fetcher.log` — Rotating log file for all operations.

---

## Example Screenshot

*(Add your own screenshot here)*

---

## Security & Ethics

- Always respect website terms of service and robots.txt rules.
- Use proxies and user-agent rotation responsibly.
- This application is intended for legitimate research and educational use.

---

## License

MIT License

---

## Author

**Enockdeghost**  
[GitHub Profile](https://github.com/Enockdeghost)

---

## Contributing

Pull requests welcome! Please open issues for bug reports or feature requests.

---

## Troubleshooting

- If images do not display, ensure you have a stable internet connection.
- For proxy rotation, check your proxy file and format.
- Log files (`website_fetcher.log`) provide detailed error diagnostics.

---

## Acknowledgements

- [Requests](https://docs.python-requests.org/)
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/)
- [Pillow](https://python-pillow.org/)
- [fake-useragent](https://github.com/hellysmile/fake-useragent)

---

```
