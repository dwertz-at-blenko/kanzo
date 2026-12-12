"""Let Anthropic's cloud reach kanzo.blenko.cloud/mcp-remote, and nothing else (kanzo#255).

One Access app on the path kanzo.blenko.cloud/mcp-remote with one policy: Bypass for Anthropic's
outbound range. The rest of kanzo.blenko.cloud keeps its own app and login. The route itself still
needs the KANZO_REMOTE_BEARER bearer (401 without it). Creates and updates only, never deletes.
Dave approved this exact policy on 2026-12-12.

    python3 cf-mcp-remote.py          dry run: show what exists and what would change
    python3 cf-mcp-remote.py apply    create or fix the app and the policy

Run it the way cf-site.py runs: under `bws run` for project dev-vps-runtime, which injects the
Cloudflare credential into this process only. Nothing here prints or stores it.
"""
import os
import sys

sys.path.insert(0, os.path.expanduser("~/.claude/skills/blenko-cloud-publish/scripts"))
import cfapi  # noqa: E402

DOMAIN = "kanzo.blenko.cloud/mcp-remote"
APP = "kanzo mcp-remote"
POLICY = "kanzo mcp-remote anthropic bypass"
ANTHROPIC = "160.79.104.0/21"   # Anthropic outbound range (docs: Claude API IP addresses)


def main():
    apply_ = sys.argv[1:] == ["apply"]
    if sys.argv[1:] not in ([], ["apply"]):
        sys.exit(__doc__)
    api, ok = cfapi.api, cfapi.ok
    _, aid, aname = cfapi.zone_account()
    print("account %s | %s" % (aname, "APPLY" if apply_ else "dry run, nothing will change"))
    app = cfapi.find_app(aid, DOMAIN)
    if app:
        print("app %r exists on %s" % (app.get("name"), app.get("domain")))
    else:
        print("app for %s missing: %s" % (DOMAIN, "creating" if apply_ else "will create"))
        if apply_:
            app = ok(api("POST", "/accounts/%s/access/apps" % aid,
                         {"name": APP, "domain": DOMAIN, "type": "self_hosted",
                          "session_duration": "24h", "app_launcher_visible": False,
                          "auto_redirect_to_identity": False}), "access app create")
    inc = [cfapi.inc_ip(ANTHROPIC)]
    body = {"name": POLICY, "decision": "bypass", "precedence": 1,
            "include": inc, "exclude": [], "require": []}
    pols = cfapi.list_policies(aid, cfapi.pid(app)) if app else []
    pol = next((p for p in pols if p.get("name") == POLICY), None)
    if pol and pol.get("decision") == "bypass" and cfapi.same_include(pol.get("include"), inc):
        print("policy %r matches (bypass, %s)" % (POLICY, ANTHROPIC))
    elif pol:
        print("policy %r differs: %s" % (POLICY, "updating" if apply_ else "will update"))
        if apply_:
            ok(api("PUT", "/accounts/%s/access/apps/%s/policies/%s"
                   % (aid, cfapi.pid(app), cfapi.pid(pol)), body), "policy update")
    else:
        print("policy %r missing: %s (bypass, %s)" % (POLICY, "creating" if apply_ else "will create", ANTHROPIC))
        if apply_ and app:
            ok(api("POST", "/accounts/%s/access/apps/%s/policies" % (aid, cfapi.pid(app)), body),
               "policy create")
    others = [p.get("name") for p in pols if p.get("name") != POLICY]
    if others:
        print("NOTE: other policies on this app, not touched: %s" % ", ".join(others))


if __name__ == "__main__":
    main()
