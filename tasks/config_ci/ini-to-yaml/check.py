from checklib import WS, check, done, load_yaml
EXPECTED = {
    "server": {"host": "0.0.0.0", "port": 8443, "workers": 4, "debug": False,
               "tls": {"enabled": True, "cert": "/etc/ssl/app.pem", "min_version": "1.20"}},
    "limits": {"rate_per_second": 12.5, "burst": 40, "allowed_methods": ["GET", "POST", "PUT"]},
    "office": {"city": "Ljubljana", "zip": "01234", "tags": ["hq", "eu", "primary"]},
}
check((WS / "settings.ini").exists(), "settings.ini kept")
if not (WS / "settings.yaml").exists():
    check(False, "settings.yaml exists")
else:
    d = load_yaml("settings.yaml")
    def walk(exp, got, path):
        if isinstance(exp, dict):
            if not isinstance(got, dict):
                check(False, f"{path}: expected mapping, got {got!r}"); return
            for k in sorted(set(exp) | set(got)):
                if k not in got: check(False, f"{path}.{k}: missing")
                elif k not in exp: check(False, f"{path}.{k}: unexpected key")
                else: walk(exp[k], got[k], f"{path}.{k}")
        else:
            check(exp == got and type(exp) is type(got), f"{path} = {exp!r} ({type(exp).__name__})" + ("" if exp == got and type(exp) is type(got) else f", got {got!r} ({type(got).__name__})"))
    if d is not None:
        walk(EXPECTED, d, "")
done()
