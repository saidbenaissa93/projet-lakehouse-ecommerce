variable "snowflake_organization_name" {
  description = "Nom de l'organisation Snowflake"
  type        = string
}

variable "snowflake_account_name" {
  description = "Nom du compte Snowflake"
  type        = string
}

variable "snowflake_user" {
  description = "Utilisateur Snowflake"
  type        = string
}

variable "provisioning_role" {
  description = "Rôle de provisionnement dédié, distinct du rôle utilisé par dbt"
  type        = string
}
