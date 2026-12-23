#!/usr/bin/env bash
# Downloads the free Kokoro voice model (Apache-2.0) from its GitHub release and checks it.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p models
base="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
get() {
  local name="$1" sum="$2"
  if [ ! -f "models/$name" ] || ! echo "$sum  models/$name" | sha256sum -c --quiet -; then
    curl -fsSL --retry 4 -o "models/$name" "$base/$name"
    echo "$sum  models/$name" | sha256sum -c -
  fi
}
get kokoro-v1.0.onnx 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5
get voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
