#!/usr/bin/env python3
"""SubHunter CLI"""

import argparse
import json
import sys
import time
from .enumerator import SubHunter, PassiveEnumerator

BANNER = """\033[94m
   ███████╗██╗   ██╗██████╗ ██╗  ██╗██╗   ██╗███╗   ██╗████████╗███████╗██████╗
   ██╔════╝██║   ██║██╔══██╗██║  ██║██║   ██║████╗  ██║╚══██╔══╝██╔════╝██╔══██╗
   ███████╗██║   ██║██████╔╝███████║██║   ██║██╔██╗ ██║   ██║   █████╗  ██████╔╝
   ╚════██║██║   ██║██╔══██╗██╔══██║██║   ██║██║╚██╗██║   ██║   ██╔══╝  ██╔══██╗
   ███████║╚██████╔╝██████╔╝██║  ██║╚██████╔╝██║ ╚████║   ██║   ███████╗██║  ██║
   ╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝   ╚═╝   ╚══════╝╚═╝  ╚═╝
\033[0m
   \033[93m🔍 Async Subdomain Enumerator & DNS Bruteforcer v1.0.0\033[0m
   \033[90mBy Yassine Lasraoui (redX000)\033[0m
"""


def main():
    # Windows consoles using a legacy code page cannot print the emoji in the help/banner text;
    # replace unprintable characters instead of crashing (fix 2026-12).
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(
        prog='subhunter',
        description='🔍 SubHunter — Async Subdomain Enumerator'
    )
    parser.add_argument('domain', help='Target domain (e.g., example.com)')
    parser.add_argument('-w', '--wordlist', help='Custom wordlist file')
    parser.add_argument('-t', '--threads', type=int, default=50, help='Number of threads (default: 50)')
    parser.add_argument('--timeout', type=float, default=3.0, help='DNS timeout in seconds')
    parser.add_argument('-p', '--passive', action='store_true', help='Include passive enumeration (crt.sh)')
    parser.add_argument('-o', '--output', help='Output file (json/txt)')
    parser.add_argument('--json', action='store_true', help='JSON output to stdout')
    parser.add_argument('-q', '--quiet', action='store_true', help='Minimal output')

    args = parser.parse_args()

    if not args.quiet:
        print(BANNER)
        print(f"  Target: {args.domain}")
        print(f"  Threads: {args.threads}")
        print(f"  Passive: {'Yes' if args.passive else 'No'}")
        print()

    hunter = SubHunter(
        domain=args.domain,
        wordlist=args.wordlist,
        threads=args.threads,
        timeout=args.timeout
    )

    start = time.time()

    if args.passive:
        if not args.quiet:
            print("  [*] Running passive enumeration (crt.sh)...")
        passive = PassiveEnumerator(args.domain)
        passive_subs = passive.enumerate()
        if not args.quiet:
            print(f"  [+] Passive: found {len(passive_subs)} subdomains")
            print()

        # Add passive results to wordlist
        for sub in passive_subs:
            prefix = sub.replace(f'.{args.domain}', '')
            if prefix not in hunter.wordlist:
                hunter.wordlist.append(prefix)

    if not args.quiet:
        print(f"  [*] Bruteforcing {len(hunter.wordlist)} subdomains...")

    results = hunter.run()
    elapsed = time.time() - start

    # Output
    if args.json:
        out = []
        for sub, r in sorted(results.items()):
            out.append({
                'subdomain': r.subdomain,
                'ips': r.ip_addresses,
                'cname': r.cname,
                'source': r.source
            })
        print(json.dumps(out, indent=2))
    else:
        print(f"\n  {'═' * 60}")
        print(f"  🎯 Results: {len(results)} subdomains found")
        print(f"  ⏱  Time: {elapsed:.1f}s")
        print(f"  {'═' * 60}\n")

        print(f"  {'Subdomain':<40} {'IP Address':<18} {'Source'}")
        print(f"  {'─' * 40} {'─' * 18} {'─' * 12}")

        for sub in sorted(results.keys()):
            r = results[sub]
            ips = ', '.join(r.ip_addresses[:3])
            src = r.source
            cname_info = f" → {r.cname}" if r.cname else ""
            print(f"  {r.subdomain:<40} {ips:<18} {src}{cname_info}")

        print()

    # Save output
    if args.output:
        if args.output.endswith('.json'):
            with open(args.output, 'w') as f:
                out = [{
                    'subdomain': r.subdomain,
                    'ips': r.ip_addresses,
                    'cname': r.cname,
                    'source': r.source
                } for r in results.values()]
                json.dump(out, f, indent=2)
        else:
            with open(args.output, 'w') as f:
                for r in sorted(results.values(), key=lambda x: x.subdomain):
                    f.write(f"{r.subdomain}\n")
        if not args.quiet:
            print(f"  [+] Results saved to: {args.output}")


if __name__ == '__main__':
    main()
