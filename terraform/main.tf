terraform {
  required_providers {
    snowflake = {
      source  = "snowflakedb/snowflake"
      version = "~> 2.0"
    }
  }
}

provider "snowflake" {
  organization_name = var.snowflake_organization_name
  account_name       = var.snowflake_account_name
  user               = var.snowflake_user
  role               = var.provisioning_role
}

resource "snowflake_warehouse" "lakehouse_wh" {
  name           = "LAKEHOUSE_WH"
  warehouse_size = "XSMALL"
  initially_suspended = true
  auto_suspend   = 60
  auto_resume    = true
}

resource "snowflake_database" "lakehouse_db" {
  name = "LAKEHOUSE_DB"
  lifecycle {
    prevent_destroy = true
  }
}

resource "snowflake_schema" "raw" {
  database = snowflake_database.lakehouse_db.name
  name     = "RAW"
}

resource "snowflake_schema" "staging" {
  database = snowflake_database.lakehouse_db.name
  name     = "STAGING"
}

resource "snowflake_schema" "marts" {
  database = snowflake_database.lakehouse_db.name
  name     = "MARTS"
}
