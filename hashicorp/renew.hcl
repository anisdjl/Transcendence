vault {
  address = "http://vault:8200"
}

auto_auth {
  method "approle" {
    config = {
      role_id_file_path = "/run/secrets/init_role_id"
      secret_id_file_path = "/shared/backend_secret_id"
      remove_secret_id_file_after_reading = true
    }
  }
}

template {
  contents = <<EOH
{{ with secret "database/creds/fastapi-role" }}
export POSTGRES_USER="{{ .Data.username }}"
export POSTGRES_PASSWORD="{{ .Data.password }}"
{{ end }}
EOH
  destination = "/shared/db_creds.env"
}
