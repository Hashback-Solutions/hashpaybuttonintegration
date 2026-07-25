<?php
/**
 * HashPay webhook receiver (standalone, framework-free).
 *
 * HashPay POSTs here when a payment completes. This is the ONLY place you
 * should release goods / activate a subscription — the customer's device can be
 * tampered with, so never fulfil off the in-app "success".
 *
 * Steps:
 *   1. Read the RAW body (before any parsing).
 *   2. Verify the X-Hashpay-Signature (HMAC-SHA256 of the raw body).
 *   3. Check the amount against what the order should cost.
 *   4. Fulfil once (idempotent) and reply 2xx.
 *
 * Set this file's public URL as your webhook in HashPay portal → Settings.
 */

// ── Your webhook secret (portal → Settings). Use an env var in production. ────
$WEBHOOK_SECRET = getenv('HASHPAY_WEBHOOK_SECRET') ?: 'your_webhook_secret_here';

// ── 1. Raw body FIRST ─────────────────────────────────────────────────────────
$raw = file_get_contents('php://input');
$sig = $_SERVER['HTTP_X_HASHPAY_SIGNATURE'] ?? '';

// ── 2. Verify the signature (constant-time) ───────────────────────────────────
$expected = 'sha256=' . hash_hmac('sha256', $raw, $WEBHOOK_SECRET);
if (!hash_equals($expected, $sig)) {
    http_response_code(401);
    exit('Invalid signature');
}

$payload = json_decode($raw, true) ?: [];

// ── 3. Handle the event ───────────────────────────────────────────────────────
if (($payload['event'] ?? '') === 'payment.success' && ($payload['ResponseCode'] ?? null) === 0) {
    $reference = $payload['TransactionReference'] ?? '';   // your order/subscription id
    $amount    = (int)($payload['TransactionAmount'] ?? 0);
    $receipt   = $payload['TransactionReceipt'] ?? $payload['TransactionID'] ?? '';
    $msisdn    = $payload['Msisdn'] ?? '';

    // Look up the order in YOUR database by $reference.
    $order = find_order($reference);
    if (!$order) {
        // Unknown reference — log and 200 so HashPay stops retrying.
        error_log("HashPay webhook: unknown reference $reference");
        http_response_code(200);
        exit;
    }

    // Guard: the paid amount must match what the order should cost.
    if ($amount !== (int)$order['expected_amount']) {
        error_log("HashPay webhook: amount mismatch for $reference (paid $amount)");
        http_response_code(200);
        exit;
    }

    // Fulfil exactly once (safe if the webhook is delivered twice).
    if ($order['status'] !== 'paid') {
        mark_order_paid($reference, $receipt, $msisdn);
        // ... activate the subscription / release the goods here ...
    }
}

// Always 2xx so HashPay stops retrying.
http_response_code(200);
echo 'OK';


// ── Replace these stubs with your real database ───────────────────────────────
function find_order(string $reference): ?array
{
    // Look the order up by $reference in your DB and return it (with the price
    // you expect). Returning null means "unknown reference".
    // Demo stub:
    if ($reference === '') return null;
    return ['reference' => $reference, 'expected_amount' => 499, 'status' => 'pending'];
}

function mark_order_paid(string $reference, string $receipt, string $msisdn): void
{
    // UPDATE orders SET status='paid', receipt=?, phone=? WHERE reference=?
    error_log("Order $reference marked paid (receipt $receipt, phone $msisdn)");
}
