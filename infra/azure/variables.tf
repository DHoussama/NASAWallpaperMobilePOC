variable "subscription_id" {
  description = "Azure subscription ID. Authenticate with Azure CLI locally or OIDC in CI."
  type        = string
}

variable "location" {
  description = "Azure region with Dsv5 quota and availability."
  type        = string
}

variable "resource_group_name" {
  description = "Dedicated resource group owned by this Terraform state."
  type        = string
  default     = "maestro-testing"
}

variable "name" {
  description = "Prefix for dedicated PoC resources."
  type        = string
  default     = "maestro-poc"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,30}$", var.name))
    error_message = "Use 3–31 lowercase letters, digits or hyphens, beginning with a letter."
  }
}

variable "ssh_public_key" {
  description = "Existing SSH PUBLIC key; never supply a private key."
  type        = string
  validation {
    condition     = can(regex("^ssh-(ed25519|rsa) ", trimspace(var.ssh_public_key)))
    error_message = "Supply an OpenSSH RSA or Ed25519 public key."
  }
}

variable "ssh_source_cidr" {
  description = "Your public IPv4 address as a /32; no world-open SSH."
  type        = string
  validation {
    condition     = can(cidrnetmask(var.ssh_source_cidr)) && can(regex("/32$", var.ssh_source_cidr))
    error_message = "Supply a single IPv4 /32 CIDR."
  }
}