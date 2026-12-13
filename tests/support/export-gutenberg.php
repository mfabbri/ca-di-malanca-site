<?php
// Export synthetic theme fixtures; no WordPress bootstrap, DB, credentials or HTTP.
if(!isset($argv[1])){fwrite(STDERR,"WordPress root required\n");exit(2);}
$wpRoot=rtrim($argv[1],'/\\').'/';
$argv[1]=$wpRoot.'wp-includes/class-wp-block-parser.php';
ob_start();require __DIR__.'/../theme-editorial.php';$gateOutput=ob_get_clean();
function apply_filters($name,$value,...$args){return $value;}
class WP_Block_Patterns_Registry {
 public static $shared=array();public static function get_instance(){static $r;if(!$r){$r=new self();}return $r;}
 public function get_registered($name){return self::$shared[$name]??null;}
}
require $wpRoot.'wp-includes/blocks.php';
$fixtures=array();foreach($patterns as $name=>$pattern){$fixtures[]=array('name'=>$name,'kind'=>'content-pattern','content'=>$pattern['content']);}
foreach(array('site-header','site-footer') as $patternPart){
 $content=(static function($file){ob_start();require $file;return ob_get_clean();})($theme.'/patterns/'.$patternPart.'.php');
 WP_Block_Patterns_Registry::$shared['ca-di-malanca-child/'.$patternPart]=array('content'=>$content);
 $fixtures[]=array('name'=>'ca-di-malanca-child/'.$patternPart,'kind'=>'shared-pattern','content'=>$content);
}
foreach(glob($theme.'/templates/cdm-*.html') as $file){$fixtures[]=array('name'=>basename($file,'.html'),'kind'=>'resolved-template','content'=>serialize_blocks(resolve_pattern_blocks(parse_blocks(file_get_contents($file)))));}
$fixtures[]=array('name'=>'tt3-inherited-blank','kind'=>'inherited-blank','content'=>file_get_contents($wpRoot.'wp-content/themes/twentytwentythree/templates/blank.html'));
$assets=require $wpRoot.'wp-includes/assets/script-loader-packages.php';
$versionSource=file_get_contents($wpRoot.'wp-includes/version.php');preg_match('/\$wp_version\s*=\s*[\x27\x22]([^\x27\x22]+)/',$versionSource,$m);
echo json_encode(array('wordpress'=>$m[1]??null,'php_contract_output'=>$gateOutput,'fixtures'=>$fixtures,'assets'=>$assets),JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);
