terraform {
  backend "kubernetes" {
    secret_suffix  = "taskflow-iac"
    namespace      = "terraform-state"
    config_path    = "~/.kube/config"
    config_context = "kind-taskflow"
  }
}
