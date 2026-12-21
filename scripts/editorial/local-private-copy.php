<?php
// WP-CLI bridge. Accept one private local copy request on stdin.
$request = json_decode( file_get_contents( 'php://stdin' ), true, 512, JSON_THROW_ON_ERROR );
$loopback = static function ( $host ) {
    return in_array( strtolower( trim( $host, '[]' ) ), array( 'localhost', '127.0.0.1', '::1' ), true );
};
if ( ! defined( 'DB_HOST' ) || ! preg_match( '/^(localhost|127\\.0\\.0\\.1|\\[::1\\]|::1)(:\\d+)?$/i', DB_HOST )
    || ! $loopback( (string) wp_parse_url( home_url(), PHP_URL_HOST ) )
    || ! $loopback( (string) wp_parse_url( site_url(), PHP_URL_HOST ) ) ) {
    throw new RuntimeException( 'Local target required.' );
}
$key = $request['key'] ?? '';
if ( ! preg_match( '/^[a-z0-9_-]{1,80}$/', $key ) ) {
    throw new RuntimeException( 'Invalid identity.' );
}
$found = get_posts( array(
    'post_type' => 'page', 'post_status' => array( 'private', 'draft', 'publish', 'pending', 'trash' ),
    'posts_per_page' => 2, 'meta_key' => '_cdm_local_private_copy', 'meta_value' => $key,
) );
if ( count( $found ) > 1 || ( $found && 'private' !== $found[0]->post_status ) ) {
    throw new RuntimeException( 'Conflicting copy.' );
}
$mode = $request['mode'] ?? '';
if ( 'inspect' === $mode ) {
    echo wp_json_encode( array( 'id' => $found ? $found[0]->ID : 0,
        'sha256' => $found ? hash( 'sha256', $found[0]->post_content ) : null ) );
    return;
}
if ( ! in_array( $mode, array( 'create', 'update' ), true )
    || ! is_string( $request['content'] ?? null )
    || hash( 'sha256', $request['content'] ) !== ( $request['sha256'] ?? '' ) ) {
    throw new RuntimeException( 'Invalid request.' );
}
$admins = get_users( array( 'role' => 'administrator', 'number' => 1, 'fields' => 'ID' ) );
if ( ! $admins ) { throw new RuntimeException( 'Local administrator required.' ); }
wp_set_current_user( (int) $admins[0] );
if ( ! current_user_can( 'unfiltered_html' ) || ! current_user_can( 'edit_pages' ) ) {
    throw new RuntimeException( 'Local editing capability required.' );
}
if ( 'create' === $mode ) {
    if ( $found ) { throw new RuntimeException( 'Copy already exists.' ); }
    $post = array( 'post_type' => 'page', 'post_status' => 'private',
        'post_title' => $request['title'], 'post_content' => $request['content'],
        'meta_input' => array( '_cdm_local_private_copy' => $key ) );
    $id = wp_insert_post( wp_slash( $post ), true );
} else {
    if ( ! $found || hash( 'sha256', $found[0]->post_content ) !== ( $request['before_sha256'] ?? '' ) ) {
        throw new RuntimeException( 'Revision conflict.' );
    }
    $id = wp_update_post( wp_slash( array( 'ID' => $found[0]->ID,
        'post_content' => $request['content'], 'post_status' => 'private' ) ), true );
}
if ( is_wp_error( $id ) || ! $id ) { throw new RuntimeException( 'Write failed.' ); }
$post = get_post( $id );
echo wp_json_encode( array( 'id' => $id, 'status' => $post->post_status,
    'sha256' => hash( 'sha256', $post->post_content ) ) );
