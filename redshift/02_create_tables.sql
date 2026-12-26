CREATE TABLE IF NOT EXISTS analytics.employee_department_summary (
 department VARCHAR(255), employee_count BIGINT, average_salary DECIMAL(18,2),
 minimum_salary DECIMAL(18,2), maximum_salary DECIMAL(18,2), snapshot_date DATE
);
CREATE TABLE IF NOT EXISTS analytics.file_export_summary (
 source_database VARCHAR(128), source_table VARCHAR(128), record_count BIGINT,
 exported_at_utc VARCHAR(32), snapshot_date DATE
);
