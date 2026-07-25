package com.example.hashpay

import android.content.Context
import android.net.Uri
import android.widget.Toast
import androidx.browser.customtabs.CustomTabsIntent

/**
 * Turns a "Pay" tap into: generate link → open the hosted payment page.
 *
 * Call from a coroutine (lifecycleScope / viewModelScope):
 *
 *   lifecycleScope.launch {
 *       PayButton.pay(context, "HP945692", 499, "pro_$userId", "Acme Cloud Pro")
 *   }
 */
object PayButton {

    suspend fun pay(
        context: Context,
        accountId: String,
        amount: Int,
        reference: String,
        title: String,
    ) {
        val res = try {
            HashPay.api.createLink(
                LinkReq(
                    account_id = accountId,
                    amount = amount,
                    reference = reference,
                    title = title,
                    // Come back to the app after paying (see PaidActivity + manifest).
                    redirect_url = "myapp://paid?ref=$reference",
                )
            )
        } catch (e: Exception) {
            Toast.makeText(context, "Couldn't start payment: ${e.message}", Toast.LENGTH_LONG).show()
            return
        }

        val link = res.url
        if (!res.success || link.isNullOrBlank()) {
            Toast.makeText(context, res.message ?: "Couldn't create payment link", Toast.LENGTH_LONG).show()
            return
        }

        // Redirect the user to the hosted payment page.
        CustomTabsIntent.Builder()
            .setShowTitle(true)
            .build()
            .launchUrl(context, Uri.parse(link))
    }
}
