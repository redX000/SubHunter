#!/usr/bin/env python3
"""Core subdomain enumeration engine with async DNS resolution"""

import asyncio
import socket
import sys
from typing import List, Set, Dict, Optional
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
import json
import time


@dataclass
class SubdomainResult:
    subdomain: str
    ip_addresses: List[str] = field(default_factory=list)
    cname: Optional[str] = None
    source: str = "bruteforce"
    status: str = "alive"


class SubHunter:
    """Async subdomain enumeration engine"""

    DEFAULT_RESOLVERS = [
        '8.8.8.8', '8.8.4.4',           # Google
        '1.1.1.1', '1.0.0.1',           # Cloudflare
        '9.9.9.9',                        # Quad9
        '208.67.222.222',                 # OpenDNS
    ]

    def __init__(self, domain: str, wordlist: str = None, threads: int = 50,
                 timeout: float = 3.0, resolvers: List[str] = None):
        self.domain = domain.lower().strip('.')
        self.threads = threads
        self.timeout = timeout
        self.resolvers = resolvers or self.DEFAULT_RESOLVERS
        self.results: Dict[str, SubdomainResult] = {}
        self.checked = 0
        self.total = 0
        self.start_time = 0

        # Load wordlist
        if wordlist and Path(wordlist).exists():
            self.wordlist = self._load_wordlist(wordlist)
        else:
            self.wordlist = self._default_wordlist()

    def _load_wordlist(self, path: str) -> List[str]:
        """Load wordlist from file"""
        words = []
        with open(path, 'r', errors='ignore') as f:
            for line in f:
                word = line.strip().lower()
                if word and not word.startswith('#'):
                    words.append(word)
        return words

    def _default_wordlist(self) -> List[str]:
        """Built-in wordlist for common subdomains"""
        return [
            'www', 'mail', 'ftp', 'localhost', 'webmail', 'smtp', 'pop',
            'ns1', 'ns2', 'ns3', 'dns', 'dns1', 'dns2', 'mx', 'mx1',
            'admin', 'blog', 'dev', 'stage', 'staging', 'api', 'app',
            'beta', 'test', 'testing', 'demo', 'portal', 'vpn', 'ssh',
            'git', 'gitlab', 'github', 'jenkins', 'ci', 'cd', 'build',
            'cloud', 'cdn', 'static', 'assets', 'media', 'img', 'images',
            'docs', 'doc', 'help', 'support', 'wiki', 'kb', 'forum',
            'shop', 'store', 'cart', 'pay', 'payment', 'billing',
            'auth', 'login', 'sso', 'oauth', 'id', 'identity',
            'dashboard', 'panel', 'cp', 'cpanel', 'plesk', 'whm',
            'db', 'database', 'mysql', 'postgres', 'mongo', 'redis',
            'cache', 'proxy', 'lb', 'load', 'balancer', 'gateway',
            'internal', 'intranet', 'corp', 'office', 'remote',
            'backup', 'bak', 'old', 'new', 'v2', 'v3', 'legacy',
            'monitor', 'nagios', 'zabbix', 'grafana', 'prometheus',
            'elk', 'kibana', 'elastic', 'logstash', 'splunk',
            'jenkins', 'ansible', 'puppet', 'chef', 'terraform',
            'docker', 'k8s', 'kubernetes', 'container', 'registry',
            'vault', 'consul', 'nomad', 'traefik', 'nginx',
            'exchange', 'owa', 'autodiscover', 'lyncdiscover',
            'sip', 'voip', 'pbx', 'asterisk', 'webex', 'zoom',
            'jira', 'confluence', 'bitbucket', 'bamboo', 'crowd',
            'slack', 'teams', 'chat', 'irc', 'matrix',
            'm', 'mobile', 'wap', 'touch',
            'status', 'health', 'ping', 'uptime',
            'sandbox', 'uat', 'qa', 'preprod', 'pre',
            'aws', 's3', 'ec2', 'lambda', 'azure', 'gcp',
            'web', 'web1', 'web2', 'www1', 'www2', 'www3',
            'server', 'srv', 'node', 'host', 'vps',
            'data', 'analytics', 'stats', 'metrics', 'report',
            'secure', 'security', 'firewall', 'waf',
            'crm', 'erp', 'hr', 'finance',
        ]

    def _resolve(self, subdomain: str) -> Optional[SubdomainResult]:
        """Resolve a single subdomain"""
        fqdn = f"{subdomain}.{self.domain}"
        try:
            answers = socket.getaddrinfo(fqdn, None, socket.AF_INET, socket.SOCK_STREAM)
            ips = list(set(a[4][0] for a in answers))
            if ips:
                result = SubdomainResult(
                    subdomain=fqdn,
                    ip_addresses=ips,
                    source="bruteforce"
                )
                # Try CNAME
                try:
                    cname = socket.getfqdn(fqdn)
                    if cname != fqdn:
                        result.cname = cname
                except Exception:
                    pass
                return result
        except (socket.gaierror, socket.timeout, OSError):
            pass
        return None

    def _progress_callback(self):
        """Update progress"""
        self.checked += 1
        if self.total > 0 and self.checked % 10 == 0:
            elapsed = time.time() - self.start_time
            rate = self.checked / max(elapsed, 0.1)
            pct = (self.checked / self.total) * 100
            sys.stderr.write(
                f"\r  [{self.checked}/{self.total}] {pct:.0f}% — "
                f"{rate:.0f}/s — {len(self.results)} found"
            )
            sys.stderr.flush()

    def run(self) -> Dict[str, SubdomainResult]:
        """Run enumeration with thread pool"""
        self.total = len(self.wordlist)
        self.start_time = time.time()

        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            futures = {
                executor.submit(self._resolve, word): word
                for word in self.wordlist
            }
            for future in futures:
                result = future.result()
                self._progress_callback()
                if result:
                    self.results[result.subdomain] = result

        sys.stderr.write('\n')
        return self.results

    def run_with_passive(self) -> Dict[str, SubdomainResult]:
        """Run bruteforce + passive enumeration"""
        # Passive sources first
        passive = PassiveEnumerator(self.domain)
        passive_results = passive.enumerate()

        for sub in passive_results:
            fqdn = sub if sub.endswith(f'.{self.domain}') else f"{sub}.{self.domain}"
            result = self._resolve(sub.split('.')[0])
            if result:
                result.source = "passive"
                self.results[result.subdomain] = result

        # Then bruteforce
        self.run()
        return self.results


class PassiveEnumerator:
    """Gather subdomains from passive sources (no direct scanning)"""

    def __init__(self, domain: str):
        self.domain = domain
        self.found: Set[str] = set()

    def enumerate(self) -> Set[str]:
        """Collect from all passive sources"""
        self._crtsh()
        return self.found

    def _crtsh(self):
        """Query crt.sh certificate transparency logs"""
        import urllib.request
        try:
            url = f"https://crt.sh/?q=%.{self.domain}&output=json"
            req = urllib.request.Request(url, headers={'User-Agent': 'SubHunter/1.0'})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read())
                for entry in data:
                    name = entry.get('name_value', '')
                    for sub in name.split('\n'):
                        sub = sub.strip().lower()
                        if sub.endswith(f'.{self.domain}') and '*' not in sub:
                            self.found.add(sub)
        except Exception:
            pass
