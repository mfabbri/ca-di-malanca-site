<?php
if ( ! defined( 'WP_CLI' ) || ! WP_CLI ) { exit; }
function cdm_runtime_assert( $value, $label ) {
    if ( ! $value ) { throw new RuntimeException( $label ); }
    WP_CLI::log( 'PASS ' . $label );
}
cdm_runtime_assert( defined( 'DRIVEHUB_VERSION' ) && DRIVEHUB_VERSION === '1.11.10', 'DriveHub loaded' );
$users = get_users( array( 'role' => 'administrator', 'number' => 1, 'fields' => 'ID' ) );
cdm_runtime_assert( ! empty( $users ), 'Existing local administrator' );
wp_set_current_user( (int) $users[0] );
$server = rest_get_server();
$routes = $server->get_routes();
cdm_runtime_assert( isset( $routes['/drivehub/v1/accounts'] ), 'Accounts route registered' );
$response = rest_do_request( new WP_REST_Request( 'GET', '/drivehub/v1/accounts' ) );
cdm_runtime_assert( $response->get_status() === 200, 'Authenticated accounts dispatch' );
wp_set_current_user( 0 );
$denied = rest_do_request( new WP_REST_Request( 'GET', '/drivehub/v1/accounts' ) );
cdm_runtime_assert( in_array( $denied->get_status(), array( 401, 403 ), true ), 'Anonymous access denied' );
wp_set_current_user( (int) $users[0] );
if ( getenv( 'CDM_DH_RUNTIME_STAGE' ) === '1' ) {
    if ( getenv( 'CDM_DH_RUNTIME_CONTEXT' ) === 'admin' ) {
        if ( ! defined( 'WP_ADMIN' ) ) { define( 'WP_ADMIN', true ); }
        $_GET['page'] = 'drivehub';
        wp_register_script( 'drivehub-admin', false, array( 'wp-api-fetch' ) );
        wp_enqueue_script( 'drivehub-admin' );
        cdm_dh_admin_adapter();
        $inline = wp_scripts()->get_data( 'drivehub-admin', 'before' );
        cdm_runtime_assert( is_array( $inline ) && strpos( implode( '', $inline ), 'apiFetch.use' ) !== false, 'Admin middleware attached' );
    } else {
        global $wp_query, $wp_actions;
        $id = CDM_DH_PAGE_ID;
        $post = new WP_Post( (object) array( 'ID' => $id, 'post_status' => 'private', 'post_type' => 'page' ) );
        wp_cache_set( $id, $post, 'posts' );
        $wp_query = new WP_Query();
        $wp_query->is_page = true;
        $wp_query->is_singular = true;
        $wp_query->queried_object = $post;
        $wp_query->queried_object_id = $id;
        $wp_actions['wp'] = 1;
    }
    cdm_runtime_assert( cdm_dh_context(), 'Staging context matched' );
    $url = rest_url( 'drivehub/v1/files?search=a%2Bb' );
    parse_str( parse_url( $url, PHP_URL_QUERY ), $query );
    cdm_runtime_assert( ( $query['rest_route'] ?? '' ) === '/drivehub/v1/files' && ( $query['search'] ?? '' ) === 'a+b', 'REST route and query preserved' );
    cdm_runtime_assert( strpos( rest_url( 'wp/v2/pages' ), 'rest_route' ) === false, 'Other REST routes unchanged' );
    $src = apply_filters( 'script_loader_src', 'original.js', 'drivehub-frontend' );
    cdm_runtime_assert( strpos( $src, '/cdm-drivehub-test-assets/frontend.js' ) !== false, 'Verified frontend asset selected' );
} else {
    cdm_runtime_assert( ! cdm_dh_enabled(), 'Adapter inactive in normal local runtime' );
}
