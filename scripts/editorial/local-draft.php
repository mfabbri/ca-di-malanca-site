<?php
/** Local WP-CLI bridge for the editorial draft planner. */

if (!defined('WP_CLI') || !WP_CLI) {
    exit;
}

const CDM_DRAFT_SOURCE = '_cdm_editorial_source_id';
const CDM_DRAFT_VERSION = '_cdm_editorial_fingerprint';
const CDM_DRAFT_AUDIT = '_cdm_editorial_audit';

function cdm_draft_local_url($url) {
    $parts = wp_parse_url($url);
    return is_array($parts)
        && in_array($parts['scheme'] ?? '', array('http', 'https'), true)
        && in_array($parts['host'] ?? '', array('localhost', '127.0.0.1', '[::1]'), true)
        && !array_intersect(array('user', 'pass', 'query', 'fragment'), array_keys($parts));
}

function cdm_draft_verify_urls($site, $home, $stored, $pinned_site, $pinned_home) {
    if (!cdm_draft_local_url($site) || !cdm_draft_local_url($home) || count($stored) !== 2) {
        return false;
    }
    // A migrated database may retain its original URLs. Require both explicit
    // local overrides to match the effective URLs before accepting that case.
    return (cdm_draft_local_url($stored[0]) && cdm_draft_local_url($stored[1]))
        || ($pinned_site === $site && $pinned_home === $home);
}

function cdm_draft_require_local() {
    global $wpdb;
    if (wp_get_environment_type() !== 'local' || is_multisite()
        || !preg_match('/\A(?:localhost|127\.0\.0\.1|\[::1\])(?::[0-9]+)?\z/', DB_HOST)
        || file_exists(WP_CONTENT_DIR . '/db.php')) {
        throw new RuntimeException('WordPress target not verified as local.');
    }
    $urls = $wpdb->get_col("SELECT option_value FROM {$wpdb->options} WHERE option_name IN ('home', 'siteurl')");
    if ($wpdb->last_error || !cdm_draft_verify_urls(
        get_option('siteurl'), get_option('home'), $urls,
        defined('WP_SITEURL') ? WP_SITEURL : null, defined('WP_HOME') ? WP_HOME : null
    )) {
        throw new RuntimeException('WordPress URLs not verified as local.');
    }
}

function cdm_draft_digest($value) {
    return hash('sha256', json_encode($value, JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR));
}

function cdm_draft_snapshot($lock = false) {
    global $wpdb;
    $rows = $wpdb->get_results(
        "SELECT ID, post_name, post_title, post_status, post_content
        FROM {$wpdb->posts} WHERE post_type = 'page' ORDER BY ID LIMIT 5001"
        . ($lock ? ' FOR UPDATE' : ''),
        ARRAY_A
    );
    if ($wpdb->last_error || count($rows) > 5000) {
        throw new RuntimeException('Local page inventory is unavailable or exceeds its limit.');
    }
    $mapped = $wpdb->get_results($wpdb->prepare(
        "SELECT m.post_id, m.meta_value FROM {$wpdb->postmeta} m
        JOIN {$wpdb->posts} p ON p.ID = m.post_id
        WHERE p.post_type = 'page' AND m.meta_key = %s LIMIT 5001",
        CDM_DRAFT_SOURCE
    ) . ($lock ? ' FOR UPDATE' : ''), ARRAY_A);
    if ($wpdb->last_error || count($mapped) > 5000) {
        throw new RuntimeException('Local editorial mapping is unavailable or exceeds its limit.');
    }
    $sources = array();
    $owners = array();
    foreach ($mapped as $row) {
        $id = (int) $row['post_id'];
        $source = $row['meta_value'];
        if (!preg_match('/\A[a-z0-9][a-z0-9._-]{0,79}\z/', $source)
            || isset($sources[$id]) || isset($owners[$source])) {
            throw new RuntimeException('Local editorial mapping is ambiguous.');
        }
        $sources[$id] = $source;
        $owners[$source] = true;
    }
    $pages = array();
    foreach ($rows as $row) {
        $id = (int) $row['ID'];
        // Sort keys as in the Python planner before computing the snapshot hash.
        $pages[] = array(
            'content_sha256' => hash('sha256', $row['post_content']),
            'id' => $id,
            'slug' => $row['post_name'],
            'source_id' => $sources[$id] ?? null,
            'status' => $row['post_status'],
            'title' => $row['post_title'],
        );
    }
    return $pages;
}

function cdm_draft_read_plan($path) {
    if (!is_file($path)) {
        throw new RuntimeException('Draft plan must be a regular file.');
    }
    $raw = @file_get_contents($path, false, null, 0, 1000001);
    if (!is_string($raw) || strlen($raw) > 1000000) {
        throw new RuntimeException('Draft plan is unavailable or exceeds its limit.');
    }
    $envelope = json_decode($raw, true, 16, JSON_THROW_ON_ERROR);
    $plan = $envelope['data'] ?? null;
    $proposal = $plan['proposal'] ?? null;
    if (($envelope['mode'] ?? null) !== 'offline' || !is_array($plan) || !is_array($proposal)
        || count($plan) !== 5
        || count($proposal) !== 7
        || !in_array($plan['action'] ?? null, array('create', 'update', 'unchanged'), true)
        || !array_key_exists('page_id', $plan)
        || ($plan['page_id'] !== null && (!is_int($plan['page_id']) || $plan['page_id'] < 1))
        || (($plan['action'] === 'create') !== ($plan['page_id'] === null))
        || ($proposal['status'] ?? null) !== 'draft'
        || !is_string($proposal['source_id'] ?? null)
        || !preg_match('/\A[a-z0-9][a-z0-9._-]{0,79}\z/', $proposal['source_id'])
        || !is_string($proposal['slug'] ?? null) || strlen($proposal['slug']) > 80
        || !preg_match('/\A[a-z0-9]+(?:-[a-z0-9]+)*\z/', $proposal['slug'])
        || !is_string($proposal['type'] ?? null) || strlen($proposal['type']) > 80
        || !preg_match('/\A[a-z0-9]+(?:-[a-z0-9]+)*\z/', $proposal['type'])
        || !is_string($proposal['title'] ?? null) || trim($proposal['title']) === ''
        || !preg_match('/\A[^\r\n\x00]{1,200}\z/u', $proposal['title'])
        || !is_string($proposal['content'] ?? null) || trim($proposal['content']) === ''
        || !is_string($plan['snapshot_sha256'] ?? null)
        || !preg_match('/\A[0-9a-f]{64}\z/', $plan['snapshot_sha256'])
        || ($proposal['content_sha256'] ?? null) !== hash('sha256', $proposal['content'])) {
        throw new RuntimeException('Invalid local draft plan.');
    }
    ksort($proposal);
    if (($plan['proposal_sha256'] ?? null) !== cdm_draft_digest($proposal)) {
        throw new RuntimeException('Draft proposal hash does not match.');
    }
    $plan['proposal'] = $proposal;
    return $plan;
}

function cdm_draft_fingerprint($page) {
    return cdm_draft_digest(array_intersect_key($page, array_flip(array('content_sha256', 'slug', 'title'))));
}

function cdm_draft_decide($pages, $plan, $fingerprint) {
    $proposal = $plan['proposal'];
    $match = null;
    foreach ($pages as $page) {
        if ($page['source_id'] === $proposal['source_id']) {
            $match = $page;
        } elseif (strtolower($page['slug']) === $proposal['slug']) {
            throw new RuntimeException('Draft slug belongs to another page.');
        }
    }
    $id = $match['id'] ?? null;
    if ($match !== null) {
        if ($match['status'] !== 'draft') {
            throw new RuntimeException('Mapped page is no longer a draft.');
        }
        $current = cdm_draft_fingerprint($match);
        if ($fingerprint($id) !== $current) {
            throw new RuntimeException('Mapped draft changed outside the editorial workflow.');
        }
        if ($current === cdm_draft_fingerprint($proposal)) {
            if ($plan['page_id'] !== null && $plan['page_id'] !== $id) {
                throw new RuntimeException('Draft page identity changed after planning.');
            }
            return array('unchanged', $id);
        }
    }
    $action = $id === null ? 'create' : 'update';
    if ($plan['snapshot_sha256'] !== cdm_draft_digest($pages)
        || $plan['page_id'] !== $id || $plan['action'] !== $action) {
        throw new RuntimeException('Local page inventory changed. Generate a new plan.');
    }
    return array($action, $id);
}

function cdm_draft_apply($plan) {
    global $wpdb;
    foreach (array($wpdb->posts, $wpdb->postmeta) as $table) {
        $engine = $wpdb->get_var($wpdb->prepare(
            'SELECT ENGINE FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s',
            $table
        ));
        if (strtolower((string) $engine) !== 'innodb') {
            throw new RuntimeException('WordPress page and mapping tables must support transactions.');
        }
    }
    if (!defined('DISABLE_WP_CRON') || !DISABLE_WP_CRON
        || !defined('WP_HTTP_BLOCK_EXTERNAL') || !WP_HTTP_BLOCK_EXTERNAL
        || wp_using_ext_object_cache()) {
        throw new RuntimeException('Local execution guards or cache requirements are unmet.');
    }
    add_filter('pre_http_request', static fn() => new WP_Error('cdm_local_draft_http_disabled'), PHP_INT_MAX);
    add_filter('pre_wp_mail', '__return_false', PHP_INT_MAX);

    $lock = 'cdm_draft_' . substr(hash('sha256', DB_NAME . ':' . $wpdb->posts), 0, 48);
    if ((string) $wpdb->get_var($wpdb->prepare('SELECT GET_LOCK(%s, 5)', $lock)) !== '1') {
        throw new RuntimeException('Local editorial lock unavailable.');
    }
    try {
        if ($wpdb->query('START TRANSACTION') === false) {
            throw new RuntimeException('Could not open the local draft transaction.');
        }
        $pages = cdm_draft_snapshot(true);
        [$action, $id] = cdm_draft_decide($pages, $plan, static function ($post_id) use ($wpdb) {
            $values = $wpdb->get_col($wpdb->prepare(
                "SELECT meta_value FROM {$wpdb->postmeta} WHERE post_id = %d AND meta_key = %s FOR UPDATE",
                $post_id, CDM_DRAFT_VERSION
            ));
            return !$wpdb->last_error && count($values) === 1 ? $values[0] : null;
        });
        $proposal = $plan['proposal'];
        if ($action !== 'unchanged') {
            $post = array(
                'post_type' => 'page',
                'post_status' => 'draft',
                'post_name' => $proposal['slug'],
                'post_title' => $proposal['title'],
                'post_content' => $proposal['content'],
            );
            $written = $id === null
                ? wp_insert_post(wp_slash($post), true, false)
                : wp_update_post(wp_slash(array('ID' => $id) + $post), true, false);
            if (is_wp_error($written) || !$written || ($id !== null && $written !== $id)) {
                throw new RuntimeException('WordPress did not save the requested draft.');
            }
            if ($id === null && !add_post_meta($written, CDM_DRAFT_SOURCE, $proposal['source_id'], true)) {
                throw new RuntimeException('Could not persist the local editorial mapping.');
            }
            $id = $written;
            $stored = $wpdb->get_row($wpdb->prepare(
                "SELECT post_type, post_status, post_name, post_title, post_content FROM {$wpdb->posts} WHERE ID = %d",
                $id
            ), ARRAY_A);
            if (!$stored || $stored['post_type'] !== 'page' || $stored['post_status'] !== 'draft'
                || $stored['post_name'] !== $proposal['slug'] || $stored['post_title'] !== $proposal['title']
                || hash('sha256', $stored['post_content']) !== $proposal['content_sha256']) {
                throw new RuntimeException('Stored draft differs from the plan.');
            }
            $version = cdm_draft_fingerprint($proposal);
            $audit = array(
                'action' => $action, 'operation_id' => wp_generate_uuid4(),
                'timestamp' => gmdate('c'), 'actor' => get_current_user_id(),
                'proposal_sha256' => $plan['proposal_sha256'], 'fingerprint' => $version,
            );
            $version_saved = update_post_meta($id, CDM_DRAFT_VERSION, $version);
            $audit_id = add_post_meta($id, CDM_DRAFT_AUDIT, $audit);
            if (!$version_saved || !is_int($audit_id)) {
                throw new RuntimeException('Could not persist the fingerprint or audit.');
            }
            $metadata = $wpdb->get_results($wpdb->prepare(
                "SELECT meta_id, meta_key, meta_value FROM {$wpdb->postmeta}
                WHERE post_id = %d AND (meta_key IN (%s, %s) OR meta_id = %d)",
                $id, CDM_DRAFT_SOURCE, CDM_DRAFT_VERSION, $audit_id
            ), ARRAY_A);
            $expected = array(
                CDM_DRAFT_SOURCE => $proposal['source_id'],
                CDM_DRAFT_VERSION => $version,
                CDM_DRAFT_AUDIT => maybe_serialize($audit),
            );
            if ($wpdb->last_error || count($metadata) !== count($expected)
                || array_column($metadata, 'meta_value', 'meta_key') != $expected) {
                throw new RuntimeException('Stored mapping or audit could not be verified.');
            }
        }
        if ($wpdb->query('COMMIT') === false) {
            throw new RuntimeException('Commit result uncertain. Reconcile local state before retrying.');
        }
        return array('action' => $action, 'page_id' => $id, 'content_sha256' => $proposal['content_sha256']);
    } finally {
        $wpdb->query('ROLLBACK');
        $wpdb->get_var($wpdb->prepare('SELECT RELEASE_LOCK(%s)', $lock));
    }
}

if (defined('CDM_DRAFT_TEST')) {
    return;
}

try {
    global $wpdb;
    $wpdb->suppress_errors();
    cdm_draft_require_local();
    if ($args === array('snapshot')) {
        $result = array('pages' => cdm_draft_snapshot());
    } elseif (count($args) === 2 && $args[0] === 'apply') {
        $result = cdm_draft_apply(cdm_draft_read_plan($args[1]));
    } else {
        throw new RuntimeException('Use snapshot or apply PLAN via WP-CLI.');
    }
    WP_CLI::line(json_encode($result, JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR));
} catch (RuntimeException $error) {
    WP_CLI::error($error->getMessage());
} catch (Throwable $error) {
    WP_CLI::error('Invalid draft plan or unexpected local draft error.');
}
