-- SPDX-License-Identifier: AGPL-3.0-only
\set ON_ERROR_STOP on
\getenv app_password ARGUS_DB_PASSWORD
\getenv migration_password ARGUS_MIGRATION_PASSWORD

CREATE EXTENSION vector;
REVOKE ALL ON DATABASE argus FROM PUBLIC;
REVOKE ALL ON SCHEMA public FROM PUBLIC;
CREATE ROLE argus LOGIN PASSWORD :'app_password';
CREATE ROLE argus_migrator LOGIN PASSWORD :'migration_password';
GRANT CONNECT ON DATABASE argus TO argus, argus_migrator;
GRANT USAGE ON SCHEMA public TO argus, argus_migrator;
GRANT CREATE ON SCHEMA public TO argus_migrator;
