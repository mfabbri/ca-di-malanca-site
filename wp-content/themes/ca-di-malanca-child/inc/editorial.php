<?php
/** Opt-in editorial layouts. No content, navigation or settings are written. */
defined( 'ABSPATH' ) || exit;

function cdm_child_editorial_pages() {
	return array(
		'cdm-associazione' => array( 'menu' => 'Associazione', 'template' => 'cdm-istituzionale' ),
		'cdm-purocielo'    => array( 'menu' => 'Storia', 'template' => 'cdm-storico' ),
		'cdm-agenda'       => array( 'menu' => 'Agenda', 'template' => 'cdm-eventi' ),
		'cdm-archivio'     => array( 'menu' => 'Archivio', 'template' => 'cdm-archivio' ),
		'cdm-visita'       => array( 'menu' => 'Visita', 'template' => 'cdm-visita' ),
		'cdm-persone'      => array( 'menu' => 'Persone', 'template' => 'cdm-persona' ),
	);
}

/** A colliding slug is not sufficient to opt an existing page into navigation. */
function cdm_child_editorial_url( $slug ) {
	$pages = cdm_child_editorial_pages();
	if ( isset( $pages[ $slug ] ) ) {
		$page = get_page_by_path( $slug );
		if ( $page && 'publish' === $page->post_status && '' === $page->post_password
			&& $pages[ $slug ]['template'] === get_page_template_slug( $page->ID ) ) {
			$url = get_permalink( $page );
			if ( $url ) {
				return $url;
			}
		}
	}
	return home_url( '/' );
}

function cdm_child_is_editorial() {
	return ! is_front_page() && is_page() && in_array(
		get_page_template_slug( get_queried_object_id() ),
		array_column( cdm_child_editorial_pages(), 'template' ), true
	);
}

add_action( 'after_setup_theme', function () {
	add_editor_style( array( 'assets/css/editorial.css', 'assets/css/inner.css' ) );
} );

add_action( 'wp_enqueue_scripts', function () {
	if ( cdm_child_is_editorial() ) {
		$version = wp_get_theme()->get( 'Version' );
		wp_enqueue_style( 'cdm-child-editorial', get_stylesheet_directory_uri() . '/assets/css/editorial.css', array( 'child-style' ), $version );
		wp_enqueue_style( 'cdm-child-inner', get_stylesheet_directory_uri() . '/assets/css/inner.css', array( 'cdm-child-editorial' ), $version );
	}
}, 20 );

add_filter( 'body_class', function ( $classes ) {
	if ( cdm_child_is_editorial() ) {
		$classes[] = 'cdm-inner-active';
	}
	return $classes;
} );

/** Resolve only explicitly marked native links, also after Site Editor saves. */
add_filter( 'render_block_data', function ( $block ) {
	if ( 'core/navigation-link' !== ( $block['blockName'] ?? '' ) ) {
		return $block;
	}
	$classes = explode( ' ', $block['attrs']['className'] ?? '' );
	$destinations = array();
	foreach ( array_merge( array( 'home' ), array_keys( cdm_child_editorial_pages() ) ) as $slug ) {
		if ( in_array( 'cdm-destination-' . $slug, $classes, true ) ) {
			$destinations[] = $slug;
		}
	}
	if ( count( $destinations ) === 1 ) {
		$block['attrs']['url'] = cdm_child_editorial_url( $destinations[0] );
	} elseif ( count( $destinations ) > 1 ) {
		$block['attrs']['url'] = home_url( '/' );
	}
	return $block;
} );

function cdm_child_register_editorial_patterns() {
	register_block_pattern_category( 'cdm-editorial', array( 'label' => 'Ca’ di Malanca – Editoriale' ) );
	foreach ( cdm_child_editorial_pages() as $slug => $page ) {
		$layout = substr( $page['template'], 4 );
		$content = '<!-- wp:group {"className":"cdm-example-hero"} --><div class="wp-block-group cdm-example-hero">'
			. '<!-- wp:group {"className":"cdm-example-intro"} --><div class="wp-block-group cdm-example-intro">'
			. '<!-- wp:heading --><h2 class="wp-block-heading">' . esc_html( $page['menu'] ) . '</h2><!-- /wp:heading -->'
			. '<!-- wp:paragraph {"className":"cdm-lead"} --><p class="cdm-lead">Inserire un’introduzione revisionata.</p><!-- /wp:paragraph --></div><!-- /wp:group -->'
			. '<!-- wp:group {"className":"cdm-portrait-placeholder"} --><div class="wp-block-group cdm-portrait-placeholder">'
			. '<!-- wp:paragraph --><p>Inserire un’immagine con diritti, didascalia e testo alternativo verificati.</p><!-- /wp:paragraph --></div><!-- /wp:group --></div><!-- /wp:group -->'
			. '<!-- wp:group {"className":"cdm-example-body"} --><div class="wp-block-group cdm-example-body">'
			. '<!-- wp:heading --><h2 class="wp-block-heading">Approfondimento</h2><!-- /wp:heading -->'
			. '<!-- wp:paragraph --><p>Testo dimostrativo da sostituire. Verificare fonti, crediti e informazioni pratiche prima della pubblicazione.</p><!-- /wp:paragraph --></div><!-- /wp:group -->';
		if ( 'archivio' === $layout ) {
			$content .= '<!-- wp:gallery {"columns":3,"linkTo":"none"} --><figure class="wp-block-gallery has-nested-images columns-3 is-cropped"></figure><!-- /wp:gallery -->';
		}
		if ( 'eventi' === $layout ) {
			$content .= '<!-- wp:query {"query":{"perPage":6,"postType":"post","order":"desc","orderBy":"date","inherit":false,"cdmChildAgenda":true},"className":"cdm-editorial-agenda"} --><div class="wp-block-query cdm-editorial-agenda"><!-- wp:post-template --><!-- wp:post-title {"isLink":true,"level":3} /--><!-- wp:post-date /--><!-- wp:post-excerpt /--><!-- /wp:post-template --><!-- wp:query-no-results --><!-- wp:paragraph --><p>Nessun contenuto disponibile nella categoria Agenda.</p><!-- /wp:paragraph --><!-- /wp:query-no-results --></div><!-- /wp:query -->';
		}
		register_block_pattern( 'ca-di-malanca-child/example-' . $slug, array(
			'title' => 'Modello contenuto – ' . $page['menu'],
			'categories' => array( 'cdm-editorial' ), 'content' => $content, 'postTypes' => array( 'page' ),
		) );
	}
}
add_action( 'init', 'cdm_child_register_editorial_patterns', 20 );

/** Publication date is not an event date: this is a feed, not a calendar. */
add_filter( 'query_loop_block_query_vars', function ( $query, $block ) {
	if ( true !== ( $block->context['query']['cdmChildAgenda'] ?? false ) ) {
		return $query;
	}
	$category = get_category_by_slug( 'agenda' );
	$query['post_status'] = 'publish';
	unset( $query['cat'], $query['category__in'], $query['category__not_in'] );
	if ( ! $category ) {
		$query['post__in'] = array( 0 );
		return $query;
	}
	$query['tax_query'] = array( array( 'taxonomy' => 'category', 'field' => 'term_id', 'terms' => array( (int) $category->term_id ) ) );
	return $query;
}, 10, 2 );
