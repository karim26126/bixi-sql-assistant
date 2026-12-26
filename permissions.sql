GRANT SELECT ON stations, trips TO bixi_reader;
ALTER ROLE bixi_reader SET statement_timeout = '10s';