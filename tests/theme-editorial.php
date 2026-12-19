<?php
/** Offline contracts. Run: php tests/theme-editorial.php [path/to/class-wp-block-parser.php] */
define( 'ABSPATH', __DIR__ );
$hooks = array();
$patterns = array();
$pages = array();
$templates = array();
$styles = array();
$front = false;
$category = false;
function add_action( $name, $callback, ...$args ) { global $hooks; $hooks[ $name ][] = $callback; }
function add_filter( $name, $callback, ...$args ) { add_action( $name, $callback ); }
function register_block_pattern_category( ...$args ) {}
function register_block_pattern( $name, $args ) { global $patterns; $patterns[ $name ] = $args; }
function esc_html( $value ) { return htmlspecialchars( $value, ENT_QUOTES, 'UTF-8' ); }
function esc_url( $value ) { return esc_html( $value ); }
function wp_json_encode( $value, $flags = 0 ) { return json_encode( $value, $flags ); }
function home_url( $path ) { return 'https://example.test/subdirectory' . $path; }
function get_page_by_path( $slug ) { global $pages; return $pages[ $slug ] ?? null; }
function get_page_template_slug( $id ) { global $templates; return $templates[ $id ] ?? ''; }
function get_permalink( $page ) { return home_url( '/?page_id=' . $page->ID ); }
function is_front_page() { global $front; return $front; }
function is_page() { return true; }
function get_queried_object_id() { return 7; }
function get_stylesheet_directory_uri() { return home_url( '/wp-content/themes/ca-di-malanca-child' ); }
function wp_get_theme() { return new class { public function get( $key ) { return '1.1.0'; } }; }
function wp_enqueue_style( ...$args ) { global $styles; $styles[] = $args[0]; }
function get_category_by_slug( $slug ) { global $category; return $category; }
function check( $ok, $message ) { if ( ! $ok ) { throw new RuntimeException( $message ); } }
function run_hook( $name, ...$args ) { global $hooks; foreach ( $hooks[ $name ] as $callback ) { $callback( ...$args ); } }
function filter_value( $name, $value, ...$args ) { global $hooks; foreach ( $hooks[ $name ] as $callback ) { $value = $callback( $value, ...$args ); } return $value; }
$theme = getenv( 'CDM_TEST_THEME_ROOT' ) ?: dirname( __DIR__ ) . '/wp-content/themes/ca-di-malanca-child';
require $theme . '/inc/editorial.php';

check( count( cdm_child_editorial_pages() ) === 6, 'Six destinations' );
check( cdm_child_editorial_url( 'cdm-associazione' ) === home_url( '/' ), 'Missing page fallback' );
$pages['cdm-associazione'] = (object) array( 'ID' => 7, 'post_status' => 'publish', 'post_password' => '' );
check( cdm_child_editorial_url( 'cdm-associazione' ) === home_url( '/' ), 'Slug collision must not opt in existing content' );
$templates[7] = 'cdm-istituzionale';
check( cdm_child_editorial_url( 'cdm-associazione' ) === home_url( '/?page_id=7' ), 'Use native permalink including subdirectory and query' );
foreach ( array( 'draft', 'private', 'trash' ) as $status ) {
	$pages['cdm-associazione']->post_status = $status;
	check( cdm_child_editorial_url( 'cdm-associazione' ) === home_url( '/' ), 'Do not expose ' . $status );
}
$pages['cdm-associazione']->post_status = 'publish';
$pages['cdm-associazione']->post_password = 'protected';
check( cdm_child_editorial_url( 'cdm-associazione' ) === home_url( '/' ), 'Password protection' );
$pages['cdm-associazione']->post_password = '';
$link = array( 'blockName' => 'core/navigation-link', 'attrs' => array( 'className' => 'cdm-destination-cdm-associazione', 'url' => 'https://old.example/' ) );
check( filter_value( 'render_block_data', $link )['attrs']['url'] === home_url( '/?page_id=7' ), 'Resolve saved link at render time' );
$ambiguous = $link;
$ambiguous['attrs']['className'] .= ' cdm-destination-cdm-visita';
check( filter_value( 'render_block_data', $ambiguous )['attrs']['url'] === home_url( '/' ), 'Ambiguous destinations fall back to home' );
check( filter_value( 'render_block_data', array() ) === array(), 'Preserve blocks without a name' );
$link['attrs']['className'] = 'editor-custom-link';
check( filter_value( 'render_block_data', $link ) === $link, 'Preserve unrelated menu links' );
run_hook( 'wp_enqueue_scripts' );
check( count( $styles ) === 2, 'Internal styles' );
$styles = array();
$front = true;
run_hook( 'wp_enqueue_scripts' );
check( $styles === array(), 'Homepage must not enqueue internal styles even if assigned an editorial template' );
check( filter_value( 'body_class', array( 'existing' ) ) === array( 'existing' ), 'Homepage body classes preserved' );
$front = false;
$templates[7] = '';
run_hook( 'wp_enqueue_scripts' );
check( $styles === array(), 'Legacy pages must not enqueue internal styles' );
$query = array( 'post_type' => 'post' );
$block = (object) array( 'context' => array( 'query' => array( 'cdmChildAgenda' => true ) ) );
check( filter_value( 'query_loop_block_query_vars', $query, $block )['post__in'] === array( 0 ), 'Missing Agenda must not show every post' );
$category = (object) array( 'term_id' => 42 );
check( filter_value( 'query_loop_block_query_vars', $query, $block )['tax_query'][0]['terms'] === array( 42 ), 'Resolve category per environment' );
$block->context['query'] = array();
check( filter_value( 'query_loop_block_query_vars', $query, $block ) === $query, 'Homepage queries preserved' );
run_hook( 'init' );
$first = $patterns;
run_hook( 'init' );
check( count( $patterns ) === 6 && $patterns === $first, 'Stable pattern names and content on repeated registration' );
check( ! file_exists( $theme . '/templates/front-page.html' ), 'Do not override front page' );
$config = json_decode( file_get_contents( $theme . '/theme.json' ), true, 512, JSON_THROW_ON_ERROR );
check( count( $config['customTemplates'] ) === 6, 'Six custom templates' );
if ( getenv( 'CDM_TEST_THEME_ROOT' ) ) {
	$source_root = getenv( 'CDM_TEST_SOURCE_ROOT' );
	check( $source_root && is_file( $source_root . '/theme.json' ), 'Explicit source baseline required for another candidate' );
	$source_config = json_decode( file_get_contents( $source_root . '/theme.json' ), true, 512, JSON_THROW_ON_ERROR );
	$preserved_config = $config;
	unset( $preserved_config['customTemplates'] );
	check( $preserved_config === $source_config, 'No new global overrides; original source settings preserved' );
} else {
	check( ! isset( $config['settings'] ), 'Historical candidate has no global style override' );
}
foreach ( cdm_child_editorial_pages() as $page ) {
	check( file_exists( $theme . '/templates/' . $page['template'] . '.html' ), 'Template exists' );
}
// Optional real WordPress parser, loaded without bootstrapping WordPress or a DB.
if ( isset( $argv[1] ) ) {
	$includes = dirname( $argv[1] );
	if ( is_file( $includes . '/class-wp-block-processor.php' ) && ! class_exists( 'WP_Block_Processor', false ) ) {
		foreach ( array( 'html-api/class-wp-html-span.php', 'class-wp-block-processor.php', 'class-wp-block-parser-block.php', 'class-wp-block-parser-frame.php' ) as $dependency ) {
			require_once $includes . '/' . $dependency;
		}
	}
	require $argv[1];
	$parser = new WP_Block_Parser();
	foreach ( $patterns as $pattern ) {
		check( count( $parser->parse( $pattern['content'] ) ) >= 2, 'Core parses native content blocks' );
	}
	$agenda = $parser->parse( $patterns['ca-di-malanca-child/example-cdm-agenda']['content'] );
	$query_block = $agenda[ count( $agenda ) - 1 ];
	check( $query_block['blockName'] === 'core/query', 'Agenda contains native query' );
	$context = (object) array( 'context' => array( 'query' => $query_block['attrs']['query'] ) );
	check( filter_value( 'query_loop_block_query_vars', $query, $context )['tax_query'][0]['terms'] === array( 42 ), 'Serialized query provides the context consumed by the filter' );
	foreach ( glob( $theme . '/templates/*.html' ) as $file ) {
		check( $parser->parse( file_get_contents( $file ) )[0]['blockName'] === 'core/group', 'Core parses template wrapper' );
	}
	foreach ( array( 'site-header', 'site-footer' ) as $part ) {
		ob_start(); require $theme . '/patterns/' . $part . '.php'; $markup = ob_get_clean();
		check( $parser->parse( $markup )[0]['blockName'] === 'core/group', 'Core parses shared pattern' );
		check( substr_count( $markup, '<!-- wp:navigation-link ' ) === ( 'site-header' === $part ? 6 : 1 ), 'Expected native navigation links' );
	}
	echo "WordPress block parser: PASS\n";
}
echo "Editorial contracts: PASS\n";
