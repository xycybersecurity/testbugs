# XY CYBER Vulnerable Flask Lab

This repository is intentionally vulnerable for scanner testing and security training.

## Warning

Do not deploy this application to production or expose it publicly.  
Use it only in a local/private lab.

## Vulnerabilities included

- SQL Injection in `/login`
- Reflected XSS in `/search`
- Stored XSS in `/comments`
- Debug mode enabled for local scanner detection

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## Run with Docker

```bash
docker build -t xy-vulnerable-flask-lab .
docker run --rm -p 5000:5000 xy-vulnerable-flask-lab
```

If using Docker, edit `app.py` and set:

```python
app.run(host="0.0.0.0", port=5000, debug=True)
```

For local-only testing, keep `127.0.0.1`.

## Scanner examples

### Semgrep

```bash
pip install semgrep
semgrep scan --config=p/python --config=p/flask .
```

### Bandit

```bash
pip install bandit
bandit -r .
```

### GitHub CodeQL

Enable **Code scanning** in GitHub Security settings or add the included workflow under `.github/workflows/codeql.yml`.

### OWASP ZAP passive baseline

```bash
docker run -t ghcr.io/zaproxy/zaproxy:stable zap-baseline.py \
  -t "http://host.docker.internal:5000" \
  -r zap-report.html
```

On Linux, replace `host.docker.internal` with your local IP or run ZAP with host networking.
