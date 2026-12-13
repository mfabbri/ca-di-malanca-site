<?php
/**
 * Title: Piè di pagina condiviso
 * Slug: ca-di-malanca-child/site-footer
 * Inserter: no
 */
defined( 'ABSPATH' ) || exit;
?>
<!-- wp:group {"tagName":"footer","className":"cdm-footer"} -->
<footer class="wp-block-group cdm-footer">
<!-- wp:group {"className":"cdm-container cdm-footer-row"} -->
<div class="wp-block-group cdm-container cdm-footer-row">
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
<!-- wp:navigation {"overlayMenu":"never","ariaLabel":"Navigazione nel piè di pagina","className":"cdm-footer-links"} -->
<!-- wp:navigation-link <?php echo wp_json_encode( array( 'label' => 'Home', 'url' => home_url( '/' ), 'kind' => 'custom', 'className' => 'cdm-destination-home' ) ); ?> /-->
<!-- /wp:navigation -->
</div>
<!-- /wp:group -->
</footer>
<!-- /wp:group -->
