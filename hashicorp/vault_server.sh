#!/bin/sh
set -e

exec vault server -config=/vault/config/vault.hcl
