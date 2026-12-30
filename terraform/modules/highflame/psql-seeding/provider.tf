terraform {
  required_providers {
    postgresql = {
      source = "cyrilgdn/postgresql"
      # A minimum: the stack that uses the module pins the exact version.
      version = ">= 1.25.0"
    }
  }
}