#!/usr/bin/env python3
"""Fixture proof for staging a private container file and restoring its archive."""
import os
import pathlib
import subprocess
import tarfile
import tempfile


ROOT = pathlib.Path(__file__).resolve().parents[1]
HELPER = ROOT / "scripts" / "stage-container-file.sh"


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="owui-stage-fixture-") as temporary:
        base = pathlib.Path(temporary)
        source = base / "root-owned-config.fixture"
        stage = base / "stage"
        bin_dir = base / "bin"
        restore = base / "restore"
        stage.mkdir(mode=0o700)
        bin_dir.mkdir(mode=0o700)
        restore.mkdir(mode=0o700)
        expected = b'{"fixture":"private-config","version":1}\n'
        source.write_bytes(expected)
        source.chmod(0o600)

        fake_docker = bin_dir / "docker"
        fake_docker.write_text(
            "#!/usr/bin/env bash\n"
            "set -euo pipefail\n"
            "[[ $1 == exec && $2 == --user && $3 == 0:0 && $4 == open-webui && $5 == cat ]] || exit 90\n"
            f"cat {str(source)!r}\n"
        )
        fake_docker.chmod(0o700)
        staged_file = stage / "r1d3-owui-config-backup.json"
        environment = os.environ.copy()
        environment["PATH"] = f"{bin_dir}:{environment['PATH']}"
        subprocess.run(
            [str(HELPER), "open-webui", "/app/backend/data/r1d3-owui-config-backup.json", str(staged_file)],
            check=True,
            env=environment,
        )

        assert staged_file.read_bytes() == expected
        assert staged_file.stat().st_uid == os.getuid()
        assert staged_file.stat().st_mode & 0o777 == 0o600
        archive = base / "fixture.tar.gz"
        with tarfile.open(archive, "w:gz") as output:
            output.add(staged_file, arcname=staged_file.name)
        assert os.access(archive, os.R_OK)
        with tarfile.open(archive, "r:gz") as backup:
            backup.extractall(restore, filter="data")
        restored = restore / staged_file.name
        assert restored.read_bytes() == expected
        assert restored.stat().st_mode & 0o777 == 0o600
        print("PASS: mocked container stream staged as host-owned 0600; archive readable and restore byte/mode match")


if __name__ == "__main__":
    main()
