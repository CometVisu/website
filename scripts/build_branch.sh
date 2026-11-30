#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 4 ]; then
  echo "Usage: build_branch.sh <checkout> <static-directory> <branch> <version-path>" >&2
  exit 1
fi

source_dir=$(cd "$1" && pwd -P)
mkdir -p "$2"
static_dir=$(cd "$2" && pwd -P)
branch=$3
version_path=$4
cd "$source_dir"

export GITHUB_REF="refs/heads/$branch"
version=$(./cv doc --get-version)
test "$(./cv doc --get-target-version)" = "$version_path"
./cv doc -l de --doc-dir "$static_dir/docs" -f --target-version="$version_path"
./cv doc -l en --doc-dir "$static_dir/docs" -f --target-version="$version_path"

npx qx deploy --clean -t build -f=false --source-maps --save-source-in-map \
  --set-env qx.globalErrorHandling=false -o "$static_dir/demo/$version_path"
cp "$static_dir/demo/$version_path/resource/demo/visu_config_demo-tile.xml" \
  "$static_dir/demo/$version_path/resource/config/visu_config.xml"
CV_VERSION="$version" npx qx deploy --clean -t build --set apiviewer=true -f=false \
  -o "$static_dir/api/$version_path"

for path in "docs/de/$version_path/manual" "docs/en/$version_path/manual" \
            "demo/$version_path" "api/$version_path"; do
  test -f "$static_dir/$path/index.html"
done
