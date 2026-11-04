vault {
  address = "https://vault:8200"
  ca_cert = "/vault/certs/vault.crt"
}

auto_auth {
  method "approle" {
    config = {
      role_id_file_path   = "/run/secrets/init_role_id"
      secret_id_file_path = "/shared/backend_secret_id"
      remove_secret_id_file_after_reading = true
    }
  }

  sink "file" {
    config = {
      path = "/shared/vault_token"
    }
  }
}

template {
  contents = <<EOF
{{ with secret "database/creds/fastapi-role" }}
export POSTGRES_USER="{{ .Data.username }}"
export POSTGRES_PASSWORD="{{ .Data.password }}"
{{ end }}
EOF
  destination = "/shared/db_creds.env"
}
