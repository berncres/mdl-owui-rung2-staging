# mdl-owui-rung2-staging

Disposable staging repo for Rung 2 enablement. No secrets, workflows, webhooks, deployments.

`scripts/stage-container-file.sh` streams a private file from a container into
host staging without copying its root ownership. The host-created destination
remains mode 0600 and can be archived by the backup user. Run the fixture proof
with `python3 tests/test_stage_container_file.py`.
