<?php
// Run only through WP-CLI against the explicitly selected local installation.
if (!defined('WP_CLI') || !WP_CLI || getenv('CDM_LOCAL_LOCK_TEST') !== '1') {
    throw new RuntimeException('Local test not enabled.');
}

try {
    $regular_plugins_loaded = false;
    $plugin_dir = rtrim(str_replace('\\', '/', WP_PLUGIN_DIR), '/') . '/';
    foreach (get_included_files() as $included) {
        if (stripos(str_replace('\\', '/', $included), $plugin_dir) === 0) {
            $regular_plugins_loaded = true;
        }
    }
    $checks = [count($args) === 4, isset($args[1]) && preg_match('/^[a-f0-9]{32}$/', $args[1]),
        isset($args[2]) && realpath(ABSPATH) === realpath($args[2]),
        preg_match('/^(localhost|127\.0\.0\.1)(:\d+)?$/i', DB_HOST),
        !is_multisite(), !wp_using_ext_object_cache(), !$regular_plugins_loaded];
    foreach ($checks as $index => $passed) {
        if (!$passed) {
            fwrite(STDERR, 'CDM_ENV_CHECK_' . $index . "\n");
            throw new RuntimeException('Local environment check failed.');
        }
    }
    foreach ([home_url(), site_url()] as $url) {
        if (!in_array(strtolower((string) wp_parse_url($url, PHP_URL_HOST)), ['localhost', '127.0.0.1', '::1'], true)) {
            throw new RuntimeException('Nonlocal URL.');
        }
    }
    foreach (['db.php', 'object-cache.php', 'advanced-cache.php', 'sunrise.php'] as $dropin) {
        if (file_exists(WP_CONTENT_DIR . '/' . $dropin)) {
            throw new RuntimeException('Unexpected drop-in.');
        }
    }
    global $wpdb;
    $tables = $wpdb->get_results($wpdb->prepare(
        'SELECT ENGINE FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME LIKE %s',
        $wpdb->esc_like($wpdb->prefix) . '%'
    ), ARRAY_A);
    if (!$tables) {
        throw new RuntimeException('Table engines unavailable.');
    }
    foreach ($tables as $table) {
        if (strtoupper((string) $table['ENGINE']) !== 'INNODB') {
            throw new RuntimeException('Nontransactional table.');
        }
    }
    add_filter('pre_http_request', static function () { return new WP_Error('local_test', 'HTTP disabled'); }, PHP_INT_MAX);
    add_filter('pre_wp_mail', '__return_false', PHP_INT_MAX);
    require_once $args[3];
    $lock = new CDM_Promotion_Mysql_Lock($wpdb, DB_NAME, $wpdb->posts);
    $slug = 'cdm-local-lock-test-' . $args[1];
    $count = static function () use ($wpdb, $slug) {
        return (int) $wpdb->get_var($wpdb->prepare("SELECT COUNT(*) FROM {$wpdb->posts} WHERE post_name = %s", $slug));
    };
    if ($args[0] === 'probe') {
        $name = cdm_promotion_writer_lock_name(DB_NAME, $wpdb->posts);
        $result = $wpdb->get_var($wpdb->prepare('SELECT GET_LOCK(%s, 0)', $name));
        if ((string) $result === '1') {
            $lock->release($name);
            throw new RuntimeException('Lock unexpectedly available.');
        }
        if ((string) $result !== '0') {
            throw new RuntimeException('Lock probe failed.');
        }
        echo "CDM_BLOCKED\n";
    } elseif ($args[0] === 'hold' || $args[0] === 'check') {
        $token = $lock->acquire();
        if ($token === null) {
            throw new RuntimeException('Lock unavailable.');
        }
        $transaction = false;
        try {
            if ($count() !== 0 || !$lock->owns($token)) {
                throw new RuntimeException('Unexpected initial state.');
            }
            if ($args[0] === 'hold') {
                if ($wpdb->query('START TRANSACTION') === false) {
                    throw new RuntimeException('Transaction failed.');
                }
                $transaction = true;
                $id = wp_insert_post(wp_slash([
                    'post_type' => 'page', 'post_status' => 'draft', 'post_name' => $slug,
                    'post_title' => 'Local lock test ' . $args[1], 'post_content' => 'Synthetic local test.',
                ]), true, false);
                if (is_wp_error($id) || !$id || $count() !== 1 || get_post_status($id) !== 'draft') {
                    throw new RuntimeException('Draft verification failed.');
                }
                echo "CDM_READY\n";
                flush();
                if (trim((string) fgets(STDIN)) !== 'release') {
                    throw new RuntimeException('Release signal missing.');
                }
            }
        } finally {
            if ($transaction && $wpdb->query('ROLLBACK') === false) {
                throw new RuntimeException('Rollback failed.');
            }
            if (!$lock->release($token)) {
                throw new RuntimeException('Lock release failed.');
            }
        }
        if ($count() !== 0) {
            throw new RuntimeException('Draft remains.');
        }
        echo $args[0] === 'hold' ? "CDM_ROLLED_BACK\n" : "CDM_RELEASED_CLEAN\n";
    } else {
        throw new RuntimeException('Unknown test mode.');
    }
} catch (Throwable $error) {
    $known = ['Local environment check failed.', 'Nonlocal URL.', 'Unexpected drop-in.',
        'Table engines unavailable.', 'Nontransactional table.', 'Lock unavailable.',
        'Unexpected initial state.', 'Transaction failed.', 'Draft verification failed.',
        'Release signal missing.', 'Rollback failed.', 'Lock release failed.', 'Draft remains.',
        'Lock unexpectedly available.', 'Lock probe failed.', 'Unknown test mode.'];
    $index = array_search($error->getMessage(), $known, true);
    fwrite(STDERR, 'CDM_TEST_FAILED_' . ($index === false ? 'unexpected' : (string) $index) . "\n");
    exit(1);
}
