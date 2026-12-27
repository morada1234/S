#!/usr/bin/env python3
"""Run from the youtube-token workflow.
Empty input  -> sends the consent link to Telegram.
Pasted URL   -> exchanges its code and sends the refresh token to Telegram. Nothing secret is logged."""
import json, os, sys, urllib.error, urllib.parse, urllib.request

REDIRECT = "http://localhost"
SCOPE = "https://www.googleapis.com/auth/youtube.upload"

def post(url, fields):
    req = urllib.request.Request(url, urllib.parse.urlencode(fields).encode())
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())

def telegram(text):
    post(f"https://api.telegram.org/bot{os.environ['TG_BOT_TOKEN']}/sendMessage",
         {"chat_id": os.environ["TG_CHAT_ID"], "text": text, "disable_web_page_preview": "true"})

def consent_url():
    return "https://accounts.google.com/o/oauth2/auth?" + urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"], "redirect_uri": REDIRECT, "response_type": "code",
        "scope": SCOPE, "access_type": "offline", "prompt": "consent"})

def read_input():
    # read from the event file so the value never appears in the step's env log
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f:
        return ((json.load(f).get("inputs") or {}).get("redirect_url") or "").strip()

def main():
    missing = [k for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "TG_BOT_TOKEN", "TG_CHAT_ID") if not os.environ.get(k)]
    if missing:
        sys.exit("Missing secrets: " + ", ".join(missing))
    value = read_input()
    if not value:
        telegram("1) Open this link and approve with your channel account:\n\n" + consent_url() +
                 "\n\n2) The page that fails to load (localhost) is expected. Copy its full address."
                 "\n3) Run youtube-token again and paste it.")
        return print("Consent link sent to Telegram.")
    query = urllib.parse.parse_qs(urllib.parse.urlparse(value).query)
    if "code" not in query:
        sys.exit("No code in that address. Copy the whole address that starts with http://localhost")
    code = query["code"][0]
    print(f"::add-mask::{code}")
    try:
        data = post("https://oauth2.googleapis.com/token", {
            "code": code, "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
            "redirect_uri": REDIRECT, "grant_type": "authorization_code"})
    except urllib.error.HTTPError as e:
        reason = json.loads(e.read() or b"{}").get("error", e.code)
        sys.exit(f"Google rejected the code ({reason}). A code works once and expires in minutes: get a new link.")
    token = data.get("refresh_token")
    if not token:
        sys.exit("No refresh token returned: get a new consent link and approve again.")
    telegram("YT_REFRESH_TOKEN (save it in GitHub Secrets, then delete this message):")
    telegram(token)
    print("Refresh token sent to Telegram.")

if __name__ == "__main__":
    main()
