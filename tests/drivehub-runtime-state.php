<?php
// Local WP-CLI test state only. The caller supplies a private snapshot path.
if ( ! defined( 'WP_CLI' ) || ! WP_CLI ) { exit; }
global $wpdb;
require_once ABSPATH . 'wp-admin/includes/plugin.php';
$file = getenv( 'CDM_DH_STATE' );
if ( ! $file || ! is_dir( dirname( $file ) ) ) { throw new RuntimeException( 'Missing private state directory' ); }
$mode = getenv( 'CDM_DH_STATE_MODE' );
$rows = $wpdb->get_results( "SELECT option_name, option_value, autoload FROM {$wpdb->options}", ARRAY_A );
$options = array();
foreach ( $rows as $row ) { $options[ $row['option_name'] ] = $row; }
$tables = $wpdb->get_col( 'SHOW TABLES' );
$prefix = $wpdb->prefix;
if ( $mode === 'snapshot' ) {
    foreach ( $tables as $table ) {
        if ( strpos( $table, $prefix . 'drivehub_' ) === 0 || strpos( $table, $prefix . 'drivepress_' ) === 0 ) {
            throw new RuntimeException( 'Existing DriveHub tables require separate review' );
        }
    }
    foreach ( array_keys( $options ) as $key ) {
        if ( preg_match( '/^(drivehub_|drivepress_|_transient_(timeout_)?drivehub_)/', $key ) ) {
            throw new RuntimeException( 'Existing DriveHub options require separate review' );
        }
    }
    $stream = fopen( $file, 'xb' );
    if ( ! $stream ) { throw new RuntimeException( 'Snapshot could not be created' ); }
    fwrite( $stream, serialize( array( 'options' => $options, 'tables' => $tables ) ) );
    fclose( $stream );
    WP_CLI::log( 'Snapshot created.' );
    return;
}
if ( ! in_array( $mode, array( 'restore', 'audit' ), true ) || ! is_file( $file ) ) { throw new RuntimeException( 'Invalid state operation' ); }
$before = unserialize( file_get_contents( $file ), array( 'allowed_classes' => false ) );
if ( ! is_array( $before ) || ! isset( $before['options'], $before['tables'] ) ) {
    throw new RuntimeException( 'Invalid snapshot' );
}
if ( $mode === 'audit' ) {
    foreach ( $options as $key => $row ) {
        if ( ! isset( $before['options'][ $key ] ) || $row !== $before['options'][ $key ] ) {
            WP_CLI::log( 'Changed option name: ' . $key );
        }
    }
    foreach ( array_diff( $tables, $before['tables'] ) as $table ) { WP_CLI::log( 'New table: ' . $table ); }
    return;
}
if ( is_plugin_active( 'drivehub/drivehub.php' ) ) { throw new RuntimeException( 'Deactivate DriveHub before restoration' ); }
if ( array_values( (array) maybe_unserialize( $options['active_plugins']['option_value'] ?? '' ) )
    !== array_values( (array) maybe_unserialize( $before['options']['active_plugins']['option_value'] ?? '' ) ) ) {
    throw new RuntimeException( 'Active plugin list changed; retain snapshot for review' );
}
$expected = array( 'drivehub_logs', 'drivehub_modules', 'drivehub_user_folders', 'drivehub_selections' );
foreach ( $tables as $table ) {
    if ( in_array( $table, $before['tables'], true ) || strpos( $table, $prefix . 'drivehub_' ) !== 0 ) { continue; }
    $suffix = substr( $table, strlen( $prefix ) );
    if ( ! in_array( $suffix, $expected, true ) || ! preg_match( '/^[a-zA-Z0-9_]+$/', $table ) ) {
        throw new RuntimeException( 'Unexpected new table; retain snapshot for review' );
    }
    $count = $wpdb->get_var( "SELECT COUNT(*) FROM `{$table}`" );
    if ( $count === null || (int) $count !== 0 ) { throw new RuntimeException( 'Nonempty test table; retain snapshot' ); }
}
foreach ( $tables as $table ) {
    if ( ! in_array( $table, $before['tables'], true ) && strpos( $table, $prefix . 'drivehub_' ) === 0 ) {
        $wpdb->query( "DROP TABLE `{$table}`" );
    }
}
$special = array( 'rewrite_rules', 'cron', 'recently_activated', 'active_plugins',
    'fs_active_plugins', 'fs_debug_mode', 'fs_accounts' );
foreach ( $options as $key => $row ) {
    $scoped = preg_match( '/^(drivehub_|_transient_(timeout_)?drivehub_)/', $key ) || in_array( $key, $special, true );
    if ( ! $scoped ) { continue; }
    if ( ! isset( $before['options'][ $key ] ) ) {
        $wpdb->delete( $wpdb->options, array( 'option_name' => $key ) );
    } elseif ( $row !== $before['options'][ $key ] ) {
        $old = $before['options'][ $key ];
        $wpdb->update( $wpdb->options, array( 'option_value' => $old['option_value'], 'autoload' => $old['autoload'] ), array( 'option_name' => $key ) );
    }
}
foreach ( $special as $key ) {
    if ( ! isset( $options[ $key ] ) && isset( $before['options'][ $key ] ) ) {
        $wpdb->insert( $wpdb->options, $before['options'][ $key ] );
    }
}
wp_cache_flush();
WP_CLI::log( 'Scoped test state restored. Review unrelated option differences privately.' );
