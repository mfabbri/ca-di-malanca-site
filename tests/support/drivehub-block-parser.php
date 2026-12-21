<?php
// Parse a synthetic replacement supplied on stdin using local WordPress files.
if ( $argc !== 2 ) { fwrite( STDERR, "WordPress includes path required\n" ); exit( 2 ); }
$root = rtrim( $argv[1], '/\\' );
$files = array(
    'class-wp-token-map.php',
    'html-api/html5-named-character-references.php',
    'html-api/class-wp-html-attribute-token.php',
    'html-api/class-wp-html-span.php',
    'html-api/class-wp-html-doctype-info.php',
    'html-api/class-wp-html-text-replacement.php',
    'html-api/class-wp-html-decoder.php',
    'html-api/class-wp-html-tag-processor.php',
    'class-wp-block-parser-block.php',
    'class-wp-block-parser-frame.php',
    'class-wp-block-processor.php',
    'class-wp-block-parser.php',
);
foreach ( $files as $file ) { require $root . '/' . $file; }
$blocks = ( new WP_Block_Parser() )->parse( stream_get_contents( STDIN ) );
$names = array_values( array_filter( array_column( $blocks, 'blockName' ) ) );
if ( $names !== array( 'core/shortcode', 'core/paragraph' ) ) {
    fwrite( STDERR, "Unexpected block names\n" );
    exit( 1 );
}
echo "WordPress core parser: PASS\n";
