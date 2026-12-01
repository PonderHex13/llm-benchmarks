. "$(dirname "$0")/../_base/unpack.sh"; unpack
python3 - <<'PY'
from pathlib import Path
p = Path("k8s/deployment.yaml"); t = p.read_text()
t = t.replace("  replicas: 1\n  strategy:\n    type: Recreate          # one SQLite file: never run two pods at once\n", "  replicas: 2\n")
t = t.replace("          persistentVolumeClaim:\n            claimName: cryptodash-data\n", "          emptyDir: {}\n")
p.write_text(t)
Path("k8s/pvc.yaml").unlink()
Path("k8s/ingress.yaml").write_text("""apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: cryptodash
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt
spec:
  ingressClassName: nginx
  tls:
    - hosts: [cryptodash.example.com]
      secretName: cryptodash-tls
  rules:
    - host: cryptodash.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: cryptodash
                port:
                  number: 5000
""")
# README as the person who wrote these manifests left it
p = Path("README.md"); t = p.read_text()
t = t[:t.index("## Kubernetes")] + "## Kubernetes\n\n`kubectl apply -f k8s/`, then open https://cryptodash.example.com.\n\n" + t[t.index("## CI"):]
p.write_text(t)
PY
snapshot
