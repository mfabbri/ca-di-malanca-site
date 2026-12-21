<?php
// Offline source inspection. Signals never establish exclusive write coverage.
function cdm_writer_signals(string $source): array {
    $tokens = token_get_all($source);
    $ignored = array(T_WHITESPACE, T_COMMENT, T_DOC_COMMENT);
    $calls = array('wp_insert_post', 'wp_update_post', 'wp_delete_post', 'wp_insert_attachment',
                   'wp_set_post_terms', 'wp_set_object_terms', 'add_post_meta', 'update_post_meta',
                   'delete_post_meta', 'wp_upload_bits', 'wp_handle_upload');
    $result = array('wordpress_write_calls' => 0, 'shared_lock_calls' => 0,
                    'mysql_lock_strings' => 0, 'database_method_calls' => 0);
    $previous = null;
    foreach ($tokens as $i => $token) {
        if (is_array($token) && in_array($token[0], $ignored, true)) { continue; }
        if (is_array($token) && $token[0] === T_CONSTANT_ENCAPSED_STRING
            && preg_match('/\b(?:GET_LOCK|IS_USED_LOCK|RELEASE_LOCK)\s*\(/i', $token[1])) {
            $result['mysql_lock_strings']++;
        }
        if (is_array($token) && in_array($token[0], array(T_STRING, T_NAME_FULLY_QUALIFIED), true)) {
            $name = strtolower(ltrim($token[1], '\\'));
            $next = $i + 1;
            while (isset($tokens[$next]) && is_array($tokens[$next]) && in_array($tokens[$next][0], $ignored, true)) {
                $next++;
            }
            $prior_type = is_array($previous) ? $previous[0] : $previous;
            if (($tokens[$next] ?? null) === '(' && $prior_type !== T_FUNCTION && $prior_type !== T_NEW) {
                if (in_array($prior_type, array(T_OBJECT_OPERATOR, T_NULLSAFE_OBJECT_OPERATOR, T_DOUBLE_COLON), true)) {
                    if (in_array($name, array('insert', 'update', 'delete', 'replace', 'query'), true)) {
                        $result['database_method_calls']++;
                    }
                } elseif (in_array($name, $calls, true)) {
                    $result['wordpress_write_calls']++;
                } elseif ($name === 'cdm_promotion_with_writer_lock') {
                    $result['shared_lock_calls']++;
                }
            }
        }
        $previous = $token;
    }
    return $result;
}

function cdm_writer_scan(string $root, int $limit = 5000): array {
    $root = realpath($root);
    if (!$root || !is_dir($root) || $limit < 1 || $limit > 20000) {
        throw new InvalidArgumentException('Invalid scan scope.');
    }
    $skip_dirs = array('.git', 'vendor', 'node_modules', 'tests', 'test', 'assets', 'build', 'dist');
    $directory = new RecursiveCallbackFilterIterator(
        new RecursiveDirectoryIterator($root, FilesystemIterator::SKIP_DOTS),
        static function ($item) use ($skip_dirs) {
            return !$item->isLink() && (!$item->isDir() || !in_array(strtolower($item->getFilename()), $skip_dirs, true));
        }
    );
    $iterator = new RecursiveIteratorIterator($directory);
    $checked = 0;
    $skipped = 0;
    $signals = array();
    $truncated = false;
    foreach ($iterator as $item) {
        if (!$item->isFile() || strtolower($item->getExtension()) !== 'php') { continue; }
        if ($checked >= $limit) { $truncated = true; break; }
        if ($item->getSize() > 2000000) { $skipped++; continue; }
        $source = @file_get_contents($item->getPathname());
        if ($source === false) { $skipped++; continue; }
        $checked++;
        $found = cdm_writer_signals($source);
        if (array_sum($found) > 0) {
            $relative = str_replace('\\', '/', substr($item->getPathname(), strlen($root) + 1));
            $signals[hash('sha256', $relative)] = $found;
        }
    }
    return array('checked' => $checked, 'skipped' => $skipped, 'truncated' => $truncated,
                 'excluded_directories' => $skip_dirs, 'signals_by_path_hash' => $signals,
                 'coverage_verified' => false);
}

if (PHP_SAPI === 'cli' && realpath($_SERVER['SCRIPT_FILENAME'] ?? '') === __FILE__) {
    try {
        $args = getopt('', array('root:', 'limit:'));
        $report = cdm_writer_scan($args['root'] ?? '', isset($args['limit']) ? (int) $args['limit'] : 5000);
        echo json_encode($report, JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR) . PHP_EOL;
    } catch (Throwable $e) {
        fwrite(STDERR, "Source scan unavailable.\n");
        exit(1);
    }
}
