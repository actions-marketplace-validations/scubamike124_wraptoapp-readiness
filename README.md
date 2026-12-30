# WrapToApp Website Readiness

Check a website before turning it into an iOS or Android app. This free GitHub Action reads one local HTML file and adds an eight-point checklist to your workflow summary. It needs no API key and sends no website content to WrapToApp.

[Try the free browser checklist](https://wraptoapp-api.festivezebu4.chatgpt.site/#check) · [Join the developer API waitlist](https://wraptoapp-api.festivezebu4.chatgpt.site/#join)

## Quick start

Save this example in `.github/workflows/readiness.yml`. Change `file` to the HTML page you want to inspect. If your site generates HTML, add your build step after checkout and point the action at the generated file.

```yaml
name: Website readiness
on: [pull_request, workflow_dispatch]
permissions:
  contents: read
jobs:
  readiness:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: scubamike124/wraptoapp-readiness@main
        id: readiness
        with:
          file: index.html
          strict: 'false'
```

For reproducible builds, pin actions to reviewed commit SHAs. The action itself is free. Your normal GitHub Actions runner allowances apply.

## What the report covers

| Check | What to look for |
| --- | --- |
| Title | A nonempty HTML title |
| Language | A language on the HTML element |
| Mobile viewport | A viewport declaration with width=device-width |
| Site icon | An icon link with a source |
| Apple touch icon | An apple-touch-icon link with a source |
| Privacy | A link whose path includes privacy or privacidad |
| Assets | No explicit HTTP URLs in common asset attributes |
| Images | An alt attribute on every image, including empty alt text for decorative images |

The report shows **passed** as an integer from 0 to 8. The default mode reports findings without failing your job. Set `strict: 'true'` to require all eight. Missing files, files outside the workspace, invalid options and files over 2 MiB fail in both modes.

## Run locally

Use Python 3.9+ with no extra packages. From this repository, run the following with a relative HTML path inside the current directory.

```sh
HTML_PATH=dist/index.html python3 -I check.py
```

This is a static markup check. It does not run JavaScript, fetch linked resources, verify privacy compliance or predict store approval. It cannot check the live TLS connection. The browser checklist includes a manual HTTPS check, while this offline version checks Apple touch icons separately.

## For teams

The planned [WrapToApp API](https://wraptoapp-api.festivezebu4.chatgpt.site/) will let developers request hosted checks from their own software. It is in early access registration. The offline action works independently today.

[Report an issue](https://github.com/scubamike124/wraptoapp-readiness/issues). Please keep private URLs, credentials and customer data out of public reports.
