<?php
/** Offline TT3 regression gate. No WordPress bootstrap, database or HTTP. */
if ( ! isset( $argv[1], $argv[2] ) || ! is_file( $argv[1] ) || ! is_dir( $argv[2] ) ) {
	fwrite( STDERR, "Usage: php tests/theme-regression.php <class-wp-block-parser.php> <twentytwentythree-directory>\n" );
	exit( 2 );
}
// Reuse behavioral tests, stubs and the real isolated core parser.
require __DIR__ . '/theme-editorial.php';
$contract = json_decode( file_get_contents( __DIR__ . '/fixtures/theme-tt3-contract.json' ), true, 512, JSON_THROW_ON_ERROR );

function cdm_contract_files( $root ) {
	$files = array();
	$iterator = new RecursiveIteratorIterator( new RecursiveDirectoryIterator( $root, FilesystemIterator::SKIP_DOTS ), RecursiveIteratorIterator::SELF_FIRST );
	foreach ( $iterator as $file ) {
		check( ! $file->isLink(), 'Unexpected filesystem link in contract input' );
		if ( $file->isFile() ) {
			$name = str_replace( '\\', '/', substr( $file->getPathname(), strlen( $root ) + 1 ) );
			$files[ $name ] = file_get_contents( $file->getPathname() );
		}
	}
	return $files;
}
function cdm_contract_normalize( $value ) { return str_replace( "\r\n", "\n", $value ); }
function cdm_contract_header( $text, $name ) {
	preg_match( '/^\s*' . preg_quote( $name, '/' ) . ':\s*(.*?)\s*$/m', $text, $matches );
	return $matches[1] ?? '';
}
function cdm_contract_blocks( $text ) {
	$parser = new WP_Block_Parser();
	return array_values( array_filter( $parser->parse( $text ), function ( $block ) {
		return null !== $block['blockName'] || '' !== trim( $block['innerHTML'] );
	} ) );
}
/** Fail with an invariant name so negative cases prove the intended rejection. */
function cdm_contract_validate( $files, $parent, $contract ) {
	$assert = function ( $ok, $name ) { if ( ! $ok ) { throw new RuntimeException( $name ); } };
	$assert( cdm_contract_header( $files['style.css'] ?? '', 'Template' ) === $contract['parent']['stylesheet'], 'parent-identity' );
	$paths = array_keys( $files ); sort( $paths );
	$expected_paths = $contract['allowed_theme_files']; sort( $expected_paths );
	$assert( $paths === $expected_paths, 'theme-file-allowlist' );
	$assert( hash( 'sha256', cdm_contract_normalize( $files['index.php'] ) ) === $contract['baseline']['index_sha256'], 'legacy-index' );
	$prefix = substr( cdm_contract_normalize( $files['functions.php'] ), 0, $contract['baseline']['functions_prefix_bytes'] );
	$assert( hash( 'sha256', $prefix ) === $contract['baseline']['functions_prefix_sha256'], 'legacy-enqueues' );
	$config = json_decode( $files['theme.json'], true, 512, JSON_THROW_ON_ERROR );
	$keys = array_keys( $config ); sort( $keys );
	$assert( $keys === array( 'customTemplates', 'version' ) && 2 === $config['version'], 'no-global-theme-overrides' );
	$names = array_column( $config['customTemplates'], 'name' ); sort( $names );
	$expected_names = array_keys( $contract['templates'] ); sort( $expected_names );
	$assert( $names === $expected_names, 'six-unique-page-templates' );
	foreach ( $config['customTemplates'] as $template ) {
		$assert( array( 'page' ) === $template['postTypes'], 'page-only-templates' );
	}
	foreach ( $contract['templates'] as $name => $spec ) {
		$blocks = cdm_contract_blocks( $files[ 'templates/' . $name . '.html' ] );
		$assert( 1 === count( $blocks ) && 'core/group' === $blocks[0]['blockName'], 'template-wrapper:' . $name );
		$classes = explode( ' ', $blocks[0]['attrs']['className'] ?? '' );
		$assert( in_array( 'cdm-inner', $classes, true ) && in_array( 'cdm-layout-' . $spec['layout'], $classes, true ) && ! in_array( 'cdm-home', $classes, true ), 'scoped-layout:' . $name );
		$children = array_values( array_filter( $blocks[0]['innerBlocks'], function ( $block ) { return null !== $block['blockName']; } ) );
		$assert( array_column( $children, 'blockName' ) === array( 'core/pattern', 'core/group', 'core/pattern' ), 'shared-shell:' . $name );
		$assert( ( $children[0]['attrs']['slug'] ?? '' ) === 'ca-di-malanca-child/site-header' && ( $children[2]['attrs']['slug'] ?? '' ) === 'ca-di-malanca-child/site-footer', 'shared-patterns:' . $name );
		$main = $children[1];
		$assert( 'main' === ( $main['attrs']['tagName'] ?? '' ), 'main-landmark:' . $name );
		$main_blocks = array_values( array_filter( $main['innerBlocks'], function ( $block ) { return null !== $block['blockName']; } ) );
		$assert( array_column( $main_blocks, 'blockName' ) === array( 'core/paragraph', 'core/post-title', 'core/post-content' ), 'native-title-content:' . $name );
		$assert( 1 === ( $main_blocks[1]['attrs']['level'] ?? null ), 'single-h1:' . $name );
		$assert( ! preg_match( '~<h1\b|<script\b|<\?php~i', $files[ 'templates/' . $name . '.html' ] ), 'no-static-title-or-script:' . $name );
	}
	$assert( 'Twenty Twenty-Three' === cdm_contract_header( $parent['style.css'] ?? '', 'Theme Name' ), 'parent-name' );
	$assert( $contract['parent']['reviewed_version'] === cdm_contract_header( $parent['style.css'] ?? '', 'Version' ), 'reviewed-parent-version' );
	$assert( isset( $parent['templates/blank.html'] ), 'inherited-blank-present' );
	$blank = cdm_contract_blocks( $parent['templates/blank.html'] );
	$assert( 1 === count( $blank ) && 'core/post-content' === $blank[0]['blockName'] && empty( $blank[0]['innerBlocks'] ), 'blank-content-only' );
	$assert( $blank[0]['attrs'] === array( 'layout' => array( 'type' => $contract['parent']['blank_layout'] ) ), 'blank-layout' );
}

$files = cdm_contract_files( $theme );
$parent_root = rtrim( $argv[2], '/\\' );
// Only these parent files are read; its functions.php/core are never executed.
$parent = array( 'style.css' => file_get_contents( $parent_root . '/style.css' ) );
if ( is_file( $parent_root . '/templates/blank.html' ) ) { $parent['templates/blank.html'] = file_get_contents( $parent_root . '/templates/blank.html' ); }
cdm_contract_validate( $files, $parent, $contract );
$expected_pages = array();
foreach ( $contract['templates'] as $name => $spec ) { $expected_pages[ $spec['page_slug'] ] = $name; }
check( array_column( cdm_child_editorial_pages(), 'template', null ) === array_values( $expected_pages ), 'Destination order and template mapping' );
check( array_keys( cdm_child_editorial_pages() ) === array_keys( $expected_pages ), 'Destination slugs' );
foreach ( $contract['templates'] as $name => $spec ) {
	check( isset( $patterns[ 'ca-di-malanca-child/example-' . $spec['page_slug'] ] ), 'Editable content pattern exists for ' . $name );
}
$expected_hooks = array( 'after_setup_theme', 'body_class', 'init', 'query_loop_block_query_vars', 'render_block_data', 'wp_enqueue_scripts' );
$actual_hooks = array_keys( $hooks ); sort( $actual_hooks ); sort( $expected_hooks );
check( $actual_hooks === $expected_hooks, 'No additional template/content/homepage resolution hooks' );
// Applying front-page context to every editorial template must leave the home alone.
$front = true;
foreach ( array_keys( $contract['templates'] ) as $name ) {
	$templates[7] = $name; $styles = array(); run_hook( 'wp_enqueue_scripts' );
	check( array() === $styles, 'No editorial CSS on front page with ' . $name );
	check( array( 'existing' ) === filter_value( 'body_class', array( 'existing' ) ), 'No editorial body class on front page with ' . $name );
	$content_block = array( 'blockName' => 'core/post-content', 'attrs' => array() );
	check( $content_block === filter_value( 'render_block_data', $content_block ), 'Homepage content block preserved with ' . $name );
}

// In-memory mutations: no copies, DB, services or HTTP. Each must fail its invariant.
$negative_count = 0;
$negative = function ( $name, $mutate, $expected ) use ( $files, $parent, $contract, &$negative_count ) {
	$changed = $files; $changed_parent = $parent; $mutate( $changed, $changed_parent );
	try { cdm_contract_validate( $changed, $changed_parent, $contract ); }
	catch ( RuntimeException $error ) { check( $error->getMessage() === $expected, 'Wrong rejection for ' . $name ); ++$negative_count; return; }
	throw new RuntimeException( 'Regression not rejected: ' . $name );
};
$negative( 'TT4 switch', function ( &$f, &$p ) { $f['style.css'] = str_replace( 'twentytwentythree', 'twentytwentyfour', $f['style.css'] ); }, 'parent-identity' );
foreach ( array( 'templates/front-page.html', 'templates/home.html', 'templates/index.html', 'templates/blank.html', 'front-page.php', 'home.php' ) as $override ) {
	$negative( $override, function ( &$f, &$p ) use ( $override ) { $f[ $override ] = '<!-- wp:post-content /-->'; }, 'theme-file-allowlist' );
}
$negative( 'changed index', function ( &$f, &$p ) { $f['index.php'] .= '\n// changed'; }, 'legacy-index' );
$negative( 'changed inherited enqueue', function ( &$f, &$p ) { $f['functions.php'] = str_replace( 'parent-style', 'other-style', $f['functions.php'] ); }, 'legacy-enqueues' );
$negative( 'missing template', function ( &$f, &$p ) { unset( $f['templates/cdm-visita.html'] ); }, 'theme-file-allowlist' );
$negative( 'duplicate registration', function ( &$f, &$p ) { $d = json_decode( $f['theme.json'], true ); $d['customTemplates'][0]['name'] = 'cdm-visita'; $f['theme.json'] = json_encode( $d ); }, 'six-unique-page-templates' );
$negative( 'global settings', function ( &$f, &$p ) { $d = json_decode( $f['theme.json'], true ); $d['settings'] = array( 'color' => array() ); $f['theme.json'] = json_encode( $d ); }, 'no-global-theme-overrides' );
$negative( 'missing post content', function ( &$f, &$p ) { $f['templates/cdm-visita.html'] = str_replace( 'wp:post-content', 'wp:paragraph', $f['templates/cdm-visita.html'] ); }, 'native-title-content:cdm-visita' );
$negative( 'wrong H1', function ( &$f, &$p ) { $f['templates/cdm-storico.html'] = str_replace( '"level":1', '"level":2', $f['templates/cdm-storico.html'] ); }, 'single-h1:cdm-storico' );
$negative( 'unreviewed parent update', function ( &$f, &$p ) { $p['style.css'] = str_replace( 'Version: 1.6', 'Version: 1.7', $p['style.css'] ); }, 'reviewed-parent-version' );
$negative( 'missing blank', function ( &$f, &$p ) { unset( $p['templates/blank.html'] ); }, 'inherited-blank-present' );
$negative( 'blank with header', function ( &$f, &$p ) { $p['templates/blank.html'] = '<!-- wp:template-part {"slug":"header"} /-->' . $p['templates/blank.html']; }, 'blank-content-only' );
$negative( 'blank changed layout', function ( &$f, &$p ) { $p['templates/blank.html'] = str_replace( 'constrained', 'default', $p['templates/blank.html'] ); }, 'blank-layout' );
echo "TT3 regression contract: PASS (six templates, inherited blank, homepage isolation, {$negative_count} negative cases)\n";
