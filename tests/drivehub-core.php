<?php
// Offline core integration. Never loads wp-config.php or wp-load.php.
$root = $argv[1] ?? '';
if ( ! is_file( $root . '/wp-includes/rest-api.php' ) ) {
    fwrite( STDERR, "Pass the WordPress core directory.\n" );
    exit( 2 );
}
define( 'ABSPATH', rtrim( $root, '/\\' ) . DIRECTORY_SEPARATOR );
define( 'WPINC', 'wp-includes' );
define( 'WP_DEBUG', false );
define( 'WP_ENVIRONMENT_TYPE', $argv[2] ?? 'production' );
define( 'DRIVEHUB_VERSION', '1.11.10' );
define( 'CDM_DH_ENABLED', true );
define( 'CDM_DH_HOME', 'https://example.test/sub' );
define( 'CDM_DH_PAGE_ID', 42 );
define( 'CDM_DH_ASSET_DIR', getenv( 'CDM_DH_ASSETS' ) ?: __DIR__ . '/fixtures/drivehub' );
define( 'CDM_DH_ASSET_URL', 'https://example.test/sub/assets' );
define( 'CDM_DH_ASSET_HASHES', array(
    'admin.js' => hash_file( 'sha256', CDM_DH_ASSET_DIR . '/admin.js' ),
    'frontend.js' => getenv( 'CDM_DH_BAD_HASH' ) ? str_repeat( '0', 64 ) : hash_file( 'sha256', CDM_DH_ASSET_DIR . '/frontend.js' ),
) );
$_SERVER['HTTPS'] = 'on';
foreach ( array( 'plugin.php', 'load.php', 'functions.php', 'formatting.php',
    'http.php', 'link-template.php', 'rest-api.php' ) as $file ) {
    require_once ABSPATH . WPINC . '/' . $file;
}
// Return fixture values for every option to prevent database access.
add_filter( 'pre_option', function ( $value, $name ) {
    if ( $name === 'home' ) { return 'https://example.test/sub'; }
    if ( $name === 'permalink_structure' ) { return '/%postname%/'; }
    return '';
}, 10, 2 );
$wp_rewrite = new class {
    public function using_index_permalinks() { return false; }
};
function is_page( $id ) { return $id === 42; }
function get_post_status( $id ) { return 'private'; }
function verify_core( $condition ) {
    if ( ! $condition ) { throw new RuntimeException( 'Core contract failed' ); }
}
require getenv( 'CDM_DH_MU' ) ?: __DIR__ . '/../wp-content/mu-plugins/cdm-drivehub-rest.php';
do_action( 'wp' );
$url = rest_url( 'drivehub/v1/files?search=a%2Bb' );
if ( WP_ENVIRONMENT_TYPE === 'staging' && ! getenv( 'CDM_DH_BAD_HASH' ) ) {
    parse_str( parse_url( $url, PHP_URL_QUERY ), $query );
    verify_core( $query['rest_route'] === '/drivehub/v1/files' );
    verify_core( $query['search'] === 'a+b' );
    // The distributed XHR client appends a path to the localized base.
    $xhr = rest_url( 'drivehub/v1' ) . '/files/upload';
    parse_str( parse_url( $xhr, PHP_URL_QUERY ), $query );
    verify_core( $query['rest_route'] === '/drivehub/v1/files/upload' );
    verify_core( strpos( apply_filters( 'script_loader_src', 'original.js', 'drivehub-frontend' ), '/assets/frontend.js' ) !== false );
    verify_core( apply_filters( 'script_loader_src', 'original.js', 'other-script' ) === 'original.js' );
} else {
    verify_core( strpos( $url, '/wp-json/drivehub/v1/files' ) !== false );
}
verify_core( strpos( rest_url( 'wp/v2/pages' ), '/wp-json/wp/v2/pages' ) !== false );
echo "WordPress core hook contract passed.\n";
