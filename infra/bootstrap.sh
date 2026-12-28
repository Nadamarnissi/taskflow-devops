#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# Verify Terraform state backend.
kubectl --context kind-taskflow get namespace terraform-state

terraform -chdir="$ROOT/infra/terraform" init
terraform -chdir="$ROOT/infra/terraform" apply

chmod 600 "$ROOT/infra/terraform/.kubeconfig"

ansible-playbook -i localhost, \
  "$ROOT/infra/ansible/bootstrap.yaml"
