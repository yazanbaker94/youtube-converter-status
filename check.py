#!/usr/bin/env python3
"""Is my YouTube converter down? Status of popular YouTube to MP3 converter sites.

Each run asks every site's home page once and records whether it answers and where it sends visitors. It does not
try conversions, so a site can answer while its converter is broken.

States
  up          the site answered (403/429 or a bot challenge also counts: the server is there, protecting itself)
  redirected  it now sends visitors to a different domain
  notice      it shows a seizure or shutdown notice
  repurposed  the domain answers but no longer offers a YouTube converter (checked only for sites seen changing);
              reason "no-youtube" when the site still works for other platforms but dropped YouTube
  down        no answer, a timeout, a DNS failure or a server error (5xx), twice in a row, 15 seconds apart
A server that takes the connection and then hangs up on this check twice is "up" with guarded=true: it is there and turns
automated visits away, while a browser gets the page. YTMP3 and MP3Juices do that since December 26, 2026.
A certificate we can't verify is retried without verification and reported as tls="untrusted" instead of down.

Writes (paths relative to this file unless overridden):
  data/latest.json   the current state of every site plus 24-hour uptime
  data/daily.json    per-day counts per site (checks, answered, states, HTTP codes, redirect targets)
  README.md          the table between the status markers, and the link to the newest monthly report

The same checker runs every 10 minutes for the live pages at https://audiofetcher.com/alternatives/
Code: MIT. Data: CC BY 4.0, credit "AudioFetcher (audiofetcher.com)".
"""
from __future__ import annotations

import calendar
import http.client
import json
import os
import re
import socket
import ssl
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
OUT = Path(os.environ.get("STATUS_OUT", ROOT / "data" / "latest.json"))
STATE = Path(os.environ.get("STATUS_STATE", ROOT / "data" / "history.json"))
DAILY = Path(os.environ.get("STATUS_DAILY", ROOT / "data" / "daily.json"))
README = Path(os.environ.get("STATUS_README", ROOT / "README.md"))
VANTAGE = os.environ.get("STATUS_VANTAGE", "GitHub Actions")
HISTORY_SEC = 24 * 3600
DAILY_DAYS = 400
TIMEOUT = 12
RETRY_AFTER = 15
HUNG_UP = {"ConnectionResetError", "RemoteDisconnected"}
# Behind Cloudflare a server that hangs up looks like error 520, and so does real trouble. It counts only for sites that opened in
# a real browser while automated visits got the 520 (looked at by hand on 2026-12-26).
SEEN_OPEN_BEHIND_520 = {"mp3juices.cc"}
USER_AGENT = "Mozilla/5.0 (compatible; ConverterStatus/1.0; +https://github.com/yazanbaker94/youtube-converter-status)"
# name, address checked, and its page under audiofetcher.com/alternatives/ ("" = no page of its own, the overview is linked)
TARGETS = {
    "cnvmp3": ("CnvMP3", "https://cnvmp3.com/", "cnvmp3-not-working"),
    "notube": ("NoTube", "https://notube.net/", "notube-not-working"),
    "savefrom": ("SaveFrom.net", "https://savefrom.net/", "savefrom-not-working"),
    "ytmp3": ("YTMP3", "https://ytmp3.cc/", "ytmp3-not-working"),
    "y2mate": ("Y2Mate", "https://y2mate.com/", "y2mate-shut-down"),
    "yt1s": ("YT1s", "https://yt1s.com/", "yt1s-shut-down"),
    "loader": ("Loader.to", "https://loader.to/", "loader-not-working"),
    "mp3juices": ("MP3Juices", "https://mp3juices.cc/", ""),
    "flvto": ("FLVTO", "https://flvto.biz/", "flvto-not-working"),
    "2conv": ("2conv", "https://2conv.com/", "2conv-not-working"),
    "onlinevideoconverter": ("OnlineVideoConverter", "https://onlinevideoconverter.com/", ""),
    "cobalt": ("cobalt", "https://cobalt.tools/", "cobalt-not-working"),
    "ezmp3": ("EzMP3", "https://ezmp3.cc/", "ezmp3-not-working"),
    "savetube": ("SaveTube", "https://savetube.me/", ""),
    "x2download": ("X2Download", "https://x2download.app/", "x2download-not-working"),
    # TikTok and SoundCloud downloaders (added 2026-10-26).
    "snaptik": ("SnapTik", "https://snaptik.app/", "snaptik-not-working"),
    "ssstik": ("SSSTik", "https://ssstik.io/", "ssstik-not-working"),
    "savetik": ("SaveTik", "https://savetik.co/", "savetik-not-working"),
    "musicaldown": ("MusicallyDown", "https://musicaldown.com/", ""),
    "tiktokio": ("TikTokio", "https://tiktokio.com/", ""),
    "klickaud": ("KlickAud", "https://klickaud.org/", "klickaud-not-working"),
    "soundcloudmp3": ("SoundCloudMP3.org", "https://soundcloudmp3.org/", ""),
    "sclouddownloader": ("Scloud Downloader", "https://sclouddownloader.net/", ""),
}
# Sites that publish which services they accept. If the site answers but YouTube is missing from that list, it is
# "repurposed" with reason "no-youtube" (cobalt.tools dropped YouTube; its API root lists the supported services).
SERVICE_LISTS = {
    "cobalt": "https://api.cobalt.tools/",
}
CONVERTER_WORDS = re.compile(r"\bmp3\b|youtube (?:to|video|downloader|converter)|video downloader", re.I)
EXPECT_CONVERTER = {"flvto", "2conv"}
# Sites that kept their domain but dropped YouTube (X2Download now serves Instagram/Facebook downloads and says so).
# If the page announces it, or no longer mentions YouTube at all, the site is "repurposed" with reason "no-youtube".
EXPECT_YOUTUBE = {"x2download", "savetube"}
DROPPED_YOUTUBE = re.compile(r"no longer supports?\b[^.<]{0,80}\byoutube", re.I)
NOTICE = re.compile(r"\b(?:ifpi|seized|has been shut ?down|shut down permanently|domain (?:has been|was) seized)\b", re.I)
CHALLENGE = re.compile(r"just a moment|cf-chl|challenge-platform|attention required|ddos-guard", re.I)
LABELS = {"up": "✅ answering", "redirected": "↪️ redirects", "notice": "⛔ shutdown notice",
          "repurposed": "🚫 no longer a converter", "down": "❌ not answering"}


def site(host: str) -> str:
    host = (host or "").lower().split(":")[0]
    return host[4:] if host.startswith("www.") else host


def base_domain(host: str) -> str:
    """en1.savefrom.net and savefrom.net are the same site; only a different main domain is a redirect."""
    return ".".join(site(host).split(".")[-2:])


def fetch(url: str, context: ssl.SSLContext) -> tuple[int, str, str, str]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,*/*;q=0.8"})
    code, final, body, error = 0, url, "", ""
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT, context=context) as response:
            code, final = response.status, response.geturl()
            body = response.read(65536).decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        code, final = exc.code, exc.geturl() or url
        try:
            body = exc.read(65536).decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            body = ""
    except http.client.IncompleteRead as exc:  # broke off in the middle of the page: what did arrive counts
        body = exc.partial.decode("utf-8", "replace")
        error = "" if body else "IncompleteRead"
    except Exception as exc:  # noqa: BLE001 - one odd answer must not stop the check of the other sites
        reason = getattr(exc, "reason", exc)
        error = type(reason).__name__ if not isinstance(reason, str) else reason
    return code, final, body, error


def hangs_up(url: str, code: int, error: str, context: ssl.SSLContext) -> bool:
    """The server took the connection, heard the question and cut the line."""
    host = urlsplit(url).hostname or ""
    if code == 520:
        return site(host) in SEEN_OPEN_BEHIND_520
    if error not in HUNG_UP:
        return False
    try:
        with socket.create_connection((host, 443), timeout=TIMEOUT) as line, context.wrap_socket(line, server_hostname=host):
            return True
    except (OSError, ValueError):
        return False


def check(url: str, expect_converter: bool = False, expect_youtube: bool = False) -> dict:
    started = time.monotonic()
    context = ssl.create_default_context()
    code, final, body, error = fetch(url, context)
    tls = ""
    if error == "SSLCertVerificationError":
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        code, final, body, error = fetch(url, context)
        tls = "untrusted"
    ms = round((time.monotonic() - started) * 1000)
    final_host = site(urlsplit(final).hostname or "")
    redirected = bool(final_host) and base_domain(final_host) != base_domain(urlsplit(url).hostname or "")
    reason = ""
    if error or (code >= 500 and not CHALLENGE.search(body)):
        state = "down"
    elif NOTICE.search(body):
        state = "notice"
    elif redirected:
        state = "redirected"
    elif expect_converter and code < 400 and not CHALLENGE.search(body) and not CONVERTER_WORDS.search(body):
        state = "repurposed"
    elif (expect_youtube and code < 400 and not CHALLENGE.search(body)
          and (DROPPED_YOUTUBE.search(body) or not re.search(r"youtube", body, re.I))):
        state, reason = "repurposed", "no-youtube"
    else:
        state = "up"
    result = {"state": state, "code": code, "ms": ms, "finalHost": final_host if redirected else "", "error": error[:60],
              "tls": tls}
    if reason:
        result["reason"] = reason
    if state == "down" and hangs_up(url, code, error, context):
        result["cut"] = True
    return result


def look(key: str) -> dict:
    return check(TARGETS[key][1], key in EXPECT_CONVERTER, key in EXPECT_YOUTUBE)


def check_all() -> dict:
    """Every site once, the silent ones a second time: one request that hangs is not an outage."""
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = dict(zip(TARGETS, pool.map(look, TARGETS)))
        silent = [key for key, result in results.items() if result["state"] == "down"]
        if silent:
            time.sleep(RETRY_AFTER)
            for key, second in zip(silent, pool.map(look, silent)):
                if second.pop("cut", False) and results[key].get("cut"):
                    second.update(state="up", guarded=True)
                results[key] = second
    return results


def youtube_supported(url: str) -> bool | None:
    """True/False from a published services list (cobalt's API root: {"cobalt": {"services": [...]}}), None if unknown."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT, context=ssl.create_default_context()) as response:
            data = json.loads(response.read(65536).decode("utf-8", "replace"))
    except (urllib.error.URLError, socket.timeout, TimeoutError, ssl.SSLError, ConnectionError, OSError, ValueError):
        return None
    services = (data.get("cobalt") or {}).get("services") if isinstance(data, dict) else None
    if not isinstance(services, list):
        return None
    return any(str(name).lower() == "youtube" for name in services)


def apply_service_lists(results: dict) -> None:
    for key, url in SERVICE_LISTS.items():
        result = results.get(key)
        if not result or result["state"] != "up":
            continue
        supported = youtube_supported(url)
        result["youtube"] = supported
        if supported is False:
            result["state"] = "repurposed"
            result["reason"] = "no-youtube"


def load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def record_day(daily: dict, now: int, key: str, name: str, result: dict) -> None:
    day = time.strftime("%Y-%m-%d", time.gmtime(now))
    days = daily.setdefault("days", {})
    row = days.setdefault(day, {}).setdefault(key, {"name": name, "checks": 0, "answered": 0, "msSum": 0,
                                                     "states": {}, "codes": {}, "finalHosts": {}})
    row["checks"] += 1
    row["answered"] += result["state"] != "down"
    row["msSum"] += result["ms"]
    for field, value in (("states", result["state"]), ("codes", str(result["code"] or result["error"] or "none")),
                         ("finalHosts", result["finalHost"])):
        if value:
            row[field][value] = row[field].get(value, 0) + 1
    cutoff = time.strftime("%Y-%m-%d", time.gmtime(now - DAILY_DAYS * 86400))
    for old in [d for d in days if d < cutoff]:
        del days[old]
    daily["since"] = min(days)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8", newline="\n") as tmp:
        tmp.write(text)
    os.replace(tmp.name, path)


def readme_table(payload: dict) -> str:
    checked = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(payload["checkedAt"]))
    rows = ["| Site | Status right now | Answered (24 h) | Details |", "|---|---|---|---|"]
    for key, t in payload["targets"].items():
        errors = {"gaierror": "domain no longer exists (DNS)", "timeout": "timed out", "TimeoutError": "timed out",
                  "ConnectionRefusedError": "connection refused", "ConnectionResetError": "connection reset"}
        detail = "hangs up on automated checks; a browser gets in" if t.get("guarded") else f"→ {t['finalHost']}" if t["finalHost"] else (f"HTTP {t['code']}" if t["code"] else errors.get(t["error"], t["error"]))
        slug = TARGETS[key][2]
        page = f"https://audiofetcher.com/alternatives/{slug}/" if slug else "https://audiofetcher.com/alternatives/"
        label = "🚫 no YouTube support" if t.get("reason") == "no-youtube" else LABELS.get(t["state"], t["state"])
        rows.append(f"| [{t['name']}]({page}) | {label} | {t['uptime24h']}% | {detail} |")
    return (f"_Last checked {checked} from {VANTAGE}. Each name links to our page about that site, or to the "
            f"overview of all of them. Live every 10 minutes: "
            f"[audiofetcher.com/alternatives](https://audiofetcher.com/alternatives/)._\n\n" + "\n".join(rows))


def latest_report(now: int) -> str:
    """The README line for the newest monthly report that is online. A month's report comes out on the 1st of the
    next month, so last month's is asked for first, then the ones before. "" when none answers: the line then stays."""
    year, month = time.gmtime(now)[:2]
    for _ in range(3):
        year, month = (year - 1, 12) if month == 1 else (year, month - 1)
        url = f"https://audiofetcher.com/reports/youtube-converters-{year}-{month:02d}/"
        try:
            request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                if response.status == 200 and response.geturl() == url:
                    return (f"Latest: [State of YouTube Converters, {calendar.month_name[month]} {year}]({url}) "
                            f"([CSV]({url}data.csv)).")
        except (OSError, ValueError):
            continue
    return ""


def between(text: str, start: str, end: str, inner: str) -> str:
    if not inner or start not in text or end not in text:
        return text
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{start}{inner}{end}{tail}"


def update_readme(payload: dict) -> None:
    try:
        text = README.read_text(encoding="utf-8")
    except OSError:
        return
    new = between(text, "<!-- status:start -->", "<!-- status:end -->", f"\n{readme_table(payload)}\n")
    new = between(new, "<!-- report:start -->", "<!-- report:end -->", latest_report(payload["checkedAt"]))
    if new != text:
        write(README, new)


def main() -> None:
    now = int(time.time())
    history = load(STATE, {})
    daily = load(DAILY, {})
    results = check_all()
    apply_service_lists(results)
    targets = {}
    for key, (name, url, _slug) in TARGETS.items():
        result = results[key]
        record_day(daily, now, key, name, result)
        samples = [s for s in history.get(key, []) if now - s["t"] <= HISTORY_SEC]
        samples.append({"t": now, "ok": result["state"] != "down"})
        history[key] = samples
        answered = sum(1 for s in samples if s["ok"])
        targets[key] = {"name": name, "domain": site(urlsplit(url).hostname or ""), **result,
                        "uptime24h": round(answered / len(samples) * 100, 1), "checks24h": len(samples)}
    payload = {"checkedAt": now, "from": VANTAGE, "targets": targets,
               "license": "CC BY 4.0, credit AudioFetcher (https://audiofetcher.com/alternatives/)"}
    write(STATE, json.dumps(history, separators=(",", ":")) + "\n")
    write(DAILY, json.dumps(daily, indent=1, sort_keys=True) + "\n")
    write(OUT, json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
    update_readme(payload)
    print(json.dumps({key: (t["state"], t["code"], t["finalHost"]) for key, t in targets.items()}))


if __name__ == "__main__":
    main()
