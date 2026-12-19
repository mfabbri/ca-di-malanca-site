<?php
/** Local draft contract tests, without a WordPress bootstrap. */
define('WP_CLI', true);
define('CDM_DRAFT_TEST', true);
require __DIR__ . '/../scripts/editorial/local-draft.php';

function wp_parse_url($value) {
    return parse_url($value);
}

function cdm_expect($condition, $case) {
    if (!$condition) {
        throw new LogicException($case);
    }
}

function cdm_rejected($callback, $message) {
    try {
        $callback();
    } catch (RuntimeException $error) {
        cdm_expect(str_contains($error->getMessage(), $message), $message);
        return;
    }
    throw new LogicException('Expected rejection: ' . $message);
}

foreach (array('http://localhost/site', 'https://127.0.0.1:8080', 'http://[::1]/') as $url) {
    cdm_expect(cdm_draft_local_url($url), 'Loopback URL');
}
foreach (array('https://localhost.example.test', 'https://localhost@evil.test', 'http://localhost?x=y') as $url) {
    cdm_expect(!cdm_draft_local_url($url), 'Nonlocal or ambiguous URL');
}
$local = 'http://localhost/prova';
$stored_remote = array('https://imported.example.test/', 'https://imported.example.test/');
cdm_expect(cdm_draft_verify_urls($local, $local, array($local, $local), null, null), 'Stored local URLs');
cdm_expect(cdm_draft_verify_urls($local, $local, $stored_remote, $local, $local), 'Pinned migration');
cdm_expect(!cdm_draft_verify_urls($local, $local, $stored_remote, $local, null), 'Missing pin');
cdm_expect(!cdm_draft_verify_urls($local, $local, $stored_remote, $local, 'http://localhost/other'), 'Pin mismatch');

$proposal = array(
    'content' => '<!-- wp:paragraph --><p>È una prova / test</p><!-- /wp:paragraph -->',
    'slug' => 'prova',
    'source_id' => 'test.01',
    'status' => 'draft',
    'title' => 'È una prova / test',
    'type' => 'mostra',
);
$proposal['content_sha256'] = hash('sha256', $proposal['content']);
ksort($proposal);
$plan = array(
    'action' => 'create',
    'page_id' => null,
    'proposal' => $proposal,
    'proposal_sha256' => cdm_draft_digest($proposal),
    'snapshot_sha256' => cdm_draft_digest(array()),
);
$file = tempnam(sys_get_temp_dir(), 'cdm-plan-');
try {
    file_put_contents($file, json_encode(array('mode' => 'offline', 'data' => $plan)));
    cdm_expect(cdm_draft_read_plan($file) === $plan, 'Read valid JSON plan');
    $wrong = $plan;
    $wrong['proposal']['title'] .= ' changed';
    file_put_contents($file, json_encode(array('mode' => 'offline', 'data' => $wrong)));
    cdm_rejected(static fn() => cdm_draft_read_plan($file), 'hash does not match');
    foreach (array(array('action' => 'update'), array('extra' => true)) as $change) {
        $wrong = array_replace($plan, $change);
        file_put_contents($file, json_encode(array('mode' => 'offline', 'data' => $wrong)));
        cdm_rejected(static fn() => cdm_draft_read_plan($file), 'Invalid local draft plan');
    }
    $wrong = $plan;
    $wrong['proposal']['title'] = "Titolo\nnon valido";
    ksort($wrong['proposal']);
    $wrong['proposal_sha256'] = cdm_draft_digest($wrong['proposal']);
    file_put_contents($file, json_encode(array('mode' => 'offline', 'data' => $wrong)));
    cdm_rejected(static fn() => cdm_draft_read_plan($file), 'Invalid local draft plan');
} finally {
    unlink($file);
}

$never = static fn() => throw new LogicException('Fingerprint read unexpectedly.');
cdm_expect(cdm_draft_decide(array(), $plan, $never) === array('create', null), 'Create');

$page = array('content_sha256' => $proposal['content_sha256'], 'id' => 42, 'slug' => $proposal['slug'],
    'source_id' => $proposal['source_id'], 'status' => 'draft', 'title' => $proposal['title']);
$fingerprint = static fn() => cdm_draft_fingerprint($page);
cdm_expect(cdm_draft_decide(array($page), $plan, $fingerprint) === array('unchanged', 42), 'Replay');
cdm_rejected(static fn() => cdm_draft_decide(array($page), $plan, static fn() => null), 'changed outside');

$published = array_replace($page, array('status' => 'publish'));
cdm_rejected(static fn() => cdm_draft_decide(array($published), $plan, $never), 'no longer a draft');
$collision = array_replace($page, array('source_id' => null));
cdm_rejected(static fn() => cdm_draft_decide(array($collision), $plan, $never), 'belongs to another page');

$update = $plan;
$update['action'] = 'update';
$update['page_id'] = 42;
$update['proposal']['title'] = 'Nuovo titolo';
$update['snapshot_sha256'] = cdm_draft_digest(array($page));
cdm_expect(cdm_draft_decide(array($page), $update, $fingerprint) === array('update', 42), 'Update');
$unrelated = array_replace($page, array('id' => 44, 'slug' => 'altro', 'source_id' => null));
cdm_rejected(static fn() => cdm_draft_decide(array($page, $unrelated), $update, $fingerprint), 'inventory changed');

echo "Local draft contract passed.\n";
