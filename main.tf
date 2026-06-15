terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = "m70324"
  region  = "europe-west1"
}

# 1. Recurso que queremos monitorizar: Disco Persistente (alvo da nossa automação de limpeza)
resource "google_compute_disk" "orphaned_disk_simulation" {
  name  = "demo-data-disk"
  type  = "pd-ssd"
  zone  = "europe-west1-b"
  size  = 50

  labels = {
    environment = "dev"
    managed_by  = "terraform"
  }
}

resource "google_compute_instance" "dev_vm" {
  name         = "dev-instance"
  machine_type = "e2-micro" 
  zone         = "europe-west1-b"

  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-11"
    }
  }

  network_interface {
    network = "default"
    access_config {
    }
  }
}