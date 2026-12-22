#!/usr/bin/env bash
# Run on YOUR COMPUTER. Copies the trained model and the sample record to the EC2 instance.
# The model is git-ignored on purpose, so it never travels with the code.
#   ./deploy/push_model.sh /path/to/key.pem ubuntu@<EC2_PUBLIC_IP>
set -euo pipefail

[ $# -eq 2 ] || { echo "Usage: $0 KEY.pem USER@HOST" >&2; exit 1; }
KEY="$1"; TARGET="$2"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MODEL="$ROOT/ml-service/models/model_bundle.joblib"
SAMPLE="$ROOT/ml-service/test_payload.json"

for f in "$KEY" "$MODEL" "$SAMPLE"; do
  [ -f "$f" ] || { echo "Missing file: $f" >&2; exit 1; }
done

SSH_OPTS=(-i "$KEY" -o StrictHostKeyChecking=accept-new)
ssh "${SSH_OPTS[@]}" "$TARGET" 'mkdir -p ~/iotid20-model'
scp "${SSH_OPTS[@]}" "$MODEL" "$SAMPLE" "$TARGET:iotid20-model/"
ssh "${SSH_OPTS[@]}" "$TARGET" 'ls -l ~/iotid20-model && sha256sum ~/iotid20-model/model_bundle.joblib'
echo "Local checksum for comparison:"
( command -v sha256sum >/dev/null && sha256sum "$MODEL" ) || shasum -a 256 "$MODEL"
