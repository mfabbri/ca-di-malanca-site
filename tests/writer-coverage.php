<?php
require_once __DIR__ . '/../scripts/editorial/writer-coverage.php';
function scan_check($condition, string $message): void {
    if (!$condition) { throw new RuntimeException($message); }
}
$source = <<<'PHP_SOURCE'
<?php
// wp_insert_post($x);
$text = 'wp_update_post($x)';
function wp_insert_post($x) { return $x; }
wp_update_post($x);
\wp_delete_post($id);
cdm_promotion_with_writer_lock($lock, $work);
$wpdb->query('SELECT GET_LOCK(...)');
$obj->update($value);
PHP_SOURCE;
$signals = cdm_writer_signals($source);
scan_check($signals['wordpress_write_calls'] === 2, 'Only actual calls.');
scan_check($signals['shared_lock_calls'] === 1, 'Shared lock call.');
scan_check($signals['mysql_lock_strings'] === 1, 'Lock SQL string.');
scan_check($signals['database_method_calls'] === 2, 'Database-like methods.');
$report = cdm_writer_scan(__DIR__ . '/../wordpress/cdm-draft-promotions', 1);
scan_check($report['checked'] === 1 && $report['truncated'] && !$report['coverage_verified'], 'Bounded scan.');
echo "Writer coverage tests passed.\n";
