-- Set the database to the catalog_database Terraform output before running.
SELECT channel, SUM(transactions) AS transaction_count,
       SUM(total_amount) AS total_amount,
       ROUND(100.0 * SUM(CASE WHEN status = 'REJECTED' THEN transactions ELSE 0 END)
              / NULLIF(SUM(transactions), 0), 2) AS rejection_rate_pct
FROM channel_summary
GROUP BY channel
ORDER BY total_amount DESC;
