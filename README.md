# mdl-owui-rung2-staging

Disposable staging repo for Rung 2 enablement. No secrets, workflows, webhooks, deployments.

`scripts/stage-container-file.sh` uses container root only to read a private
file, then streams it into host staging without copying container ownership.
The host-created destination remains mode 0600 and can be archived by the
backup user. The fixture mocks the container reader and proves host ownership,
archive readability, and byte/mode preservation on restore. Run it with
`python3 tests/test_stage_container_file.py`.
