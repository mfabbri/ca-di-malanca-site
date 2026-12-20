<?php
// Standalone WordPress stubs. Run with staging and production as separate processes.
$environment = $argv[1] ?? 'production';
define( 'ABSPATH', __DIR__ );
define( 'WP_ENVIRONMENT_TYPE', $environment );
define( 'DRIVEHUB_VERSION', '1.11.10' );
define( 'CDM_DH_ENABLED', true );
define( 'CDM_DH_HOME', 'https://example.test/sub' );
define( 'CDM_DH_PAGE_ID', 42 );
if ( isset( $argv[2] ) ) {
    define( 'CDM_DH_PAGE_IDS', $argv[2] === 'invalid' ? array( 42, 42 ) : array( 42, 43 ) );
}
define( 'CDM_DH_ASSET_DIR', __DIR__ . '/fixtures/drivehub' );
define( 'CDM_DH_ASSET_URL', 'https://example.test/sub/assets' );
define( 'CDM_DH_ASSET_HASHES', array(
    'admin.js' => hash_file( 'sha256', CDM_DH_ASSET_DIR . '/admin.js' ),
    'frontend.js' => hash_file( 'sha256', CDM_DH_ASSET_DIR . '/frontend.js' ),
) );
function home_url( $path ) { return 'https://example.test/sub/'; }
function wp_parse_url( $url ) { return parse_url( $url ); }
function add_filter( ...$args ) {}
function add_action( ...$args ) {}
function is_admin() { return false; }
function did_action( $name ) { return true; }
function is_page() { return true; }
function get_queried_object_id() { return $GLOBALS['test_page']; }
function get_post_status( $id ) { return $id === 44 ? 'publish' : 'private'; }
function add_query_arg( $key, $value, $url ) { return $url . '?' . $key . '=' . $value; }
function verify( $condition ) {
    if ( ! $condition ) { throw new RuntimeException( 'Contract failed' ); }
}
require __DIR__ . '/../wp-content/mu-plugins/cdm-drivehub-rest.php';
$original = 'https://example.test/sub/wp-json/drivehub/v1/files';
$test_page = 42;
$actual = cdm_dh_rest_url( $original, 'drivehub/v1/files?search=a%2Bb' );
if ( $environment === 'staging' && ( $argv[2] ?? '' ) !== 'invalid' ) {
    verify( $actual === 'https://example.test/sub/?rest_route=%2Fdrivehub%2Fv1%2Ffiles&search=a%2Bb' );
    verify( cdm_dh_rest_url( $original, 'wp/v2/pages' ) === $original );
    $test_page = 43;
    verify( cdm_dh_context() === isset( $argv[2] ) );
    $test_page = 44;
    verify( ! cdm_dh_context() );
    $test_page = 45;
    verify( ! cdm_dh_context() );
} else {
    verify( $actual === $original );
    verify( cdm_dh_script_src( 'original.js', 'drivehub-frontend' ) === 'original.js' );
}
