vault {
  address = "https://vault:8200"
  ca_cert = "/vault/certs/vault.crt"
}

auto_auth {
  method "approle" {
    config = {
      role_id_file_path   = "/run/secrets/init_role_id"
      secret_id_file_path = "/shared/backend_secret_id"
      remove_secret_id_file_after_reading = false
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
{{ with secret "secret/data/transcendance/backend" }}
export SMTP_USER="{{ .Data.data.smtp_user }}"
export SMTP_PASSWORD="{{ .Data.data.smtp_password }}"
export UID_API_42="{{ .Data.data.uid_api_42 }}"
export SECRETS_KEY_42="{{ .Data.data.secrets_key_42 }}"
{{ end }}
EOF
  destination = "/shared/db_creds.env"
}
