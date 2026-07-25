package com.example.hashpay

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.Body
import retrofit2.http.POST

/**
 * Thin HashPay client. The only endpoint a mobile app needs is /link/mobile,
 * which generates a hosted payment link for a given amount + reference.
 *
 * Authenticated by the PUBLIC account_id only — no secret key in the app.
 */

data class LinkReq(
    val account_id: String,
    val amount: Int,
    val reference: String,
    val title: String,
    val redirect_url: String,
    val source: String = "mobile",   // channel tag
)

data class LinkRes(
    val success: Boolean,
    val url: String?,
    val reference: String?,
    val expires_at: String?,
    val message: String?,
)

interface HashPayApi {
    @POST("link/mobile")
    suspend fun createLink(@Body body: LinkReq): LinkRes
}

object HashPay {
    // Where the button endpoints live.
    private const val API_BASE = "https://pay.hashback.co.ke/"

    val api: HashPayApi = Retrofit.Builder()
        .baseUrl(API_BASE)
        .addConverterFactory(GsonConverterFactory.create())
        .build()
        .create(HashPayApi::class.java)
}
