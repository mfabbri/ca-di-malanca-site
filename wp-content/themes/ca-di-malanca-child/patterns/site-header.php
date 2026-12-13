<?php
/**
 * Title: Testata condivisa
 * Slug: ca-di-malanca-child/site-header
 * Inserter: no
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"header","className":"cdm-header"} -->
<header class="wp-block-group cdm-header">
<!-- wp:group {"className":"cdm-container cdm-header-row"} -->
<div class="wp-block-group cdm-container cdm-header-row">
<!-- wp:group {"className":"cdm-brand"} -->
<div class="wp-block-group cdm-brand">
<!-- wp:site-logo {"width":49,"className":"cdm-logo"} /-->
<!-- wp:group {"className":"cdm-brand-copy"} -->
<div class="wp-block-group cdm-brand-copy">
<!-- wp:site-title {"level":0,"className":"cdm-brand-name"} /-->

</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
<!-- wp:navigation {"overlayMenu":"mobile","className":"cdm-main-nav","ariaLabel":"Navigazione principale","layout":{"type":"flex","justifyContent":"right"}} -->
<?php foreach ( cdm_child_editorial_pages() as $slug => $example ) : ?>
<!-- wp:navigation-link <?php echo wp_json_encode( array( 'label' => $example['menu'], 'url' => cdm_child_editorial_url( $slug ), 'kind' => 'custom', 'className' => 'cdm-destination-' . $slug ), JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT ); ?> /-->
<?php endforeach; ?>
<!-- /wp:navigation -->

</div>
<!-- /wp:group -->
</header>
<!-- /wp:group -->
