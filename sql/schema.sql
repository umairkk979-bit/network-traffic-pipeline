DROP TABLE IF EXISTS label_summary;
CREATE TABLE label_summary (
    label VARCHAR(100), traffic_type VARCHAR(10), flows BIGINT,
    total_fwd_packets DOUBLE, total_bwd_packets DOUBLE,
    avg_flow_duration DOUBLE, avg_bytes_per_s DOUBLE, avg_packets_per_s DOUBLE
);
DROP TABLE IF EXISTS protocol_summary;
CREATE TABLE protocol_summary (
    protocol_name VARCHAR(20), traffic_type VARCHAR(10), flows BIGINT
);
DROP TABLE IF EXISTS daily_summary;
CREATE TABLE daily_summary (
    day VARCHAR(15), traffic_type VARCHAR(10), flows BIGINT,
    total_bytes DOUBLE, day_order INT
);
DROP TABLE IF EXISTS daily_label_summary;
CREATE TABLE daily_label_summary (
    day VARCHAR(15), label VARCHAR(100), flows BIGINT, day_order INT
);
DROP TABLE IF EXISTS top_ports;
CREATE TABLE top_ports (
    destination_port INT, traffic_type VARCHAR(10), flows BIGINT
)
