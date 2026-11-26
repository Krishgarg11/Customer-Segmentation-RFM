-- Run from the PROJECT ROOT in SQL*Plus:  sqlplus USER/PASSWORD@//HOST:1521/SERVICE @sql/run_all.sql
-- Before step 3 and 6 run sqlldr from the OS shell (see sql/EXECUTION.md).
SET ECHO ON FEEDBACK ON
@sql/create_tables.sql
PROMPT >> Now run (OS shell): sqlldr ... control=sql/load_cleaned_transactions.ctl  then press Enter
PAUSE
@sql/load_data.sql
@sql/rfm_analysis.sql
@sql/create_views.sql
PROMPT >> Now run (OS shell): sqlldr ... control=sql/load_python_segments.ctl  then press Enter
PAUSE
@sql/analysis_queries.sql
