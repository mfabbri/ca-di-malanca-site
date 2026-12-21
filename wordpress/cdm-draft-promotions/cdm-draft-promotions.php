<?php
/**
 * Plugin Name: CDM Draft Promotions
 * Description: Conditional draft promotion endpoint. Requires site-specific guards.
 * Version: 0.1.0
 * Requires PHP: 8.0
 */
if (!defined('ABSPATH')) {
    exit;
}
require_once __DIR__ . '/promotion-core.php';
require_once __DIR__ . '/promotion-policy.php';
require_once __DIR__ . '/writer-guard.php';

final class CDM_WP_Promotion_Store implements CDM_Promotion_Store {
    private $guard;

    public function __construct(CDM_Promotion_Writer_Guard $guard) {
        $this->guard = $guard;
    }

    public function exclusive(callable $work) {
        global $wpdb;
        // The site guard must exclude all relevant writers and verify hook safety.
        return $this->guard->run(function () use ($wpdb, $work) {
            foreach (array($wpdb->posts, $wpdb->postmeta, $wpdb->options) as $table) {
                $engine = $wpdb->get_var($wpdb->prepare(
                    'SELECT ENGINE FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s',
                    $table
                ));
                if (strtolower((string) $engine) !== 'innodb') {
                    throw new RuntimeException('Transactional tables required.');
                }
            }
            if (wp_using_ext_object_cache()) {
                throw new RuntimeException('Transactional cache isolation required.');
            }
            $lock = 'cdm_promo_' . substr(hash('sha256', DB_NAME . ':' . $wpdb->posts), 0, 48);
            if ((string) $wpdb->get_var($wpdb->prepare('SELECT GET_LOCK(%s, 5)', $lock)) !== '1') {
                throw new RuntimeException('Promotion lock unavailable.');
            }
            $started = false;
            try {
                if ($wpdb->query('START TRANSACTION') === false) {
                    throw new RuntimeException('Transaction unavailable.');
                }
                $started = true;
                $result = $work();
                $this->guard->assert_held();
                if ($wpdb->query('COMMIT') === false) {
                    throw new RuntimeException('Commit uncertain.');
                }
                $started = false;
                return $result;
            } finally {
                if ($started) {
                    $wpdb->query('ROLLBACK');
                }
                $wpdb->get_var($wpdb->prepare('SELECT RELEASE_LOCK(%s)', $lock));
            }
        });
    }

    public function receipt(string $operation): ?array {
        global $wpdb;
        $value = $wpdb->get_var($wpdb->prepare(
            "SELECT option_value FROM {$wpdb->options} WHERE option_name = %s",
            'cdm_promo_' . $operation
        ));
        if ($wpdb->last_error) {
            throw new RuntimeException('Receipt unavailable.');
        }
        if ($value === null) {
            return null;
        }
        $decoded = json_decode($value, true, 512, JSON_THROW_ON_ERROR);
        if (!is_array($decoded) || ($decoded['operation'] ?? null) !== $operation) {
            throw new RuntimeException('Receipt invalid.');
        }
        return $decoded;
    }

    public function authorized(array $payload, int $actor): bool {
        return $actor === get_current_user_id()
            && $payload['target'] === untrailingslashit((string) get_option('siteurl'))
            && cdm_promotion_policy_authorizes(cdm_promotion_policy(), $payload, $actor, time());
    }

    public function snapshot(array $payload): ?string {
        // Must independently reconstruct the client inventory inside the guard.
        return hash('sha256', cdm_promotion_canonical(cdm_promotion_inventory(cdm_promotion_policy())));
    }

    public function conflicts(array $payload): bool {
        global $wpdb;
        $slug = $wpdb->get_var($wpdb->prepare(
            "SELECT ID FROM {$wpdb->posts} WHERE post_type = 'page' AND post_name = %s
             AND post_status NOT IN ('trash', 'auto-draft') LIMIT 1", $payload['slug']
        ));
        if ($wpdb->last_error) {
            throw new RuntimeException('Page inventory unavailable.');
        }
        $source = $wpdb->get_var($wpdb->prepare(
            "SELECT post_id FROM {$wpdb->postmeta} WHERE meta_key = %s AND meta_value = %s LIMIT 1",
            '_cdm_promotion_source', $payload['source_id']
        ));
        if ($wpdb->last_error) {
            throw new RuntimeException('Source mapping unavailable.');
        }
        if ($payload['parent'] && (get_post_status($payload['parent']) !== 'publish'
            || get_post_type($payload['parent']) !== 'page')) {
            return true;
        }
        return $slug !== null || $source !== null;
    }

    public function create(array $payload): int {
        global $wpdb;
        $post = array('post_type' => 'page', 'post_status' => 'draft',
                      'post_name' => $payload['slug'], 'post_title' => $payload['title'],
                      'post_content' => $payload['content'], 'post_parent' => $payload['parent']);
        $id = wp_insert_post(wp_slash($post), true, false);
        if (is_wp_error($id) || !is_int($id) || $id < 1
            || !add_post_meta($id, '_cdm_promotion_source', $payload['source_id'], true)) {
            throw new RuntimeException('Draft creation failed.');
        }
        if (!empty($payload['featured_media'])) {
            if (!wp_get_attachment_image($payload['featured_media'], 'thumbnail')
                || !update_post_meta($id, '_thumbnail_id', $payload['featured_media'])) {
                throw new RuntimeException('Featured media unavailable.');
            }
        }
        $stored = $wpdb->get_row($wpdb->prepare(
            "SELECT post_type, post_status, post_name, post_title, post_content, post_parent
             FROM {$wpdb->posts} WHERE ID = %d", $id
        ), ARRAY_A);
        if (!$stored || $stored['post_type'] !== 'page' || $stored['post_status'] !== 'draft'
            || $stored['post_name'] !== $payload['slug'] || $stored['post_title'] !== $payload['title']
            || $stored['post_content'] !== $payload['content'] || (int) $stored['post_parent'] !== $payload['parent']) {
            throw new RuntimeException('Stored draft differs.');
        }
        $mapping = $wpdb->get_col($wpdb->prepare(
            "SELECT meta_value FROM {$wpdb->postmeta} WHERE post_id = %d AND meta_key = %s",
            $id, '_cdm_promotion_source'
        ));
        if ($wpdb->last_error || $mapping !== array($payload['source_id'])) {
            throw new RuntimeException('Stored mapping differs.');
        }
        if (!empty($payload['featured_media'])) {
            $thumbnail = $wpdb->get_col($wpdb->prepare(
                "SELECT meta_value FROM {$wpdb->postmeta} WHERE post_id = %d AND meta_key = %s",
                $id, '_thumbnail_id'
            ));
            if ($wpdb->last_error || $thumbnail !== array((string) $payload['featured_media'])) {
                throw new RuntimeException('Stored featured media differs.');
            }
        }
        return $id;
    }

    public function save_receipt(string $operation, array $receipt): void {
        global $wpdb;
        $value = json_encode($receipt, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR);
        if ($wpdb->insert($wpdb->options, array('option_name' => 'cdm_promo_' . $operation,
            'option_value' => $value, 'autoload' => 'no'), array('%s', '%s', '%s')) !== 1) {
            throw new RuntimeException('Receipt persistence failed.');
        }
    }
}

function cdm_promotion_permission(): bool {
    return is_ssl() && function_exists('rest_get_authenticated_app_password')
        && (bool) rest_get_authenticated_app_password()
        && current_user_can('edit_pages') && current_user_can('cdm_promote_drafts');
}

function cdm_promotion_store(): CDM_WP_Promotion_Store {
    global $wpdb;
    $attest = apply_filters('cdm_promotion_writer_attestation', null);
    if (!is_callable($attest)) {
        throw new RuntimeException('Verified writer coverage required.');
    }
    $lock = new CDM_Promotion_Mysql_Lock($wpdb, DB_NAME, $wpdb->posts);
    $target = untrailingslashit((string) get_option('siteurl'));
    $guard = new CDM_Promotion_Writer_Guard($target, $attest,
        array($lock, 'acquire'), array($lock, 'owns'), array($lock, 'release')
    );
    return new CDM_WP_Promotion_Store($guard);
}

function cdm_promotion_post(WP_REST_Request $request) {
    try {
        $payload = $request->get_json_params();
        if (!is_array($payload)) {
            throw new InvalidArgumentException('Invalid payload.');
        }
        return rest_ensure_response(cdm_promotion_run($payload, get_current_user_id(), cdm_promotion_store()));
    } catch (Throwable $e) {
        return new WP_Error('cdm_promotion_blocked', 'Draft promotion blocked or uncertain.', array('status' => 409));
    }
}

function cdm_promotion_get(WP_REST_Request $request) {
    try {
        $receipt = cdm_promotion_store()->receipt($request['operation']);
        if (!$receipt || ($receipt['actor'] ?? null) !== get_current_user_id()) {
            return new WP_Error('cdm_promotion_unknown', 'Operation unavailable.', array('status' => 404));
        }
        return rest_ensure_response(cdm_promotion_public_receipt($receipt));
    } catch (Throwable $e) {
        return new WP_Error('cdm_promotion_unknown', 'Operation unavailable.', array('status' => 409));
    }
}

add_action('rest_api_init', static function () {
    register_rest_route('camalanca/v1', '/draft-promotions', array(
        'methods' => 'POST', 'callback' => 'cdm_promotion_post', 'permission_callback' => 'cdm_promotion_permission'
    ));
    register_rest_route('camalanca/v1', '/draft-promotions/(?P<operation>[0-9a-f]{32})', array(
        'methods' => 'GET', 'callback' => 'cdm_promotion_get', 'permission_callback' => 'cdm_promotion_permission'
    ));
});
