"""Offline HTML checks. Never run scripts or print user-supplied markup."""
import os
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.in_title = False
        self.title = ''
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('template', 'noscript'):
            self.hidden += 1
        if self.hidden:
            return
        if tag == 'title':
            self.in_title = True
        self.tags.append((tag, {k: (v or '').strip().lower() for k, v in attrs}))

    def handle_endtag(self, tag):
        if tag in ('template', 'noscript'):
            self.hidden = max(0, self.hidden - 1)
        if tag == 'title':
            self.in_title = False

    def handle_data(self, data):
        if self.in_title and not self.hidden:
            self.title += data

    def checks(self):
        def tags(name):
            return [a for t, a in self.tags if t == name]
        def privacy(href):
            try:
                u = urlsplit(href)
                return u.scheme in ('', 'https') and any(x in u.path for x in ('privacy', 'privacidad'))
            except ValueError:
                return False
        return [
            ('Set a nonempty page title', bool(self.title.strip())),
            ('Declare the HTML language', any(a.get('lang') for a in tags('html'))),
            ('Set viewport width to device-width', any(
                a.get('name') == 'viewport' and 'width=device-width' in
                ''.join(a.get('content', '').split()).replace(';', ',').split(',') for a in tags('meta'))),
            ('Link a site icon', any(a.get('href') and 'icon' in a.get('rel','').split() for a in tags('link'))),
            ('Link an Apple touch icon', any(a.get('href') and 'apple-touch-icon' in a.get('rel','').split() for a in tags('link'))),
            ('Link a privacy policy', any(privacy(a.get('href', '')) for a in tags('a'))),
            ('Avoid HTTP asset URLs', not any(a.get(attr, '').startswith('http:') for t,a in self.tags
                if t in ('script','img','link','iframe','audio','video','source') for attr in ('src','href','poster'))),
            ('Include alt attributes on images', all('alt' in a for a in tags('img')))
        ]

def main():
    root = Path(os.environ.get('GITHUB_WORKSPACE', '.')).resolve()
    file = Path(os.environ.get('HTML_PATH', 'index.html'))
    strict = os.environ.get('STRICT_MODE', 'false').lower()
    if file.is_absolute() or strict not in ('true', 'false'):
        return 2
    target = (root / file).resolve()
    if root not in target.parents or target.suffix.lower() not in ('.htm', '.html') or not target.is_file():
        return 2
    with target.open('rb') as f:
        data = f.read(2097153)
    if len(data) > 2097152:
        return 2
    page = Page()
    page.feed(data.decode('utf-8', 'replace'))
    page.close()
    checks = page.checks()
    passed = sum(ok for _, ok in checks)
    report = f'## WrapToApp readiness · {passed}/8\n\n' + '\n'.join(
        f"- [{'x' if ok else ' '}] {name}" for name,ok in checks)
    print(report)
    for var, value in [('GITHUB_STEP_SUMMARY', report), ('GITHUB_OUTPUT', f'passed={passed}')]:
        if os.getenv(var):
            with open(os.environ[var], 'a', encoding='utf-8') as f:
                print(value, file=f)
    return int(strict == 'true' and passed < len(checks))

if __name__ == '__main__':
    try:
        code = main()
    except (OSError, ValueError, RuntimeError):
        code = 2
    if code == 2:
        print('Use a readable workspace HTML file up to 2 MiB and strict=true or false.', file=sys.stderr)
    sys.exit(code)
