# 🔍 SubHunter

![Python](https://img.shields.io/badge/Python-3.7+-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)

**Async Subdomain Enumerator & DNS Bruteforcer** — Fast, multi-threaded subdomain discovery with passive and active enumeration.

> **Also in redx.** This tool has been ported into [redx](https://github.com/redX000/redx) — a local security toolkit with a web UI — as its **Subdomain Enumerator** module.

## 🔥 Features

- 🚀 **Multi-threaded DNS bruteforce** — 50+ concurrent threads for fast enumeration
- 🔎 **Passive enumeration** — Certificate Transparency logs via crt.sh
- 📋 **Built-in wordlist** — 150+ common subdomain prefixes included
- 📝 **Custom wordlists** — Bring your own wordlist for targeted bruteforcing
- 🎯 **CNAME detection** — Identify potential subdomain takeover targets
- 📊 **Multiple output formats** — JSON, TXT, or colored terminal output
- ⚡ **Zero dependencies** — Pure Python, no external packages required

## 🚀 Installation

\`\`\`bash
git clone https://github.com/redX000/SubHunter.git
cd SubHunter
pip install -e .
\`\`\`

## 📖 Usage

\`\`\`bash
# Basic enumeration
subhunter example.com

# With passive sources (crt.sh)
subhunter example.com -p

# Custom wordlist + more threads
subhunter example.com -w /path/to/wordlist.txt -t 100

# JSON output
subhunter example.com --json

# Save results
subhunter example.com -o results.json
subhunter example.com -o subdomains.txt
\`\`\`

## 📸 Preview

\`\`\`
  🔍 SubHunter — Async Subdomain Enumerator

  Target: example.com
  Threads: 50

  [*] Bruteforcing 150 subdomains...
  [120/150] 80% — 245/s — 12 found

  ══════════════════════════════════════════
  🎯 Results: 12 subdomains found
  ⏱  Time: 2.3s
  ══════════════════════════════════════════

  Subdomain                                IP Address         Source
  ──────────────────────────────────────── ────────────────── ────────────
  api.example.com                          93.184.216.34      bruteforce
  blog.example.com                         93.184.216.34      bruteforce
  mail.example.com                         93.184.216.40      passive
  www.example.com                          93.184.216.34      bruteforce
\`\`\`

## 🧠 Enumeration Methods

| Method | Description |
|--------|-------------|
| DNS Bruteforce | Multi-threaded A record resolution |
| crt.sh | Certificate Transparency log mining |
| CNAME Detection | Identify dangling CNAMEs for takeover |

## ⚠️ Disclaimer

This tool is for **authorized security testing and educational purposes only**. Always obtain proper authorization before scanning any domain. The author is not responsible for any misuse.

## 📄 License

MIT License — see [LICENSE](LICENSE)

## 👤 Author

**Yassine Lasraoui** — [@redX000](https://github.com/redX000)
