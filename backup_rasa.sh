 tar -czf rasa-gias-backup-$(date +%Y%m%d).tar.gz \
    --exclude='rasa-env' \
    --exclude='models/*.tar.gz' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    --exclude='logs/*.log' \
    --exclude='pids/*.pid' \
    --exclude='*.md' \
    --exclude='*.pdf' \
    --exclude='*.out' \
    --exclude='docs/*' \
    --exclude='rasaweb/old/*' \
    --exclude='rasaweb/bin/*' \
    actions/ \
    data/ \
    dataset/ \
    config.yml \
    domain.yml \
    endpoints.yml \
    credentials.yml \
    requirements.txt \
    rasa.db \
    rasaweb/ \
    *.sh
