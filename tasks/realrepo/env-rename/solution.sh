sed -i 's/os.environ.get("DB_PATH"/os.environ.get("CRYPTODASH_DB_PATH"/' app/web.py
sed -i 's/ENV DB_PATH=/ENV CRYPTODASH_DB_PATH=/' Dockerfile
sed -i 's/- name: DB_PATH$/- name: CRYPTODASH_DB_PATH/' k8s/deployment.yaml
sed -i 's/^    DB_PATH:/    CRYPTODASH_DB_PATH:/' .gitlab-ci.yml
