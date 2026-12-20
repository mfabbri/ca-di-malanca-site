<?php
/** Plugin Name: CDM DriveHub REST staging adapter */
defined( 'ABSPATH' ) || exit;

// Configuration is supplied outside the repository. All gates fail closed.
function cdm_dh_enabled() {
	return defined( 'WP_ENVIRONMENT_TYPE' ) && WP_ENVIRONMENT_TYPE === 'staging'
		&& defined( 'CDM_DH_ENABLED' ) && CDM_DH_ENABLED === true
		&& defined( 'CDM_DH_HOME' ) && is_string( CDM_DH_HOME )
		&& strpos( CDM_DH_HOME, 'https://' ) === 0
		&& rtrim( home_url( '/' ), '/' ) === rtrim( CDM_DH_HOME, '/' )
		&& defined( 'DRIVEHUB_VERSION' ) && DRIVEHUB_VERSION === '1.11.10'
		&& cdm_dh_assets_valid();
}

function cdm_dh_assets_valid() {
	static $valid = null;
	if ( $valid !== null ) {
		return $valid;
	}
	$valid = false;
	if ( ! defined( 'CDM_DH_ASSET_DIR' ) || ! defined( 'CDM_DH_ASSET_URL' )
		|| ! defined( 'CDM_DH_ASSET_HASHES' ) || ! is_array( CDM_DH_ASSET_HASHES ) ) {
		return false;
	}
	$base = wp_parse_url( home_url( '/' ) );
	$asset = wp_parse_url( CDM_DH_ASSET_URL );
	if ( ! is_array( $base ) || ! is_array( $asset ) || ! isset( $asset['scheme'], $asset['host'] )
		|| strtolower( $asset['scheme'] ) !== strtolower( $base['scheme'] )
		|| strtolower( $asset['host'] ) !== strtolower( $base['host'] )
		|| ( $asset['port'] ?? null ) !== ( $base['port'] ?? null )
		|| isset( $asset['query'] ) || isset( $asset['fragment'] ) || isset( $asset['user'] ) ) {
		return false;
	}
	foreach ( array( 'admin.js', 'frontend.js' ) as $name ) {
		$file = rtrim( CDM_DH_ASSET_DIR, '/\\' ) . DIRECTORY_SEPARATOR . $name;
		if ( empty( CDM_DH_ASSET_HASHES[ $name ] ) || ! is_file( $file )
			|| ! hash_equals( CDM_DH_ASSET_HASHES[ $name ], hash_file( 'sha256', $file ) ) ) {
			return false;
		}
	}
	$valid = true;
	return true;
}

function cdm_dh_page_ids() {
	if ( defined( 'CDM_DH_PAGE_IDS' ) ) {
		if ( ! is_array( CDM_DH_PAGE_IDS ) || ! CDM_DH_PAGE_IDS ) {
			return array();
		}
		$ids = CDM_DH_PAGE_IDS;
	} else {
		$ids = defined( 'CDM_DH_PAGE_ID' ) ? array( CDM_DH_PAGE_ID ) : array();
	}
	$seen = array();
	foreach ( $ids as $id ) {
		if ( ! is_int( $id ) || $id < 1 || isset( $seen[ $id ] ) ) {
			return array();
		}
		$seen[ $id ] = true;
	}
	return array_keys( $seen );
}

function cdm_dh_context() {
	if ( ! cdm_dh_enabled() ) {
		return false;
	}
	if ( is_admin() ) {
		return isset( $_GET['page'] ) && is_string( $_GET['page'] )
			&& strpos( sanitize_key( wp_unslash( $_GET['page'] ) ), 'drivehub' ) === 0;
	}
	if ( ! did_action( 'wp' ) || ! is_page() ) {
		return false;
	}
	$id = get_queried_object_id();
	return in_array( $id, cdm_dh_page_ids(), true ) && get_post_status( $id ) === 'private';
}

function cdm_dh_rest_url( $url, $path ) {
	if ( ! cdm_dh_context() || ! is_string( $path ) ) {
		return $url;
	}
	$parts = explode( '?', ltrim( $path, '/' ), 2 );
	if ( ! preg_match( '~^drivehub/v1(?:/|$)~', $parts[0] ) ) {
		return $url;
	}
	$result = add_query_arg( 'rest_route', rawurlencode( '/' . $parts[0] ), home_url( '/' ) );
	if ( isset( $parts[1] ) && $parts[1] !== '' ) {
		parse_str( $parts[1], $query );
		if ( isset( $query['rest_route'] ) ) {
			return $url;
		}
		$result .= '&' . $parts[1];
	}
	return $result;
}
add_filter( 'rest_url', 'cdm_dh_rest_url', 20, 2 );

// Only verified, locally configured copies of the two DriveHub bundles are served.
function cdm_dh_script_src( $src, $handle ) {
	$files = array( 'drivehub-admin' => 'admin.js', 'drivehub-frontend' => 'frontend.js' );
	if ( ! cdm_dh_context() || ! isset( $files[ $handle ] ) ) {
		return $src;
	}
	$name = $files[ $handle ];
	return add_query_arg( 'ver', substr( CDM_DH_ASSET_HASHES[ $name ], 0, 16 ), rtrim( CDM_DH_ASSET_URL, '/' ) . '/' . $name );
}
add_filter( 'script_loader_src', 'cdm_dh_script_src', 20, 2 );

function cdm_dh_admin_adapter() {
	if ( ! cdm_dh_context() || ! wp_script_is( 'drivehub-admin', 'enqueued' ) ) {
		return;
	}
	$join = file_get_contents( __DIR__ . '/cdm-drivehub-rest/join.js' );
	$middleware = file_get_contents( __DIR__ . '/cdm-drivehub-rest/middleware.js' );
	if ( $join === false || $middleware === false ) {
		return;
	}
	$base = wp_json_encode( rest_url( 'drivehub/v1' ) );
	$script = 'if(window.wp&&wp.apiFetch){(' . $middleware . ')(wp.apiFetch,' . $join . ',' . $base . ');}';
	wp_add_inline_script( 'drivehub-admin', $script, 'before' );
}
add_action( 'admin_enqueue_scripts', 'cdm_dh_admin_adapter', 1000 );
