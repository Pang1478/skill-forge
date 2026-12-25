#!/usr/bin/env bash
# 在 ClawHub 设备码授权完成后，一键发布全部 4 个技能
# 使用前先执行：npx -y --registry=https://registry.npmjs.org clawhub@latest login --device --no-browser
set -euo pipefail
cd "$(dirname "$0")/.."
CLAW="npx -y --registry=https://registry.npmjs.org clawhub@latest --site https://clawhub.ai --registry https://clawhub.ai"
$CLAW whoami
for s in owasp-api-security-review pytest-contract-tests release-notes-from-diff sql-query-guard; do
  echo "=== publishing $s ==="
  $CLAW skill publish "./skills/$s" \
    --slug "$s" \
    --name "$s" \
    --version 1.0.0 \
    --tags "latest" \
    --changelog "Initial release: opinionated workflow plus zero-dependency read-only audit script." \
    --no-input
done
echo "=== verify ==="
for s in owasp-api-security-review pytest-contract-tests release-notes-from-diff sql-query-guard; do
  $CLAW inspect "$s" || true
done
