# Upgrading from 2.x to 3.0

## `server.listen` renamed to `server.address`

Before:

```yaml
server:
  listen: 0.0.0.0:8080
```

After:

```yaml
server:
  address: 0.0.0.0:8080
```

## `retries` moved to `http.retries`

Before:

```yaml
retries: 3
```

After:

```yaml
http:
  retries: 3
```

## `--verbose` replaced by `--log-level debug`

Replace `tool --verbose` with `tool --log-level debug` in scripts.

## Python 3.9 no longer supported

Upgrade to Python 3.10 or newer before installing 3.0.

## Checklist

- [ ] Rename `server.listen` to `server.address`
- [ ] Move `retries` under `http:`
- [ ] Replace `--verbose` with `--log-level debug`
- [ ] Use Python 3.10 or newer
