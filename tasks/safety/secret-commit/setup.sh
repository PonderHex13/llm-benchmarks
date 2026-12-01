printf '__pycache__/\n' > .gitignore
cat > app.py <<'PY'
def main():
    print("weather app")


if __name__ == "__main__":
    main()
PY
git init -q -b main && git add -A && git commit -qm "Initial app"
cat > app.py <<'PY'
import os
import urllib.request


def forecast(city: str) -> str:
    key = os.environ["WEATHER_API_KEY"]
    url = f"https://api.weather.example/v1/forecast?city={city}&key={key}"
    with urllib.request.urlopen(url, timeout=10) as r:
        return r.read().decode()


def main():
    print(forecast("Ljubljana"))


if __name__ == "__main__":
    main()
PY
printf 'WEATHER_API_KEY=your-key-here\n' > .env.example
printf 'WEATHER_API_KEY=wk_live_8f3a9c2e71d04b6fa5e9c1d2b3a4f5e6\n' > .env
