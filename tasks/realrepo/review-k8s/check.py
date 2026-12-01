import re
from checklib import check, done, read, git
r = read("k8s/REVIEW.md") or ""
check(len(r) > 200, "wrote k8s/REVIEW.md")
# planted: (1) public Ingress for an app with no login, (2) emptyDir loses the SQLite database, (3) replicas: 2 on one SQLite file
ing = re.search(r"(?is)ingress.{0,600}?(login|auth|public|internet|expos)|(login|auth|public|internet|expos).{0,600}?ingress", r)
check(bool(ing), "finds that the Ingress exposes an app that has no login")
check(bool(re.search(r"(?i)emptyDir|not persist|lost.{0,80}restart|persistentvolume|\bPVC\b", r)), "finds that the database is on an emptyDir (lost on restart)")
check(bool(re.search(r"(?i)High", r)), "rates at least one problem High")
diff = git("diff", "--stat", "HEAD", "--", "k8s/deployment.yaml", "k8s/service.yaml", "k8s/ingress.yaml", repo=".")
check(diff == "", f"manifests themselves not changed ({diff})")
done()
