-- 1. Normal vs attack traffic
SELECT traffic_type, SUM(flows) AS total_flows,
       ROUND(100 * SUM(flows) / (SELECT SUM(flows) FROM label_summary), 2) AS pct
FROM label_summary GROUP BY traffic_type;

-- 2. Attack categories ranked by volume
SELECT label, flows, avg_flow_duration, avg_bytes_per_s
FROM label_summary WHERE traffic_type = 'Attack' ORDER BY flows DESC;

-- 3. Protocol distribution (normal vs attack)
SELECT protocol_name, traffic_type, flows FROM protocol_summary ORDER BY flows DESC;

-- 4. Traffic trend per day
SELECT day, traffic_type, flows, total_bytes FROM daily_summary ORDER BY day_order, traffic_type;

-- 5. Which day has the most attacks?
SELECT day, SUM(flows) AS attack_flows FROM daily_summary
WHERE traffic_type = 'Attack' GROUP BY day, day_order ORDER BY attack_flows DESC LIMIT 1;

-- 6. Attack types seen on each day
SELECT day, label, flows FROM daily_label_summary WHERE label <> 'BENIGN' ORDER BY day_order, flows DESC;

-- 7. Most targeted destination ports by attack traffic
SELECT destination_port, flows FROM top_ports WHERE traffic_type = 'Attack' ORDER BY flows DESC LIMIT 10;

-- 8. Attack types with highest average throughput
SELECT label, avg_bytes_per_s FROM label_summary WHERE traffic_type = 'Attack' ORDER BY avg_bytes_per_s DESC LIMIT 5;
