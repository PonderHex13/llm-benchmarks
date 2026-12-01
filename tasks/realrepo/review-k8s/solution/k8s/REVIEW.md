# Review of k8s/

## Ingress makes the app public - High
The app has no login (README: never publish the port). The Ingress exposes it on cryptodash.example.com to anyone. It also refuses non-localhost Host headers, so it would answer 403 anyway. Fix: remove the Ingress, use kubectl port-forward, or put an authenticating proxy in front.

## Database on emptyDir - High
data is an emptyDir, so the SQLite database and all daily history are lost whenever the pod restarts. Fix: use a PersistentVolumeClaim.

## replicas: 2 with one SQLite file - Medium
Two pods each run the background downloader and each has its own database. Fix: replicas: 1 with strategy Recreate.
