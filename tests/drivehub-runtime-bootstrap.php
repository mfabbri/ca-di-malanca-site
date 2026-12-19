<?php
// WP-CLI only. Block outbound WordPress HTTP and cron during the local test.
if ( ! defined( 'WP_CLI' ) || ! WP_CLI ) { exit; }
// A process-only simulation. The site's configuration is never edited.
if ( getenv( 'CDM_DH_RUNTIME_STAGE' ) === '1' && ! defined( 'WP_ENVIRONMENT_TYPE' ) ) {
    define( 'WP_ENVIRONMENT_TYPE', 'staging' );
    $_SERVER['HTTPS'] = 'on';
}
WP_CLI::add_hook( 'after_wp_config_load', function () {
    if ( ! defined( 'DISABLE_WP_CRON' ) ) { define( 'DISABLE_WP_CRON', true ); }
    if ( ! defined( 'WP_HTTP_BLOCK_EXTERNAL' ) ) { define( 'WP_HTTP_BLOCK_EXTERNAL', true ); }
    require_once ABSPATH . 'wp-includes/plugin.php';
    add_filter( 'pre_http_request', function () {
        return new WP_Error( 'cdm_test_offline', 'External HTTP disabled for local test.' );
    }, PHP_INT_MAX );
    add_filter( 'flush_rewrite_rules_hard', '__return_false', PHP_INT_MAX );
    if ( getenv( 'CDM_DH_RUNTIME_STAGE' ) === '1' ) {
        if ( defined( 'WP_ENVIRONMENT_TYPE' ) && WP_ENVIRONMENT_TYPE !== 'staging' ) {
            WP_CLI::error( 'Environment constant prevents staging simulation.' );
        }
        if ( ! defined( 'WP_ENVIRONMENT_TYPE' ) ) { define( 'WP_ENVIRONMENT_TYPE', 'staging' ); }
        $assets = ABSPATH . 'wp-content/cdm-drivehub-test-assets';
        define( 'CDM_DH_ENABLED', true );
        define( 'CDM_DH_HOME', 'https://localhost/ca-di-malanca' );
        define( 'CDM_DH_PAGE_ID', 2147483000 );
        define( 'CDM_DH_ASSET_DIR', $assets );
        define( 'CDM_DH_ASSET_URL', 'https://localhost/ca-di-malanca/wp-content/cdm-drivehub-test-assets' );
        define( 'CDM_DH_ASSET_HASHES', array(
            'admin.js' => hash_file( 'sha256', $assets . '/admin.js' ),
            'frontend.js' => hash_file( 'sha256', $assets . '/frontend.js' ),
        ) );
        add_filter( 'pre_option_home', function () { return 'https://localhost/ca-di-malanca'; } );
    }
} );
