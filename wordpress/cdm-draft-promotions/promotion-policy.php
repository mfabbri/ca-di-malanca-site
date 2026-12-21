<?php
// Site policy is provisioned privately by the operator. Missing evidence denies.
function cdm_promotion_policy(): array {
    if (!defined('CDM_PROMOTION_POLICY_FILE') || !is_string(CDM_PROMOTION_POLICY_FILE)) {
        throw new RuntimeException('Private policy required.');
    }
    $path = realpath(CDM_PROMOTION_POLICY_FILE);
    $root = realpath(ABSPATH);
    $content = defined('WP_CONTENT_DIR') ? realpath(WP_CONTENT_DIR) : false;
    if (!$path || !$root || !is_file($path) || !is_readable($path)
        || str_starts_with($path, $root . DIRECTORY_SEPARATOR)
        || ($content && str_starts_with($path, $content . DIRECTORY_SEPARATOR))
        || filesize($path) > 1000000) {
        throw new RuntimeException('Private policy unavailable.');
    }
    $data = json_decode(file_get_contents($path), true, 512, JSON_THROW_ON_ERROR);
    if (!is_array($data) || ($data['target'] ?? null) !== untrailingslashit((string) get_option('siteurl'))) {
        throw new RuntimeException('Policy target mismatch.');
    }
    return $data;
}

function cdm_promotion_policy_authorizes(array $policy, array $p, int $actor, int $now): bool {
    $approval = $policy['approvals'][$p['source_id']] ?? null;
    if (!is_array($approval) || ($approval['actor'] ?? null) !== $actor
        || !is_int($approval['expires'] ?? null) || $approval['expires'] <= $now) {
        return false;
    }
    $expected = array('target' => $p['target'], 'source_id' => $p['source_id'], 'slug' => $p['slug'],
                      'title' => $p['title'], 'parent' => $p['parent'],
                      'featured_media' => $p['featured_media'] ?? 0,
                      'content_sha256' => hash('sha256', $p['content']),
                      'snapshot_sha256' => $p['expected_snapshot_sha256']);
    foreach ($expected as $key => $value) {
        if (!array_key_exists($key, $approval) || $approval[$key] !== $value) {
            return false;
        }
    }
    return true;
}

function cdm_promotion_canonical($value): string {
    $sort = static function ($item) use (&$sort) {
        if (!is_array($item)) {
            return $item;
        }
        if (array_keys($item) !== range(0, count($item) - 1) && count($item) > 0) {
            ksort($item, SORT_STRING);
        }
        return array_map($sort, $item);
    };
    return json_encode($sort($value), JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR);
}

function cdm_promotion_inventory(array $policy): array {
    global $wpdb;
    $sources = $policy['sources'] ?? null;
    $media = $policy['media'] ?? null;
    if (!is_array($sources) || !is_array($media) || count($sources) > 5000 || count($media) > 5000) {
        throw new RuntimeException('Inventory policy invalid.');
    }
    $by_id = array();
    $source_ids = array();
    foreach ($sources as $row) {
        if (!is_array($row) || !is_int($row['id'] ?? null) || $row['id'] < 1
            || !is_string($row['source_id'] ?? null)
            || !preg_match('/^[a-z0-9][a-z0-9._-]{0,79}$/D', $row['source_id'])
            || isset($by_id[$row['id']]) || isset($source_ids[$row['source_id']])) {
            throw new RuntimeException('Page mapping invalid.');
        }
        $by_id[$row['id']] = $row['source_id'];
        $source_ids[$row['source_id']] = true;
    }
    $records = $wpdb->get_results(
        "SELECT ID, post_name, post_status FROM {$wpdb->posts} WHERE post_type = 'page'
         AND post_status NOT IN ('trash', 'auto-draft') ORDER BY ID ASC LIMIT 5001", ARRAY_A
    );
    if ($wpdb->last_error || !is_array($records) || count($records) > 5000) {
        throw new RuntimeException('Page inventory unavailable.');
    }
    $pages = array();
    $slugs = array();
    foreach ($records as $row) {
        $id = (int) $row['ID'];
        $slug = $row['post_name'];
        if ($id < 1 || !preg_match('/^[a-z0-9]+(?:-[a-z0-9]+)*$/D', $slug)
            || isset($slugs[$slug]) || !in_array($row['post_status'], array('draft', 'publish', 'private', 'pending'), true)) {
            throw new RuntimeException('Page inventory ambiguous.');
        }
        $slugs[$slug] = true;
        $pages[] = array('source_id' => $by_id[$id] ?? null, 'id' => $id,
                         'slug' => $slug, 'status' => $row['post_status']);
        unset($by_id[$id]);
    }
    if ($by_id) {
        throw new RuntimeException('Page mapping incomplete.');
    }
    $observed = array();
    $ids = array();
    $media_sources = array();
    $uploads = wp_get_upload_dir();
    $base = realpath($uploads['basedir']);
    foreach ($media as $row) {
        if (!is_array($row) || !is_int($row['id'] ?? null) || $row['id'] < 1
            || !is_string($row['source_id'] ?? null) || !preg_match('/^[a-z0-9][a-z0-9._-]{0,79}$/D', $row['source_id'])
            || !is_string($row['sha256'] ?? null) || !preg_match('/^[0-9a-f]{64}$/D', $row['sha256'])
            || isset($ids[$row['id']]) || isset($media_sources[$row['source_id']])) {
            throw new RuntimeException('Media mapping invalid.');
        }
        $file = realpath((string) get_attached_file($row['id']));
        $url = wp_get_attachment_url($row['id']);
        if (!$base || !$file || !str_starts_with($file, $base . DIRECTORY_SEPARATOR) || !is_file($file)
            || get_post_type($row['id']) !== 'attachment' || $url !== ($row['url'] ?? null)
            || !is_string($url) || !str_starts_with($url, $policy['target'] . '/')
            || hash_file('sha256', $file) !== $row['sha256']) {
            throw new RuntimeException('Media bytes or identity changed.');
        }
        $ids[$row['id']] = true;
        $media_sources[$row['source_id']] = true;
        $observed[] = array('source_id' => $row['source_id'], 'id' => $row['id'],
                            'sha256' => $row['sha256'], 'url' => $url);
    }
    usort($observed, static fn($a, $b) => $a['id'] <=> $b['id']);
    $result = array('target' => $policy['target'], 'pages' => $pages, 'media' => $observed);
    if (isset($policy['drivehub'])) {
        // The integration must independently verify current bytes, access and recovery.
        $modules = apply_filters('cdm_promotion_drivehub_snapshot', null, $policy['drivehub']);
        if (!is_array($modules) || cdm_promotion_canonical($modules) !== cdm_promotion_canonical($policy['drivehub'])) {
            throw new RuntimeException('DriveHub evidence unavailable.');
        }
        usort($modules, static fn($a, $b) => strcmp($a['source_id'], $b['source_id']));
        $result['drivehub'] = $modules;
    }
    return $result;
}
