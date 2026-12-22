<?php
// Standalone WordPress stubs. Run each environment in a separate process.
$environment = $argv[1] ?? 'production';
define( 'ABSPATH', __DIR__ );
define( 'WP_ENVIRONMENT_TYPE', $environment );
define( 'DRIVEHUB_VERSION', '1.11.10' );
define( 'CDM_DH_ENABLED', true );
$home = $environment === 'local' && ( $argv[2] ?? '' ) !== 'remote' ? 'http://localhost/sub' : 'https://example.test/sub';
define( 'CDM_DH_HOME', $home );
if ( ( $argv[2] ?? '' ) === 'public' ) { define( 'CDM_DH_PUBLIC_PAGES', true ); }
if ( ( $argv[2] ?? '' ) === 'public' || ( $argv[2] ?? '' ) === 'production' ) { define( 'CDM_DH_PRODUCTION_ENABLED', true ); }
define( 'CDM_DH_PAGE_ID', 42 );
if ( isset( $argv[2] ) && in_array( $argv[2], array( 'invalid', 'multiple' ), true ) ) {
    define( 'CDM_DH_PAGE_IDS', $argv[2] === 'invalid' ? array( 42, 42 ) : array( 42, 43 ) );
}
if ( ( $argv[2] ?? '' ) === 'public' ) { define( 'CDM_DH_PAGE_IDS', array( 42, 44 ) ); }
define( 'CDM_DH_ASSET_DIR', __DIR__ . '/fixtures/drivehub' );
define( 'CDM_DH_ASSET_URL', $home . '/assets' );
define( 'CDM_DH_ASSET_HASHES', array(
    'admin.js' => hash_file( 'sha256', CDM_DH_ASSET_DIR . '/admin.js' ),
    'frontend.js' => hash_file( 'sha256', CDM_DH_ASSET_DIR . '/frontend.js' ),
) );
function home_url( $path ) { return $GLOBALS['home'] . '/'; }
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
if ( ( $environment === 'staging' && ( $argv[2] ?? '' ) !== 'invalid' )
    || ( $environment === 'local' && ( $argv[2] ?? '' ) !== 'remote' )
    || ( $environment === 'production' && defined( 'CDM_DH_PRODUCTION_ENABLED' ) ) ) {
    verify( $actual === $home . '/?rest_route=%2Fdrivehub%2Fv1%2Ffiles&search=a%2Bb' );
    verify( cdm_dh_rest_url( $original, 'wp/v2/pages' ) === $original );
    $test_page = 43;
    verify( cdm_dh_context() === ( ( $argv[2] ?? '' ) === 'multiple' ) );
    $test_page = 44;
    verify( cdm_dh_context() === ( defined( 'CDM_DH_PUBLIC_PAGES' ) && $environment !== 'staging' ) );
    $test_page = 45;
    verify( ! cdm_dh_context() );
} else {
    verify( $actual === $original );
    verify( cdm_dh_script_src( 'original.js', 'drivehub-frontend' ) === 'original.js' );
}
