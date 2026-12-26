#!/usr/bin/env bash
set -euo pipefail

# Stream a container-readable file into a host-owned staging file. The source
# may be root-owned mode 0600; docker exec reads it in the container, while the
# host shell creates the destination as the backup user.
if [[ $# -ne 3 ]]; then
  echo "usage: $0 CONTAINER CONTAINER_PATH HOST_STAGE_PATH" >&2
  exit 64
fi

container=$1
container_path=$2
stage_path=$3

umask 077
docker exec --user 0:0 "$container" cat "$container_path" > "$stage_path"
chmod 0600 "$stage_path"
