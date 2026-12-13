<?php
add_action( 'wp_enqueue_scripts', function() {
    // Carica lo style del tema parent
    wp_enqueue_style( 'parent-style', get_template_directory_uri() . '/style.css' );

    // Carica lo style del child-theme, dopo il parent
    wp_enqueue_style( 'child-style',
        get_stylesheet_directory_uri() . '/style.css',
        ['parent-style'],
        wp_get_theme()->get( 'Version' )
    );
});

// Editorial templates are opt-in and do not replace the homepage.
require_once __DIR__ . '/inc/editorial.php';
